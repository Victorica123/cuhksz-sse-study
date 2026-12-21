"""Symbol-rate real ISI and deterministic classical receivers."""

from functools import lru_cache

import numpy as np


def history_matrix(symbols, prefix):
    """Rows contain [I[k], I[k-1], ...] with prefix in chronological order."""
    length = symbols.shape[-1]
    extended = np.concatenate((np.broadcast_to(prefix, (*symbols.shape[:-1], len(prefix))), symbols), axis=-1)
    return np.lib.stride_tricks.sliding_window_view(extended, len(prefix) + 1, axis=-1)[..., :length, ::-1]


def channel(symbols, prefix, taps, noise):
    return (history_matrix(symbols, prefix) * np.asarray(taps)[..., None, :]).sum(axis=-1) + noise


def fir_mmse(y, taps, variance, prefix, half_window=4):
    """Local linear MMSE with a nine-sample interior window and shorter edges."""
    n = y.shape[-1]
    lags = np.arange(n)[:, None] - np.arange(n)[None, :]
    h = np.where((lags >= 0) & (lags < len(taps)), taps[np.clip(lags, 0, len(taps) - 1)], 0.0)
    offset = channel(np.zeros(n), prefix, taps, np.zeros(n))
    result = np.empty_like(y)
    for k in range(n):
        window = slice(max(0, k - half_window), min(n, k + half_window + 1))
        local = h[window]
        covariance = local @ local.T + variance * np.eye(local.shape[0])
        w = np.linalg.solve(covariance, local[:, k])
        result[:, k] = (y[:, window] - offset[window]) @ w
    return result


@lru_cache
def trellis(memory):
    count = 2**memory
    states = np.arange(count)
    bits = np.arange(2)
    destination = ((states[:, None] << 1) + bits) & (count - 1)
    incoming = np.argsort(destination.ravel(), kind="stable").reshape(count, 2)
    previous_symbols = 2 * ((states[:, None] >> np.arange(memory)) & 1) - 1
    symbol_rows = np.concatenate((
        np.broadcast_to((2 * bits - 1)[None, :, None], (count, 2, 1)),
        np.broadcast_to(previous_symbols[:, None, :], (count, 2, memory)),
    ), axis=-1)
    return destination, incoming, symbol_rows


def branch_metrics(y, taps, prefix):
    dest, incoming, symbols = trellis(len(prefix))
    means = np.einsum("...l,sul->...su", taps, symbols)
    # Time-major arrays keep all batch/state entries of a time slice contiguous.
    distances = (y.T[:, :, None, None] - means[None, ...]) ** 2
    initial = sum(int(symbol > 0) << i for i, symbol in enumerate(prefix[::-1]))
    return distances, dest, incoming, initial


def viterbi(y, taps, prefix):
    distance, _, incoming, initial = branch_metrics(y, taps, prefix)
    n, batches, states, _ = distance.shape
    cost = np.full((batches, states), np.inf)
    cost[:, initial] = 0
    survivor = np.empty((n, batches, states), dtype=np.int8)
    for k, d in enumerate(distance):
        candidates = (cost[..., None] + d).reshape(batches, -1)[:, incoming]
        survivor[k] = np.argmin(candidates, axis=-1)
        cost = candidates.min(axis=-1)
    state = cost.argmin(axis=-1)
    decoded = np.empty((batches, n), dtype=np.int8)
    batch = np.arange(batches)
    for k in range(n - 1, -1, -1):
        edge = incoming[state, survivor[k, batch, state]]
        decoded[:, k] = 2 * (edge % 2) - 1
        state = edge // 2
    return decoded


def bcjr(y, taps, variance, prefix):
    """Return log P(+1|y)/P(-1|y), and log evidence up to an x-independent constant."""
    distance, dest, incoming, initial = branch_metrics(y, taps, prefix)
    log_branch = -distance / (2 * variance) - np.log(2.0)
    n, batches, states, _ = log_branch.shape
    alpha = np.full((n + 1, batches, states), -np.inf)
    alpha[0, :, initial] = 0
    for k, branch in enumerate(log_branch):
        scores = (alpha[k, :, :, None] + branch).reshape(batches, -1)[:, incoming]
        alpha[k + 1] = np.logaddexp(scores[..., 0], scores[..., 1])
    evidence = np.logaddexp.reduce(alpha[-1], axis=-1)
    beta = np.zeros((batches, states))
    llr = np.empty((batches, n))
    for k in range(n - 1, -1, -1):
        remaining = log_branch[k] + beta[:, dest]
        score = np.logaddexp.reduce(alpha[k, :, :, None] + remaining, axis=1)
        llr[:, k] = score[:, 1] - score[:, 0]
        beta = np.logaddexp(remaining[..., 0], remaining[..., 1])
    return llr, evidence


def pmf(llr):
    """The last dimension is [P(-1), P(+1)]."""
    return np.stack((np.exp(-np.logaddexp(0, llr)), np.exp(-np.logaddexp(0, -llr))), axis=-1)


def pilot_problem(pilots, prefix, y_p):
    h = history_matrix(pilots, prefix)
    return h[:, 1:], y_p - h[:, 0]  # x[0] is known and fixed to one


def fit_ls(pilots, prefix, y_p):
    design, residual = pilot_problem(pilots, prefix, y_p)
    echo = np.linalg.lstsq(design, residual.T, rcond=None)[0].T
    return np.column_stack((np.ones(len(echo)), echo))


def tap_posterior(pilots, prefix, y_p, variance, prior_sd):
    design, residual = pilot_problem(pilots, prefix, y_p)
    cov = np.linalg.inv(design.T @ design / variance + np.diag(1 / np.square(prior_sd)))
    mu = residual @ design @ cov / variance
    return mu, cov


def mix_candidates(y, taps, log_prior_weights, variance, prefix):
    batches, candidates, _ = taps.shape
    logits, evidence = bcjr(np.repeat(y, candidates, axis=0), taps.reshape(-1, taps.shape[-1]), variance, prefix)
    logits = logits.reshape(batches, candidates, -1)
    weight = log_prior_weights + evidence.reshape(batches, candidates)
    plus = np.logaddexp.reduce(weight[..., None] - np.logaddexp(0, -logits), axis=1)
    minus = np.logaddexp.reduce(weight[..., None] - np.logaddexp(0, logits), axis=1)
    return plus - minus


def marginal_bcjr(y, pilots, y_p, variance, prefix, prior_sd, order=5):
    mu, cov = tap_posterior(pilots, prefix, y_p, variance, prior_sd)
    nodes, weights = np.polynomial.hermite.hermgauss(order)
    grid = np.stack(np.meshgrid(nodes, nodes, indexing="ij"), axis=-1).reshape(-1, 2)
    log_prior_weights = np.log(np.outer(weights, weights).ravel() / np.pi)[None, :]
    candidate_echo = mu[:, None, :] + np.sqrt(2) * grid @ np.linalg.cholesky(cov).T
    candidates = np.concatenate((np.ones((*candidate_echo.shape[:2], 1)), candidate_echo), axis=-1)
    return np.concatenate([
        mix_candidates(y[i:i+64], candidates[i:i+64], log_prior_weights, variance, prefix)
        for i in range(0, len(y), 64)
    ])
