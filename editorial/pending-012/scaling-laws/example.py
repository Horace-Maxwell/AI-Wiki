"""Fit original synthetic loss measurements, not published LLM experiments."""
import json
import math
import numpy as np


def measurements():
    sizes = 2.0 ** np.arange(8)
    noise = np.array([.004, -.006, .003, -.002, .005, -.004, .003, -.003])
    return sizes, 1.2 + 3 / np.sqrt(sizes) + noise


def fit(sizes, losses):
    n, y = np.asarray(sizes, float), np.asarray(losses, float)
    if n.ndim != 1 or y.shape != n.shape or len(n) < 3:
        raise ValueError("Need at least three paired observations")
    if not np.all(np.isfinite(n)) or not np.all(np.isfinite(y)) or np.min(n) <= 0:
        raise ValueError("Sizes must be positive and all observations finite")
    if np.min(y) <= 0 or len(np.unique(n)) < 3:
        raise ValueError("Need positive losses at three distinct sizes")
    best = None
    # For each exponent, floor and amplitude are a two-variable linear fit.
    for alpha in np.linspace(.1, 1.2, 1101):
        matrix = np.column_stack([np.ones_like(n), n ** -alpha])
        floor, amplitude = np.linalg.lstsq(matrix, y, rcond=None)[0]
        if floor < 0 or amplitude <= 0:
            continue
        sse = float(np.sum((matrix @ [floor, amplitude] - y) ** 2))
        if best is None or sse < best["sse"]:
            best = dict(floor=float(floor), amplitude=float(amplitude),
                        alpha=float(alpha), sse=sse)
    if best is None:
        raise ValueError("No admissible decreasing power law in this exponent grid")
    return best


def predict(sizes, model):
    n = np.asarray(sizes, float)
    if np.any(n <= 0) or not np.all(np.isfinite(n)):
        raise ValueError("Sizes must be finite and positive")
    return model["floor"] + model["amplitude"] * n ** -model["alpha"]


def demo():
    n, loss = measurements()
    train_n, train_y = n[:6], loss[:6]
    model = fit(train_n, train_y)
    pred = predict(n, model)
    slope, intercept = np.polyfit(np.log(train_n), np.log(train_y), 1)
    zero_floor = np.exp(intercept) * n ** slope
    changed_regime = loss[6:] + .3
    leave_one_out = [fit(np.delete(train_n, i), np.delete(train_y, i))["alpha"] for i in range(6)]
    return dict(size_millions=n.tolist(), synthetic_loss=loss.tolist(), fit=model,
                fitted=pred.tolist(), zero_floor=zero_floor.tolist(),
                zero_floor_alpha=float(-slope),
                heldout_rmse=float(np.sqrt(np.mean((pred[6:] - loss[6:]) ** 2))),
                shifted_heldout_rmse=float(np.sqrt(np.mean((pred[6:] - changed_regime) ** 2))),
                changed_regime=changed_regime.tolist(),
                leave_one_out_alpha=leave_one_out,
                reduction_at_four_times=4 ** -model["alpha"])


if __name__ == "__main__":
    print(json.dumps(demo(), ensure_ascii=False, indent=2))
