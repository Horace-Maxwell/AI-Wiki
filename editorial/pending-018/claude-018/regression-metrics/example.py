# Regression metrics on small synthetic data: MAE, MSE, RMSE, R^2, MAPE,
# sMAPE, MASE and pinball loss, and the point forecast each loss rewards.
import numpy as np

rng = np.random.default_rng(1806)


def mae(y, f):
    return np.mean(np.abs(y - f))


def mse(y, f):
    return np.mean((y - f) ** 2)


def rmse(y, f):
    return np.sqrt(mse(y, f))


def r2(y, f):
    return 1 - np.sum((y - f) ** 2) / np.sum((y - y.mean()) ** 2)


def mape(y, f):
    return 100 * np.mean(np.abs((y - f) / y))


def smape(y, f):
    return 100 * np.mean(2 * np.abs(y - f) / (y + f))


def pinball(y, f, a):
    return np.mean(np.maximum(a * (y - f), (a - 1) * (y - f)))


def report(name, y, f):
    print(f"{name:22s} MAE={mae(y, f):7.3f} MSE={mse(y, f):8.3f} RMSE={rmse(y, f):7.3f} "
          f"R2={r2(y, f):7.3f} MAPE={mape(y, f):6.2f}%")


print("== One set of predictions, five metrics")
y = np.array([12.0, 15.0, 9.0, 20.0, 17.0, 11.0, 14.0, 18.0])
f = np.array([13.0, 14.0, 10.0, 18.0, 18.0, 12.0, 13.0, 16.0])
report("forecast", y, f)
f_out = f.copy()
f_out[3] = 8.0  # one large miss instead of a small one
report("same, one big miss", y, f_out)

print("\n== Skewed outcomes: which constant forecast wins under which loss")
ys = rng.lognormal(0.0, 0.75, 200000)
grid = np.linspace(0.2, 2.5, 2301)
sub = ys[:20000]
best_se = grid[np.argmin([np.mean((sub - c) ** 2) for c in grid])]
best_ae = grid[np.argmin([np.mean(np.abs(sub - c)) for c in grid])]
best_ape = grid[np.argmin([np.mean(np.abs((sub - c) / sub)) for c in grid])]
print(f"sample mean={ys.mean():.3f} sample median={np.median(ys):.3f} "
      f"theory: mean={np.exp(0.75 ** 2 / 2):.3f} median=1.000 APE-best={np.exp(-0.75 ** 2):.3f}")
print(f"grid search on 20000 draws: best for SE={best_se:.3f} AE={best_ae:.3f} APE={best_ape:.3f}")
for name, c in [("mean", ys.mean()), ("median", np.median(ys)), ("APE-best", np.exp(-0.75 ** 2))]:
    print(f"constant {name:8s} c={c:.3f}  MSE={mse(ys, c):.4f}  MAE={mae(ys, c):.4f}  "
          f"MAPE={mape(ys, c):.2f}%")

print("\n== MAPE near zero and its asymmetry")
y_small = np.array([20.0, 22.0, 19.0, 0.5, 21.0])
f_small = np.array([21.0, 21.0, 20.0, 2.0, 20.0])
print(f"errors={np.abs(y_small - f_small)}  MAE={mae(y_small, f_small):.2f}  "
      f"MAPE={mape(y_small, f_small):.1f}%  without the 0.5 day: "
      f"{mape(np.delete(y_small, 3), np.delete(f_small, 3)):.1f}%")
print(f"forecast 100, actual 50: APE={mape(np.array([50.0]), np.array([100.0])):.1f}%   "
      f"forecast 100, actual 150: APE={mape(np.array([150.0]), np.array([100.0])):.1f}%")
print(f"actual 100, forecast 50: sMAPE={smape(np.array([100.0]), np.array([50.0])):.1f}%   "
      f"actual 100, forecast 150: sMAPE={smape(np.array([100.0]), np.array([150.0])):.1f}%")

print("\n== R^2 out of sample can be negative")
x_tr = np.linspace(0, 1, 12)
y_tr = 2 + 3 * x_tr + rng.normal(0, 0.4, 12)
x_te = np.linspace(0.02, 0.98, 40)
y_te = 2 + 3 * x_te + rng.normal(0, 0.4, 40)
for deg in [1, 10]:
    coef = np.polyfit(x_tr, y_tr, deg)
    print(f"degree {deg}: train R2={r2(y_tr, np.polyval(coef, x_tr)):.3f}  "
          f"test R2={r2(y_te, np.polyval(coef, x_te)):.3f}")
y_shift = y_te + 1.5  # the test period sits higher than training
print(f"predict the training mean on a shifted test set: R2={r2(y_shift, np.full(40, y_tr.mean())):.3f}")

print("\n== MASE: scale by the in-sample naive forecast")
t = np.arange(60)
series = 50 + 0.8 * t + np.cumsum(rng.normal(0, 2.0, 60))
train, test = series[:48], series[48:]
scale = np.mean(np.abs(np.diff(train)))
naive = np.full(12, train[-1])
drift = train[-1] + (train[-1] - train[0]) / 47 * np.arange(1, 13)
for name, fc in [("naive", naive), ("drift", drift)]:
    for k in [1.0, 1000.0]:
        print(f"{name:5s} x{k:6.0f}: MAE={mae(k * test, k * fc):10.3f}  "
              f"MASE={mae(k * test, k * fc) / (k * scale):.3f}")
counts = np.array([0, 2, 0, 1, 3, 0, 0, 2, 1, 0, 4, 0], dtype=float)
cf = np.full(4, 1.0)
with np.errstate(divide="ignore"):
    print(f"intermittent demand: MAPE={mape(counts[8:], cf):.1f}  "
          f"MASE={mae(counts[8:], cf) / np.mean(np.abs(np.diff(counts[:8]))):.3f}")

print("\n== Pinball loss rewards the matching quantile")
for c_name, c in [("median", np.quantile(ys, 0.5)), ("0.9-quantile", np.quantile(ys, 0.9)),
                  ("mean", ys.mean())]:
    print(f"constant {c_name:12s} c={c:.3f}  pinball(0.5)={pinball(ys, c, 0.5):.4f}  "
          f"pinball(0.9)={pinball(ys, c, 0.9):.4f}")
