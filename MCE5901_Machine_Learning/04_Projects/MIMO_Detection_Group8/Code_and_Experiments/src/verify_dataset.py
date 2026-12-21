"""Audit every vector in the Sionna dataset and verify radio-model consistency."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile

import numpy as np

from mimo_dataset import BASES, DATA_DIR, FIELDS, SCENARIOS, SNRS, load_arrays, read_manifest, test_path


def sha256(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def audit(data_dir):
    manifest = read_manifest(data_dir)
    files = manifest['files']
    expected = {f'{name}.npz' for name in BASES}
    expected.update(test_path(r, e, s) for r, e in SCENARIOS for s in SNRS)
    assert len(files) == len(expected) and {f['path'] for f in files} == expected
    assert len({f['seed'] for f in files}) == len(files)
    assert {p.relative_to(data_dir).as_posix() for p in data_dir.rglob('*.npz')} == expected
    split_counts = Counter()
    first_elements = np.empty(manifest['total_samples'], dtype=np.uint64)
    rows = []
    next_id = 0
    for record in files:
        file = data_dir / record['path']
        n = record['rows']
        assert record['start_id'] == next_id
        assert file.stat().st_size == record['bytes'] and sha256(file) == record['sha256'], file.name
        with ZipFile(file) as z:
            assert len(z.infolist()) == len(FIELDS)
            for name, (dtype, shape) in FIELDS.items():
                info = z.getinfo(f'{name}.npy')
                size = n*np.dtype(dtype).itemsize*math.prod(shape)
                assert info.compress_type == ZIP_STORED and size <= info.file_size <= size+1024
        a = load_arrays(file, FIELDS)
        for name, (dtype, shape) in FIELDS.items():
            v = a[name]
            assert v.shape == (n, *shape) and v.dtype == dtype and np.isfinite(v).all(), (file.name, name)
        assert np.array_equal(a['sample_id'], np.arange(next_id, next_id+n, dtype=np.uint32))
        assert ((a['bits'] == 0) | (a['bits'] == 1)).all()
        fraction_ones = float(a['bits'].mean())
        assert abs(fraction_ones-.5) < 4/math.sqrt(8*n)
        x, y, noise, h, estimate = (a[k] for k in ('x','y','noise','H_true','H_hat'))
        bit_signs = np.stack((x.real < 0, x.imag < 0), axis=-1)
        assert np.array_equal(bit_signs, a['bits'])
        assert np.allclose(np.abs(x), 1., rtol=0., atol=2e-7)
        eb = a['ebn0_db']
        if record['ebn0_db'] is None:
            assert ((eb >= 0) & (eb <= 20)).all() and abs(float(eb.mean())-10)<.35
        else:
            assert (eb == record['ebn0_db']).all()
        np.testing.assert_allclose(a['N0'], .5*10**(-eb.astype(np.float64)/10), rtol=1e-7)
        assert (a['rho'] == np.float32(record['rho'])).all()
        if record['nmse'] == 'mixed':
            levels, counts = np.unique(a['nmse'], return_counts=True)
            assert np.array_equal(levels, np.array([0.,.01,.05,.10], dtype=np.float32))
            assert np.abs(counts/n-.25).max()<.035
        else:
            assert (a['nmse'] == np.float32(record['nmse'])).all()
        z = np.einsum('bij,bj->bi', h.astype(np.complex128), x.astype(np.complex128))
        residual = float(np.max(np.abs(z + noise - y)))
        assert residual < 3e-6
        h_power = np.abs(h)**2
        mean_power = float(h_power.mean())
        noise_power = float((np.abs(noise)**2/a['N0'][:, None]).mean())
        assert abs(mean_power-1.) < 6/math.sqrt(n)
        assert abs(noise_power-1.) < 6/math.sqrt(4*n)
        relative_noise = (noise / np.sqrt(a['N0'][:, None])).mean()
        assert abs(relative_noise) < 6/math.sqrt(4*n)
        rho_rx = float(np.mean((h[:,1:,:]*h[:,:-1,:].conj()).real)/mean_power)
        rho_tx = float(np.mean((h[:,:,1:]*h[:,:,:-1].conj()).real)/mean_power)
        for observed in (rho_rx, rho_tx):
            assert abs(observed-record['rho']) < 6/math.sqrt(n)
        variance = a['nmse']
        error = estimate-h
        assert np.array_equal(estimate[variance == 0], h[variance == 0])
        per_nmse = {}
        for level in np.unique(variance[variance > 0]):
            select = variance == level
            actual = float(np.mean(np.abs(error[select])**2)/np.mean(h_power[select]))
            assert abs(actual/float(level)-1.) < 6/math.sqrt(int(select.sum()))
            per_nmse[f'{float(level):.2f}'] = actual
        # Identical 4x4 channels necessarily share the first coefficient.
        first_elements[next_id:next_id+n] = np.ascontiguousarray(h[:,0,0]).view(np.uint64)
        next_id += n
        split_counts[record['split']] += n
        rows.append(dict(path=record['path'], samples=n, max_link_residual=residual,
                         average_channel_entry_power=mean_power, normalized_noise_power=noise_power,
                         fraction_one_bits=fraction_ones, adjacent_rx_correlation=rho_rx,
                         adjacent_tx_correlation=rho_tx, measured_nmse=per_nmse))
    assert next_id == manifest['total_samples']
    # Scan all coefficients for an exact match only where the first one collides.
    order = np.argsort(first_elements)
    same = np.flatnonzero(first_elements[order[:-1]] == first_elements[order[1:]])
    starts = np.array([f['start_id'] for f in files])
    def channel(idx):
        k = int(np.searchsorted(starts, idx, side='right')-1)
        return load_arrays(data_dir/files[k]['path'], ('H_true',))['H_true'][idx-starts[k]]
    for i in same:
        first = channel(order[i])
        right = i+1
        while right < len(order) and first_elements[order[i]] == first_elements[order[right]]:
            assert not np.array_equal(first, channel(order[right])), 'Duplicate channel realization'
            right += 1
    return dict(status='PASS', dataset_id=manifest['dataset_id'], manifest_sha256=sha256(data_dir/'manifest.json'),
                files_scanned=len(rows), samples_scanned=next_id, split_counts=dict(split_counts),
                nonfinite_values=0, duplicate_sample_ids=0, exact_duplicate_channels=0,
                bit_mapping_errors=0, discarded_or_imputed_samples=0,
                max_link_residual=max(r['max_link_residual'] for r in rows),
                normalized_noise_power_range=[min(r['normalized_noise_power'] for r in rows),
                                              max(r['normalized_noise_power'] for r in rows)],
                fraction_one_bits_range=[min(r['fraction_one_bits'] for r in rows),
                                         max(r['fraction_one_bits'] for r in rows)], shards=rows)


def replay(data_dir, report):
    import torch
    from sionna.phy import config
    from generate_sionna_dataset import generate
    torch.set_num_threads(2)
    config.device = 'cpu'
    manifest = read_manifest(data_dir)
    paths = ('train_mixed.npz', test_path(0.,.05,10), test_path(.9,0.,20))
    for r in manifest['files']:
        if r['path'] not in paths:
            continue
        new = generate(r['rows'], r['seed'], r['start_id'], r['ebn0_db'], r['rho'], r['nmse'])
        old = load_arrays(data_dir/r['path'], FIELDS)
        for name in FIELDS:
            assert np.array_equal(old[name], new[name]), (r['path'],name)
    report['exactly_regenerated_shards'] = list(paths)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA_DIR)
    parser.add_argument('--replay', action='store_true', help='Regenerate three representative shards with Sionna')
    args = parser.parse_args()
    result = audit(args.data)
    if args.replay:
        replay(args.data, result)
    (args.data/'quality.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k != 'shards'},indent=2))
