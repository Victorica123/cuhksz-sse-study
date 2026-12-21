"""Follow one test vector through every detector, step by step, and save the numbers.

The reports use this record to show a single decision in full. It is an illustration only:
all conclusions come from the complete test sets in results/metrics.csv.
"""
import json

import numpy as np

from mimo_dataset import DATA_DIR, ROOT, load_arrays, test_path
from run_experiment import A, bit_flags, ml, mmse, unfolded, zf


def complex_values(array):
    """Represent complex values as [real, imaginary] pairs in JSON."""
    return np.stack((array.real, array.imag), axis=-1).tolist()


def main():
    s = test_path(0., .05, 10)
    fields = ('H_true', 'H_hat', 'x', 'y', 'noise', 'bits', 'N0', 'sample_id')
    a = load_arrays(DATA_DIR / s, fields, limit=2000)
    fit = json.loads((ROOT/'results/training.json').read_text(encoding='utf-8'))
    steps, slopes = fit['learned']['M1-5/2']['coefficients']
    inputs = (a['H_hat'], a['y'], a['N0'])
    linear = mmse(*inputs)
    learned = unfolded(*inputs, steps, slopes)
    mmse_errors = (bit_flags(linear) != a['bits']).sum(axis=(1,2))
    m1_errors = (bit_flags(learned) != a['bits']).sum(axis=(1,2))
    # A readable example: the four antennas send at least three different symbols, MMSE gets
    # exactly one bit wrong and the five-layer model gets all eight right.
    variety = np.array([len({tuple(pair) for pair in row}) for row in a['bits'].tolist()])
    eligible = np.flatnonzero((mmse_errors == 1) & (m1_errors == 0) & (variety >= 3))
    row = int(eligible[0])
    one = tuple(v[row:row+1] for v in inputs)
    h = a['H_hat'][row]
    y = a['y'][row]
    c = max(float((np.abs(h)**2).sum()), 1e-8)

    # Repeat the layer arithmetic by hand, in double precision, and keep every intermediate value.
    z = np.zeros(4, dtype=np.complex128)
    layers = []
    for index, (step, slope) in enumerate(zip(steps, slopes), 1):
        predicted = h.astype(np.complex128) @ z
        residual = y - predicted
        r = z + (step/c) * (h.conj().T.astype(np.complex128) @ residual)
        z = A*(np.tanh(slope*r.real/A) + 1j*np.tanh(slope*r.imag/A))
        layers.append(dict(layer=index, alpha=step, beta=slope, predicted=complex_values(predicted),
                           residual=complex_values(residual), r=complex_values(r), z=complex_values(z),
                           bits=bit_flags(z).astype(int).tolist(),
                           bit_errors=int((bit_flags(z) != a['bits'][row]).sum())))
        np.testing.assert_allclose(z, unfolded(*one, steps[:index], slopes[:index])[0], rtol=2e-4, atol=2e-5)

    truth = a['bits'][row]
    predictions = {'ZF': zf(*one)[0], 'MMSE': linear[row], 'M1-5': learned[row], 'Exhaustive': ml(*one)[0]}
    transmit = a['x'][row]
    pred_true = a['H_true'][row].astype(np.complex128) @ transmit.astype(np.complex128)
    np.testing.assert_allclose(pred_true+a['noise'][row], y, rtol=1e-6, atol=1e-6)
    data = dict(
        selection='First row in the 10 dB, 5% NMSE test file where the antennas send at least three different symbols, '
                  'MMSE has exactly one bit error and M1-5 (seed 2) has none. Illustrative only.',
        source=f'data/{s}', row=row, sample_id=int(a['sample_id'][row]), ebn0_db=10, nmse=.05,
        rho=0, N0=float(a['N0'][row]), bits=truth.tolist(),
        x=complex_values(transmit), H_true=complex_values(a['H_true'][row]), H_hat=complex_values(h),
        noise=complex_values(a['noise'][row]), Hx=complex_values(pred_true), y=complex_values(y),
        c=c, first_layer=dict(alpha=steps[0], beta=slopes[0], c=c, r=layers[0]['r'], z=layers[0]['z']),
        layers=layers,
        predicted={name:dict(z=complex_values(value), bits=bit_flags(value).astype(int).tolist(),
                             bit_errors=int((bit_flags(value)!=truth).sum())) for name,value in predictions.items()},
    )
    (ROOT/'results/sample_trace.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(f'Row {row} (sample {data["sample_id"]}), bits {truth.tolist()}:',
          {name:p['bit_errors'] for name,p in data['predicted'].items()},
          'errors after each layer', [l['bit_errors'] for l in layers])


if __name__ == '__main__':
    main()
