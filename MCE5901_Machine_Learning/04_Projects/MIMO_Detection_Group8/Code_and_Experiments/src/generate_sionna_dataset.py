"""Generate labeled 4x4 QPSK shards with the Sionna PHY 2.2 link simulator."""
import argparse
import hashlib
import json
from pathlib import Path
import platform

import numpy as np
import sionna
import torch
from sionna.phy import config
from sionna.phy.channel import ApplyFlatFadingChannel, AWGN, GenerateFlatFadingChannel, KroneckerModel
from sionna.phy.mapping import Mapper

from mimo_dataset import DATASET_ID, DATA_DIR, FIELDS, SCENARIOS, SNRS, test_path


@torch.inference_mode()
def generate(count, seed, offset, snr, rho, nmse):
    config.seed = seed
    rng = np.random.default_rng(np.random.SeedSequence([seed, 5901]))
    eb = (rng.uniform(0., 20., count) if snr is None else np.full(count, snr)).astype(np.float32)
    n0 = (.5 * 10.**(-eb.astype(np.float64)/10)).astype(np.float32)
    bits = rng.integers(0, 2, (count, 4, 2), dtype=np.uint8)
    variances = (rng.choice([0., .01, .05, .10], count) if nmse == 'mixed'
                 else np.full(count, nmse)).astype(np.float32)
    mapper = Mapper('qam', 2, device='cpu')
    waveform = mapper(torch.from_numpy(bits.reshape(count, 8)).to(torch.float32))
    independent_channel = GenerateFlatFadingChannel(4, 4, device='cpu')
    channel = independent_channel
    if rho:
        lag = torch.arange(4)
        corr = (rho ** (lag[:, None] - lag).abs()).to(torch.complex64)
        correlation = KroneckerModel(r_tx=corr, r_rx=corr, device='cpu')
        channel = GenerateFlatFadingChannel(4, 4, spatial_corr=correlation, device='cpu')
    h = channel(count)
    noise = AWGN(device='cpu')(torch.zeros_like(waveform), torch.from_numpy(n0))
    received = ApplyFlatFadingChannel(device='cpu')(waveform, h) + noise
    if variances.any():
        h_hat = h + independent_channel(count) * torch.from_numpy(variances).sqrt()[:, None, None]
    else:
        h_hat = h
    return dict(H_true=h.numpy(), H_hat=h_hat.numpy(), x=waveform.numpy(), y=received.numpy(),
                noise=noise.numpy(), bits=bits, N0=n0, ebn0_db=eb, nmse=variances,
                rho=np.full(count, rho, dtype=np.float32),
                sample_id=np.arange(offset, offset+count, dtype=np.uint32))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=DATA_DIR)
    parser.add_argument('--test-per-condition', type=int, default=100000)
    args = parser.parse_args()
    if args.test_per_condition < 1000:
        parser.error('Use at least 1000 draws per condition for the channel quality checks.')
    if args.out.exists():
        parser.error(f'Output already exists: {args.out}. Use a fresh directory.')
    torch.set_num_threads(2)
    config.device = 'cpu'
    jobs = [
        ('train_clean.npz', 'train', 60000, 62001, None, 0., 0.),
        ('validation_clean.npz', 'validation', 10000, 62002, None, 0., 0.),
        ('train_mixed.npz', 'train', 60000, 62003, None, 0., 'mixed'),
        ('validation_mixed.npz', 'validation', 10000, 62004, None, 0., 'mixed'),
    ]
    for k, (rho, nmse, snr) in enumerate((r, e, s) for r, e in SCENARIOS for s in SNRS):
        jobs.append((test_path(rho, nmse, snr), 'test', args.test_per_condition, 63001+k, snr, rho, nmse))
    args.out.mkdir(parents=True)
    (args.out/'test').mkdir()
    offset = 0
    records = []
    for path, split, n, seed, snr, rho, nmse in jobs:
        array = generate(n, seed, offset, snr, rho, nmse)
        file = args.out/path
        np.savez(file, **array)
        with file.open('rb') as f:
            file_hash = hashlib.file_digest(f, 'sha256').hexdigest()
        records.append(dict(path=path, split=split, rows=n, seed=seed, start_id=offset,
                            ebn0_db=snr, rho=rho, nmse=nmse, sha256=file_hash, bytes=file.stat().st_size))
        offset += n
        print(f'{len(records):2}/39  {path}  {n:,} rows', flush=True)
    manifest = dict(dataset_id=DATASET_ID, origin='Synthetic baseband communication link',
                    simulator=f'NVIDIA Sionna PHY {sionna.__version__}', device='CPU',
                    simulator_blocks=['Mapper(qam, 2)', 'GenerateFlatFadingChannel(4, 4)',
                                      'KroneckerModel', 'ApplyFlatFadingChannel', 'AWGN'],
                    software=dict(python=platform.python_version(), torch=torch.__version__, numpy=np.__version__),
                    sampling_unit='One independent 4x4 channel and one four-stream QPSK vector',
                    axis_order={'channel': ['sample', 'receive_antenna', 'transmit_antenna'],
                                'bits': ['sample', 'transmit_antenna', 'real_or_imag']},
                    Es_per_stream=1, Eb_per_stream=.5, bits_per_vector=8,
                    formula='y = H_true @ x + noise; H_hat = H_true + E; N0 = 0.5 * 10^(-ebn0_db/10)',
                    fields={name: dict(dtype=dtype, per_sample_shape=shape) for name, (dtype, shape) in FIELDS.items()},
                    total_samples=offset, size_bytes=sum(r['bytes'] for r in records), files=records)
    (args.out/'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'{offset:,} vectors saved in {len(records)} shards', flush=True)


if __name__ == '__main__':
    main()
