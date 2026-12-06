# Environmental footprint of an AI model over its life: a toy accounting.
# Part 1 recomputes two published figures from the inputs the papers state.
# Parts 2-4 use invented numbers only; they illustrate the method, not any real system.
import numpy as np

# Part 1. Published inputs, recomputed.
# Li et al.: GPT-3 training energy 1287 MWh, U.S.-average PUE 1.17,
# on-site water 0.55 L/kWh, off-site water 3.142 L/kWh; 0.004 kWh per request.
def water_litres(kwh, pue, wue_onsite, ewif):
    return kwh * (wue_onsite + pue * ewif)

train_l = water_litres(1287e3, 1.17, 0.55, 3.142)
req_ml = 1000 * water_litres(0.004, 1.17, 0.55, 3.142)
print("Part 1: recomputed published figures")
print("  GPT-3 training water (U.S. average inputs): %.3f million L, on-site %.3f million L"
      % (train_l / 1e6, 1287e3 * 0.55 / 1e6))
print("  water per request: %.1f mL; requests per 500 mL: %.1f" % (req_ml, 500 / req_ml))
# Luccioni et al. (2024), Table 5: BLOOMz-7B training + finetuning energy / energy per inference.
print("  BLOOMz-7B inferences to match training + finetuning energy: %.0f million"
      % ((51686 + 7571) / 1.0e-4 / 1e6))

# Part 2. Invented model: training, one year of inference, embodied hardware.
BASE = {
    "train_mwh": 300.0,          # IT energy of the final training run
    "kwh_per_request": 0.003,    # IT energy per request
    "requests_per_day": 2e6,
    "grid_scale": 1.0,           # multiplier on the hourly grid carbon profile
    "embodied_t_per_server": 4.0,  # tonnes CO2e to manufacture one server
}
PUE = 1.2
SERVERS_TRAIN, SERVERS_SERVE, TRAIN_DAYS, LIFETIME_YEARS = 64, 40, 30.0, 4.0

hours = np.arange(24)
solar = np.clip(np.sin(np.pi * (hours - 6) / 12), 0, None)
heat = np.clip(np.sin(np.pi * (hours - 9) / 12), 0, None)
SITES = {  # hourly profiles: grid carbon (kg/kWh), on-site WUE (L/kWh), off-site EWIF (L/kWh)
    "A: solar grid, hot": (0.45 - 0.30 * solar, 0.2 + 1.8 * heat, np.full(24, 2.0)),
    "B: hydro grid, cool": (np.full(24, 0.03), np.full(24, 0.1), np.full(24, 9.0)),
}


def footprint(it_kwh, site, grid_scale=1.0, start=0, length=24):
    carbon, wue, ewif = SITES[site]
    idx = (start + np.arange(length)) % 24
    per_hour = it_kwh / length
    co2 = np.sum(per_hour * PUE * grid_scale * carbon[idx]) / 1000
    water = np.sum(per_hour * (wue[idx] + PUE * ewif[idx]))
    return co2, water


def lifecycle(site, p, years=1.0):
    train_co2, train_w = footprint(p["train_mwh"] * 1000, site, p["grid_scale"])
    infer_kwh = p["kwh_per_request"] * p["requests_per_day"] * 365 * years
    infer_co2, infer_w = footprint(infer_kwh, site, p["grid_scale"])
    server_years = SERVERS_TRAIN * TRAIN_DAYS / 365 + SERVERS_SERVE * years
    emb = p["embodied_t_per_server"] * server_years / LIFETIME_YEARS
    return train_co2, infer_co2, emb, train_w, infer_w


print()
print("Part 2: invented model, one year of serving")
daily_kwh = BASE["kwh_per_request"] * BASE["requests_per_day"]
print("  inference IT energy per day: %.0f kWh; days to equal training energy: %.1f"
      % (daily_kwh, BASE["train_mwh"] * 1000 / daily_kwh))
for site in SITES:
    tc, ic, emb, tw, iw = lifecycle(site, BASE)
    total = tc + ic + emb
    print("  %s" % site)
    print("    CO2e t: train %.1f, inference %.1f, embodied %.1f; total %.1f, embodied share %.0f%%"
          % (tc, ic, emb, total, 100 * emb / total))
    print("    water million L: train %.2f, inference %.2f" % (tw / 1e6, iw / 1e6))

# Part 3. When to run a 10-hour job at site A: carbon and water disagree.
print()
print("Part 3: 10-hour, 10 MWh job at site A, by start hour")
results = [(s,) + footprint(10000.0, "A: solar grid, hot", 1.0, s, 10) for s in range(24)]
best_c = min(results, key=lambda r: r[1])
best_w = min(results, key=lambda r: r[2])
for name, r in [("lowest carbon", best_c), ("lowest water", best_w)]:
    print("  %-13s start %02d:00  CO2e %.2f t  water %.1f thousand L" % (name, r[0], r[1], r[2] / 1e3))

# Part 4. Sensitivity: each uncertain input halved or doubled, then all at once.
def total_co2(site, p):
    return sum(lifecycle(site, p)[:3])


rng = np.random.default_rng(7)
factors = 2.0 ** rng.uniform(-1, 1, size=(2000, len(BASE)))
print()
print("Part 4: sensitivity of one-year CO2e (tonnes)")
for site in SITES:
    print("  %s, base %.1f" % (site, total_co2(site, BASE)))
    for name in BASE:
        lo = total_co2(site, dict(BASE, **{name: BASE[name] * 0.5}))
        hi = total_co2(site, dict(BASE, **{name: BASE[name] * 2.0}))
        print("    %-22s x0.5: %7.1f   x2: %7.1f" % (name, lo, hi))
    draws = [total_co2(site, {k: v * f for (k, v), f in zip(BASE.items(), row)}) for row in factors]
    p5, p50, p95 = np.percentile(draws, [5, 50, 95])
    print("    all five together (2000 draws, seed 7): 5th %.1f, median %.1f, 95th %.1f; 95th/5th %.1f"
          % (p5, p50, p95, p95 / p5))
