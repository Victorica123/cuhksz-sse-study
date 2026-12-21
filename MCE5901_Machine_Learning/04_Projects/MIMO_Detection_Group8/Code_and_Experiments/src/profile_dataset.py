"""Second, independent look at the dataset: does it follow the distributions it claims to?

verify_dataset.py checks that the files are intact and internally consistent. This script asks a
different question. It measures the statistical shape of every shard and compares one detector
with a textbook formula that was derived without this data. Only NumPy is needed.

Run from the project root:  python src/profile_dataset.py
Writes data/profile.json and prints a one-screen summary.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from mimo_dataset import DATA_DIR, FIELDS, SCENARIOS, SNRS, load_arrays, read_manifest, test_path


def zero_forcing_bits(h, y):
    """Solve H z = y and read each bit from the sign of the real or imaginary part."""
    z = np.linalg.solve(h, y[..., None])[..., 0]
    return np.stack((z.real < 0, z.imag < 0), axis=-1)


def rayleigh_qpsk_ber(ebn0_db):
    """Textbook bit error rate of one QPSK stream on a Rayleigh channel with one diversity branch.

    Zero forcing on a 4x4 channel with independent entries leaves each stream with exactly this
    situation, so its measured BER has to land on this curve if the channel, the noise power and
    the bit labels in the files are all right.
    """
    g = 10 ** (ebn0_db / 10)
    return .5 * (1 - math.sqrt(g / (1 + g)))


def ks_distance(sample, cdf):
    """Largest gap between the empirical distribution of `sample` and a reference CDF."""
    s = np.sort(sample)
    n = len(s)
    ref = cdf(s)
    return float(max(np.max(np.arange(1, n + 1) / n - ref), np.max(ref - np.arange(n) / n)))


def chi_square_uniform(counts):
    """Chi-square statistic against equal counts, as a z-score (0 is typical, above 4 is odd)."""
    expected = counts.sum() / len(counts)
    stat = float(((counts - expected) ** 2 / expected).sum())
    dof = len(counts) - 1
    return (stat - dof) / math.sqrt(2 * dof)


def profile_shard(path, record, rng):
    a = load_arrays(path, FIELDS)
    n = record['rows']
    h, est, x, y, noise = (a[k] for k in ('H_true', 'H_hat', 'x', 'y', 'noise'))
    out = dict(path=record['path'], split=record['split'], rows=n)

    # 1. Labels. Eight bits form one of 256 classes, and each should be about equally common.
    label = (a['bits'].reshape(n, 8).astype(np.int64) << np.arange(7, -1, -1)).sum(axis=1)
    out['class_balance_z'] = chi_square_uniform(np.bincount(label, minlength=256))

    # 2. Channel. Mean power 1, and the measured neighbour correlation against rho^lag.
    power = np.abs(h) ** 2
    out['channel_mean_power'] = float(power.mean())
    for side, axis in (('rx', 1), ('tx', 2)):
        for lag in (1, 2, 3):
            lead = np.take(h, range(lag, 4), axis=axis)
            trail = np.take(h, range(0, 4 - lag), axis=axis)
            out[f'{side}_corr_lag{lag}'] = float(np.mean((lead * trail.conj()).real) / power.mean())
    if record['rho'] == 0:
        # With independent entries |h|^2 follows an exponential law and the phase is uniform.
        take = rng.choice(power.size, min(power.size, 200_000), replace=False)
        out['rayleigh_ks'] = ks_distance(power.ravel()[take], lambda v: 1 - np.exp(-v))
        out['phase_ks'] = ks_distance(np.angle(h).ravel()[take], lambda v: (v + np.pi) / (2 * np.pi))
    out['median_condition_number'] = float(np.median(np.linalg.cond(h[:20_000])))

    # 3. Noise. Scaled by its own N0 it should be a standard complex Gaussian.
    unit = (noise / np.sqrt(a['N0'][:, None])).ravel()
    parts = np.concatenate((unit.real, unit.imag)) * math.sqrt(2)
    out['noise_power_ratio'] = float(np.mean(np.abs(unit) ** 2))
    out['noise_kurtosis'] = float(np.mean(parts ** 4) / np.mean(parts ** 2) ** 2)  # 3 for a Gaussian
    clean = np.einsum('bij,bj->bi', h, x).ravel()
    out['noise_signal_correlation'] = float(abs(np.vdot(clean, noise.ravel())) /
                                            (np.linalg.norm(clean) * np.linalg.norm(noise)))

    # 4. Channel estimation error. Its energy over the channel energy is the NMSE.
    error = (est - h)
    levels = {}
    for level in np.unique(a['nmse']):
        pick = a['nmse'] == level
        measured = float(np.mean(np.abs(error[pick]) ** 2) / np.mean(power[pick]))
        levels[f'{float(level):.2f}'] = dict(share=float(pick.mean()), measured_nmse=measured)
    out['nmse_levels'] = levels
    if np.any(error):
        out['error_channel_correlation'] = float(abs(np.vdot(h.ravel(), error.ravel())) /
                                                 (np.linalg.norm(h) * np.linalg.norm(error)))

    # 5. Signal level. Average received signal-to-noise ratio per antenna, in dB above Eb/N0.
    received_power = float(np.mean(np.abs(clean) ** 2))  # four unit-power streams add up to about 4
    out['mean_rx_snr_minus_ebn0_db'] = float(np.mean(10 * np.log10(received_power / a['N0']) - a['ebn0_db']))
    out['ebn0_db_range'] = [float(a['ebn0_db'].min()), float(a['ebn0_db'].max())]
    if record['ebn0_db'] is None:
        counts = np.histogram(a['ebn0_db'], bins=10, range=(0, 20))[0]
        out['ebn0_histogram_10_bins'] = counts.tolist()
        out['ebn0_uniform_z'] = chi_square_uniform(counts)

    # 6. Zero forcing with the true channel, used for the formula check below.
    if record['split'] == 'test' and record['rho'] == 0 and record['nmse'] == 0:
        wrong = zero_forcing_bits(h, y) != a['bits'].astype(bool)
        per_vector = wrong.sum(axis=(1, 2)) / 8
        out['zf_true_channel'] = dict(ber=float(per_vector.mean()),
                                      standard_error=float(per_vector.std(ddof=1) / math.sqrt(n)))
    return out, np.ascontiguousarray(y[:, 0]).view(np.uint64)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--data', type=Path, default=DATA_DIR)
    args = parser.parse_args()
    manifest = read_manifest(args.data)
    rng = np.random.default_rng(5901)
    shards, first_received = [], []
    for record in manifest['files']:
        row, key = profile_shard(args.data / record['path'], record, rng)
        shards.append(row)
        first_received.append(key)
    by_path = {s['path']: s for s in shards}

    # No received vector may appear twice anywhere, inside a file or across train, validation, test.
    keys = np.concatenate(first_received)
    repeated_received = int(len(keys) - len(np.unique(keys)))

    formula = []
    for snr in SNRS:
        measured = by_path[test_path(0., 0., snr)]['zf_true_channel']
        theory = rayleigh_qpsk_ber(snr)
        formula.append(dict(ebn0_db=snr, theory_ber=theory, measured_ber=measured['ber'],
                            z_score=(measured['ber'] - theory) / measured['standard_error']))

    correlation = []
    for rho in sorted({r for r, _ in SCENARIOS}):
        group = [by_path[test_path(rho, 0., snr)] for snr in SNRS]
        correlation.append(dict(
            rho=rho,
            target=[rho ** lag for lag in (1, 2, 3)],
            measured_rx=[float(np.mean([g[f'rx_corr_lag{lag}'] for g in group])) for lag in (1, 2, 3)],
            measured_tx=[float(np.mean([g[f'tx_corr_lag{lag}'] for g in group])) for lag in (1, 2, 3)],
            median_condition_number=float(np.mean([g['median_condition_number'] for g in group]))))

    nmse = []
    for level in ('0.01', '0.05', '0.10'):
        got = [s['nmse_levels'][level]['measured_nmse'] for s in shards
               if s['split'] == 'test' and level in s['nmse_levels']]
        nmse.append(dict(target=float(level), measured_min=min(got), measured_max=max(got)))

    summary = dict(
        dataset_id=manifest['dataset_id'], shards=len(shards), samples=manifest['total_samples'],
        repeated_received_vectors=repeated_received,
        class_balance_z_range=[min(s['class_balance_z'] for s in shards), max(s['class_balance_z'] for s in shards)],
        channel_mean_power_range=[min(s['channel_mean_power'] for s in shards), max(s['channel_mean_power'] for s in shards)],
        rayleigh_ks_max=max(s['rayleigh_ks'] for s in shards if 'rayleigh_ks' in s),
        phase_ks_max=max(s['phase_ks'] for s in shards if 'phase_ks' in s),
        noise_kurtosis_range=[min(s['noise_kurtosis'] for s in shards), max(s['noise_kurtosis'] for s in shards)],
        noise_signal_correlation_max=max(s['noise_signal_correlation'] for s in shards),
        error_channel_correlation_max=max(s.get('error_channel_correlation', 0.) for s in shards),
        rx_snr_minus_ebn0_db=float(np.mean([s['mean_rx_snr_minus_ebn0_db'] for s in shards])),
        training_ebn0_uniform_z={s['path']: s['ebn0_uniform_z'] for s in shards if 'ebn0_uniform_z' in s},
        mixed_nmse_shares={s['path']: {k: v['share'] for k, v in s['nmse_levels'].items()}
                           for s in shards if len(s['nmse_levels']) > 1},
        measured_nmse=nmse, spatial_correlation=correlation, zero_forcing_formula_check=formula)

    # Hard limits. A failure here means the data does not match its own description.
    assert repeated_received == 0
    assert max(map(abs, summary['class_balance_z_range'])) < 5
    assert summary['rayleigh_ks_max'] < .008 and summary['phase_ks_max'] < .008
    assert all(abs(k - 3) < .03 for k in summary['noise_kurtosis_range'])
    assert summary['noise_signal_correlation_max'] < .01 and summary['error_channel_correlation_max'] < .01
    assert all(abs(row['z_score']) < 4 for row in formula)
    assert all(abs(m - t) < .01 for row in correlation
               for m, t in zip(row['measured_rx'] + row['measured_tx'], row['target'] * 2))
    assert all(abs(z) < 5 for z in summary['training_ebn0_uniform_z'].values())

    (args.data / 'profile.json').write_text(json.dumps(dict(summary=summary, shards=shards), indent=2) + '\n',
                                            encoding='utf-8')
    print(f"PASS  {len(shards)} shards, {manifest['total_samples']:,} vectors, "
          f"{repeated_received} repeated received vectors")
    print('Zero forcing with the true channel against the Rayleigh formula:')
    for row in formula:
        print(f"  {row['ebn0_db']:>2} dB   formula {row['theory_ber']:.5%}   data {row['measured_ber']:.5%}"
              f"   difference {row['z_score']:+.2f} standard errors")
    print('Neighbour-antenna correlation, target against measured (receive side), and how hard the matrix is to invert:')
    for row in correlation:
        print(f"  rho {row['rho']:.1f}   target {row['target'][0]:.3f}   measured {row['measured_rx'][0]:.3f}"
              f"   median condition number {row['median_condition_number']:.1f}")
    print('Channel estimation error energy, target against measured range over the test shards:')
    for row in nmse:
        print(f"  {row['target']:.0%}   {row['measured_min']:.4%} to {row['measured_max']:.4%}")


if __name__ == '__main__':
    main()
