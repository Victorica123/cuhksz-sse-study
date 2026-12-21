"""Replay held-out bit counts and audit the simulation and receiver assumptions."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from run_experiment import CANDIDATES, bit_flags, get_fn, ml, mmse, rate, tune_fixed, zf
from mimo_dataset import DATA_DIR, ROOT, detector_data, load_arrays, test_path
from verify_dataset import audit, replay
import numpy as np


def record(path):
    return json.loads(path.read_text(encoding='utf-8'))


def check_training(data, fit):
    validation = {name: detector_data(data/f'validation_{name}.npz') for name in ('clean','mixed')}
    fixed = {}
    for name, saved in fit['fixed'].items():
        coefficients, grid = tune_fixed(validation['clean'], int(name.split('-')[1]))
        assert grid == saved['grid'] and [*coefficients] == saved['coefficients'], name
        fixed[name] = {'candidates': len(grid), 'alpha': coefficients[0][0], 'beta': coefficients[1][0]}
    learned = {}
    for name, saved in fit['learned'].items():
        h, y, n0, x = validation['mixed' if name.startswith('M1-mixed') else 'clean']
        ber = rate(get_fn(saved['coefficients'])(h,y,n0), x)
        history = saved['history']
        best = min(history, key=lambda epoch: epoch['val_ber'])
        assert (best['epoch'], best['val_ber']) == (saved['best_epoch'], saved['best_ber'])
        assert ber == best['val_ber'] and history[-1]['mse'] < history[0]['mse'], name
        assert len(history) == saved['epochs_run'] and (saved['stopped'] == 'epoch limit' or len(history) - best['epoch'] == 15), name
        learned[name] = dict(first_mse=history[0]['mse'], last_mse=history[-1]['mse'],
                             epochs_run=len(history), best_epoch=best['epoch'],
                             first_validation_ber=history[0]['val_ber'], selected_validation_ber=ber)
    return {'fixed': fixed, 'learned': learned}


def replay_test_counts(data, results, fit):
    methods = {'ZF': zf, 'MMSE': mmse, 'Exhaustive': ml}
    for name, saved in (fit['fixed'] | fit['learned']).items():
        methods[name] = get_fn(saved['coefficients'])
    groups = {}
    with (results/'metrics.csv').open(encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            key = float(row['rho']), float(row['nmse']), int(row['ebn0_db'])
            groups.setdefault(key, {})[row['method']] = row
    for key, expected in groups.items():
        rel = test_path(*key)
        assert methods.keys() == expected.keys(), rel
        a = load_arrays(data/rel, ('H_hat','y','N0','bits'))
        n = len(a['bits'])
        for name, detector in methods.items():
            histogram = np.zeros(9, dtype=np.int64)
            symbols = 0
            for start in range(0,n,512):
                sl = slice(start,start+512)
                output = detector(a['H_hat'][sl],a['y'][sl],a['N0'][sl])
                errors = bit_flags(output) != a['bits'][sl]
                histogram += np.bincount(errors.sum((1,2)), minlength=9)
                symbols += np.count_nonzero(errors.any(axis=2))
            row = expected[name]
            assert np.array_equal(histogram, [int(v) for v in row['error_hist'].split()]), (rel,name)
            assert int(histogram@np.arange(9)) == int(row['bit_errors']), (rel,name)
            assert symbols/(4*n) == float(row['ser']), (rel,name)
    return {'conditions':len(groups), 'method_condition_rows':sum(map(len,groups.values())),
            'label_source':'bits stored at transmission'}


def sensitivity(data, fit):
    """Independent, iid Gaussian CSI-error check at 10 dB, given the simulator NMSE."""
    rows = []
    candidate_bits = bit_flags(CANDIDATES).reshape(256,8)
    m1 = get_fn(fit['learned']['M1-5/2']['coefficients'])
    for epsilon in (0., .01, .05, .10):
        a = load_arrays(data/test_path(0.,epsilon,10), ('H_hat','H_true','y','N0','bits','noise'))
        n = len(a['bits'])
        counts = dict(mmse=0, learned_five_seed2=0, exhaustive=0,
                      mmse_with_nmse=0, bit_map_with_nmse=0)
        for start in range(0,n,512):
            sl = slice(start,start+512)
            h, y, n0 = (a[k][sl] for k in ('H_hat','y','N0'))
            labels = a['bits'][sl]
            # H|H_hat has mean H_hat/(1+epsilon), and variance epsilon/(1+epsilon).
            # Each QPSK vector has energy 4, so the conditional noise is the same for all candidates.
            mean_h = h/(1+epsilon)
            variance = n0.astype(np.float64)+4*epsilon/(1+epsilon)
            candidates = mean_h.astype(np.complex128) @ CANDIDATES.T
            distance = np.sum(np.abs(candidates-y[...,None])**2,axis=1)
            weight = np.exp(-(distance-distance.min(axis=1,keepdims=True))/variance[:,None])
            posterior_bits = (weight @ candidate_bits.astype(np.float64)) > weight.sum(axis=1,keepdims=True)/2
            predictions = dict(mmse=bit_flags(mmse(h,y,n0)), learned_five_seed2=bit_flags(m1(h,y,n0)),
                               exhaustive=bit_flags(ml(h,y,n0)),
                               mmse_with_nmse=bit_flags(mmse(mean_h,y,variance)),
                               bit_map_with_nmse=posterior_bits.reshape(-1,4,2))
            for name, prediction in predictions.items():
                counts[name] += int(np.count_nonzero(prediction != labels))
        check = {}
        if epsilon:
            h = a['H_true'].astype(np.complex128).ravel()
            e = (a['H_hat']-a['H_true']).astype(np.complex128).ravel()
            normalized_noise = a['noise'].astype(np.complex128) / np.sqrt(a['N0'][:,None])
            corr_he = abs(np.vdot(h-h.mean(),e-e.mean()))/(np.linalg.norm(h-h.mean())*np.linalg.norm(e-e.mean()))
            pseudo_noise = abs(np.mean((normalized_noise-normalized_noise.mean())**2))
            assert corr_he < .015 and pseudo_noise < .015, epsilon
            check = dict(abs_channel_error_correlation=float(corr_he),
                         abs_noise_pseudo_covariance=float(pseudo_noise))
        else:
            assert counts['mmse'] == counts['mmse_with_nmse']
        rows.append(dict(nmse=epsilon, bits=8*n, errors=counts,
                         ber={name:value/(8*n) for name,value in counts.items()}, distribution_check=check))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA_DIR)
    parser.add_argument('--results', type=Path, default=ROOT/'results')
    parser.add_argument('--out', type=Path, default=ROOT/'results/review.json')
    parser.add_argument('--replay-sionna', action='store_true', help='Also regenerate three shards exactly')
    args = parser.parse_args()
    quality = audit(args.data)
    if args.replay_sionna:
        replay(args.data,quality)
    quality.pop('shards')
    fit = record(args.results/'training.json')
    report = dict(dataset=quality, training=check_training(args.data,fit),
                  test_replay=replay_test_counts(args.data,args.results,fit),
                  sensitivity_at_10_db=sensitivity(args.data,fit),
                  metrics_sha256=hashlib.sha256((args.results/'metrics.csv').read_bytes()).hexdigest())
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+'\n', encoding='utf-8')
    print('PASS:',report['test_replay'], 'replayed shards:', quality.get('exactly_regenerated_shards',[]))
    for row in report['sensitivity_at_10_db']:
        print(f"NMSE {row['nmse']:.0%}:", {name:f'{rate:.3%}' for name,rate in row['ber'].items()})


if __name__ == '__main__':
    main()
