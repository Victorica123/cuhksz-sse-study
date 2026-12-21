"""CPU experiment driver for MCE5922 Project 3."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn

from receivers import (bcjr, channel, fir_mmse, fit_ls, marginal_bcjr,
                       mix_candidates, pmf, viterbi)


X_FIXED = np.array([1.0, 0.65, -0.45])
PREFIX = np.ones(2)
ECHO_SD = np.array([0.45, 0.32])
N = 128
GRID = (0, 2, 4, 6, 8)
NPILOTS = 8
PILOTS = np.array([-1, -1, 1, 1] * 8)
BLOCKS_AB = 1800
BLOCKS_C = 840
BLOCKS_D = 640
W = 7
TRAIN_STEPS = 1500
TRAIN_WINDOWS = 1024
THETA_SEED = 592301

CLAIMS = [
    "On the fixed ISI channel, trellis decisions will give fewer symbol errors than the linear MMSE slicer. Viterbi and BCJR should stay close because they share the same branch model.",
    "The small observation-only MLP should close some of the gap between MMSE and BCJR. Providing the true echoes and noise level should narrow the neural NLL gap.",
    "With short pilots, integrating tap uncertainty should improve NLL over pilot LS plus BCJR. A hard BER improvement may be smaller. The gap should tend to narrow with more pilots.",
    "Part D: when the test echo distribution moves well outside the nominal prior, the marginal receiver can lose its advantage. Widening the assumed prior should reduce its out-of-distribution NLL, possibly at a cost in-distribution.",
]


def rng(seed):
    return np.random.default_rng(seed)


def variance(db):
    return 0.5 * 10 ** (-np.asarray(db, dtype=float) / 10)


def binary(shape, generator):
    return generator.integers(0, 2, size=shape, dtype=np.int8) * 2 - 1


def save_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify():
    results = []

    def check(name, actual, expected, atol=1e-11):
        np.testing.assert_allclose(actual, expected, atol=atol, rtol=0)
        results.append({"check": name, "max_abs_error": float(np.max(np.abs(np.asarray(actual) - expected)))})

    mini_taps = np.array([1., 0.5, 0.25])
    mini_y = np.array([[1.]])
    mini_l, _ = bcjr(mini_y, mini_taps, 1., PREFIX)
    mini_p = pmf(mini_l)[0, 0]
    check("One-step BCJR hand example, LLR", mini_l.item(), 0.5)
    check("One-step pmf, minus then plus", mini_p, np.array([0.3775406687981454, 0.6224593312018546]))
    small = np.array([-1, 1, -1, 1])
    y = np.array([[0.31, -0.62, 1.02, 0.18]])
    sd2 = 0.41
    check("Causal ISI with a nonzero prefix", channel(small, PREFIX, mini_taps, 0), np.array([-0.25, 0.75, -0.75, 0.75]))
    paths = np.array(list(product([-1, 1], repeat=4)))
    tap_pairs = (mini_taps, np.array([1., -0.35, 0.21]))
    joint = []
    for i, x in enumerate(tap_pairs):
        # Brute-force reference directly indexes each candidate waveform.
        levels = [np.convolve(np.r_[PREFIX, p], x)[2:6] for p in paths]
        sse = ((np.asarray(levels) - y) ** 2).sum(axis=-1)
        weights = np.exp(-sse / (2 * sd2)) / 16
        llr, log_ev = bcjr(y, x, sd2, PREFIX)
        check(f"BCJR vs 16 sequences, channel {i+1}", pmf(llr)[0, :, 1], weights @ (paths > 0) / weights.sum())
        check(f"BCJR marginal evidence, channel {i+1}", np.exp(log_ev).item(), weights.sum())
        check(f"Viterbi vs 16 sequences, channel {i+1}", viterbi(y, x, PREFIX)[0], paths[sse.argmin()])
        joint.append(weights)
    prior = np.array([0.7, 0.3])
    joint_w = prior @ np.asarray(joint)
    mixed = mix_candidates(y, np.array(tap_pairs)[None], np.log(prior)[None], sd2, PREFIX)
    check("Tap mixture vs 32 joint hypotheses", pmf(mixed)[0, :, 1], joint_w @ (paths > 0) / joint_w.sum())
    check("Noiseless LS with 4 pilot samples", fit_ls(PILOTS[:4], PREFIX, channel(PILOTS[:4], PREFIX, mini_taps, 0)[None])[0], mini_taps)
    check("One-step linear MMSE incl. known offset", fir_mmse(mini_y, mini_taps, 1., PREFIX).item(), 0.125)
    check("Zero-memory AWGN odds", bcjr(y, np.ones(1), sd2, np.empty(0))[0], 2 * y / sd2)
    return results, {"llr": mini_l.item(), "p_minus": mini_p[0], "p_plus": mini_p[1]}


class WindowMLP(nn.Module):
    def __init__(self, conditioned=False):
        super().__init__()
        inputs = 2*W+1 + (3 if conditioned else 0)
        self.layers = nn.Sequential(nn.Linear(inputs, 64), nn.SiLU(), nn.Linear(64, 48), nn.SiLU(), nn.Linear(48, 1))

    def forward(self, windows):
        return self.layers(windows).squeeze(-1)


def windows(y):
    return np.lib.stride_tricks.sliding_window_view(np.pad(y, ((0, 0), (W, W))), 2*W+1, axis=1)


def train_examples(generator, blocks, count_per_block, conditioned):
    length = 64
    labels = binary((blocks, length), generator)
    echo = generator.normal(X_FIXED[1:], [0.13, 0.12], size=(blocks, 2))
    taps = np.column_stack((np.ones(blocks), echo))
    db = generator.choice(GRID, size=blocks)
    sigma = np.sqrt(variance(db))
    noise = generator.standard_normal(labels.shape) * sigma[:, None]
    received = channel(labels, PREFIX, taps, noise)
    k = generator.integers(0, length, size=(blocks, count_per_block))
    b = np.arange(blocks)[:, None]
    features = windows(received)[b, k].reshape(-1, 2*W+1)
    if conditioned:
        context = np.column_stack((echo, sigma))
        features = np.column_stack((features, np.repeat(context, count_per_block, axis=0)))
    return (torch.as_tensor(features, dtype=torch.float32),
            torch.as_tensor(((labels[b, k].ravel() + 1) // 2), dtype=torch.float32))


def train(conditioned):
    torch.manual_seed(THETA_SEED + int(conditioned))
    model = WindowMLP(conditioned)
    opt = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=1e-4)
    generator = rng(592302)
    val_x, val_y = train_examples(rng(592303), 512, 16, conditioned)
    method = "MLP + taps/noise" if conditioned else "MLP"
    schedule = {0, 100, 300, 600, 900, 1200, TRAIN_STEPS}
    trace = []
    for step in range(TRAIN_STEPS + 1):
        if step in schedule:
            with torch.inference_mode():
                loss = nn.functional.binary_cross_entropy_with_logits(model(val_x), val_y)
                trace.append({"method": method, "step": step, "validation_nll": loss.item()})
                print(f"{method} step {step}: held-out NLL {loss.item():.5f}", flush=True)
        if step == TRAIN_STEPS:
            break
        x, y = train_examples(generator, 64, TRAIN_WINDOWS // 64, conditioned)
        loss = nn.functional.binary_cross_entropy_with_logits(model(x), y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    assert trace[-1]["validation_nll"] < trace[0]["validation_nll"]
    return model.eval(), trace


def predict_mlp(model, y, context=None):
    flat = windows(y).reshape(-1, 2*W+1)
    if context is not None:
        flat = np.column_stack((flat, np.broadcast_to(context, (len(flat), len(context)))))
    with torch.inference_mode():
        return np.concatenate([
            model(torch.tensor(flat[i:i+8192], dtype=torch.float32)).numpy()
            for i in range(0, len(flat), 8192)
        ]).reshape(y.shape)


def measures(scores, labels, soft):
    assert scores.shape == labels.shape
    if not np.isfinite(scores).all():
        raise ValueError("Receiver produced nonfinite scores")
    errors = ((scores >= 0) != (labels > 0)).sum(axis=1)
    nll = np.logaddexp(0, -labels * scores).mean(axis=1) if soft else None
    return errors, nll


def row(label, db, pilot_n, name, scores, symbols, soft):
    errors, nll = measures(scores, symbols, soft)
    return {
        "experiment": label, "snr_db": db, "pilots": pilot_n, "method": name,
        "blocks": len(symbols), "symbols": symbols.size, "errors": int(errors.sum()),
        "ber": float(errors.sum() / symbols.size), "nll": float(nll.mean()) if soft else "",
    }


def run_ab(model, conditioned_model):
    rows = []
    for i, db in enumerate(GRID):
        bits = binary((BLOCKS_AB, N), rng(592310 + 2*i))
        var = variance(db)
        y = channel(bits, PREFIX, X_FIXED, rng(592311 + 2*i).standard_normal(bits.shape)*np.sqrt(var))
        llr, _ = bcjr(y, X_FIXED, var, PREFIX)
        neural = predict_mlp(model, y)
        known_neural = predict_mlp(conditioned_model, y, [*X_FIXED[1:], np.sqrt(var)])
        for scores in (neural, known_neural):
            np.testing.assert_allclose(pmf(scores.astype(float)).sum(axis=-1), 1, atol=1e-14)
        outputs = {
            "MMSE": (fir_mmse(y, X_FIXED, var, PREFIX), False),
            "Viterbi": (viterbi(y, X_FIXED, PREFIX), False),
            "BCJR": (llr, True),
            "MLP": (neural, True),
            "MLP + taps/noise": (known_neural, True),
        }
        rows.extend(row("E1-E2", db, "", method, scores, bits, soft) for method, (scores, soft) in outputs.items())
        print(f"E1/E2: {db} dB", flush=True)
    return rows


def make_c_blocks(blocks, db, seed, echo_mean, echo_sd):
    taps = np.column_stack((np.ones(blocks), rng(seed).normal(echo_mean, echo_sd, size=(blocks, 2))))
    bits = binary((blocks, N), rng(seed+1))
    var = variance(db)
    y = channel(bits, PREFIX, taps, rng(seed+2).standard_normal(bits.shape)*np.sqrt(var))
    p = np.broadcast_to(PILOTS, (blocks, len(PILOTS)))
    y_p = channel(p, PREFIX, taps, rng(seed+3).standard_normal(p.shape)*np.sqrt(var))
    return taps, bits, y, y_p, var


def make_c_outputs(taps, y, y_p, var, n_pilots, *, wide=False, order=5):
    p, yp = PILOTS[:n_pilots], y_p[:, :n_pilots]
    baseline, _ = bcjr(y, fit_ls(p, PREFIX, yp), var, PREFIX)
    alternative = marginal_bcjr(y, p, yp, var, PREFIX, ECHO_SD, order=order)
    oracle, _ = bcjr(y, taps, var, PREFIX)
    result = {"C1 LS+BCJR": baseline, "C2 marginal": alternative, "Known-tap BCJR": oracle}
    if wide:
        result["C2 wide prior"] = marginal_bcjr(y, p, yp, var, PREFIX, 2.5*ECHO_SD, order=order)
    return result


def paired_interval(scores_a, scores_b, bits):
    e1, n1 = measures(scores_a, bits, True)
    e2, n2 = measures(scores_b, bits, True)
    # Resample whole frames to retain within-frame dependence.
    indices = rng(592396).integers(len(bits), size=(1200, len(bits)))
    values = {}
    for label, data in [("ber", (e2-e1)/bits.shape[1]), ("nll", n2-n1)]:
        bounds = np.quantile(data[indices].mean(axis=1), [0.025, 0.975])
        values.update({f"{label}_delta": float(data.mean()), f"{label}_low": bounds[0], f"{label}_high": bounds[1]})
    return values


def run_c():
    rows, paired, ablate, diagnostic = [], [], [], []
    for i, db in enumerate(GRID):
        taps, bits, y, y_p, var = make_c_blocks(BLOCKS_C, db, 592330+4*i, [0., 0.], ECHO_SD)
        outputs = make_c_outputs(taps, y, y_p, var, NPILOTS)
        rows.extend(row("E3", db, NPILOTS, method, pred, bits, True) for method, pred in outputs.items())
        paired.append({"snr_db": db, **paired_interval(outputs["C1 LS+BCJR"], outputs["C2 marginal"], bits)})
        if db == 4:
            for n in (4, 8, 32):
                preds = outputs if n == NPILOTS else make_c_outputs(taps, y, y_p, var, n)
                ablate.extend(row("E3 pilots", db, n, method, pred, bits, True) for method, pred in preds.items())
            q = 160  # deterministic first 160 blocks for a grid refinement audit
            alt9 = marginal_bcjr(y[:q], PILOTS[:NPILOTS], y_p[:q, :NPILOTS], var, PREFIX, ECHO_SD, order=9)
            diagnostic.extend(row("C2 grid audit", 4, NPILOTS, f"{order}x{order}", pred, bits[:q], True)
                              for order, pred in [(5, outputs["C2 marginal"][:q]), (9, alt9)])
        print(f"E3: {db} dB", flush=True)
    return rows, paired, ablate, diagnostic


def run_d():
    rows = []
    for label, mean, sd in [
        ("Nominal", [0., 0.], ECHO_SD),
        ("Shifted", [1.15, -0.82], [0.10, 0.08]),
    ]:
        taps, bits, y, y_p, var = make_c_blocks(BLOCKS_D, 4, 592380, mean, sd)
        for method, pred in make_c_outputs(taps, y, y_p, var, 4, wide=True).items():
            rows.append(row(label, 4, 4, method, pred, bits, True))
        print(f"E5: {label}", flush=True)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    checks, mini = verify()
    save_csv(out / "verification.csv", checks)
    (out / "mini_example.json").write_text(json.dumps(mini, indent=2), encoding="utf-8")
    torch.set_num_threads(2)
    torch.set_num_interop_threads(1)
    torch.use_deterministic_algorithms(True)
    model, trace = train(False)
    conditioned, conditioned_trace = train(True)
    save_csv(out / "training.csv", trace + conditioned_trace)
    torch.save(model.state_dict(), out / "window_mlp.pt")
    torch.save(conditioned.state_dict(), out / "known_tap_mlp.pt")
    save_csv(out / "ab.csv", run_ab(model, conditioned))
    c, pairs, pilots, diagnostic = run_c()
    save_csv(out / "c.csv", c)
    save_csv(out / "paired.csv", pairs)
    save_csv(out / "pilot_ablation.csv", pilots)
    save_csv(out / "quadrature_audit.csv", diagnostic)
    save_csv(out / "d.csv", run_d())
    print(f"Measured all experiments in {perf_counter()-start:.1f} s", flush=True)


if __name__ == "__main__":
    main()
