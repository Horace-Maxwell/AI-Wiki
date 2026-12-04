# Energy and carbon of training and inference: a small calculator.
# Part 1 re-runs published estimates from the inputs their papers state.
# Parts 2-4 use invented numbers (marked INVENTED) to show how the levers behave.
import numpy as np

LB_PER_KG = 2.20462


def energy_kwh(hours, chips, watts_per_chip, pue=1.0):
    return hours * chips * watts_per_chip * pue / 1000


print("1. Published estimates recomputed from their stated inputs")
e = energy_kwh(84, 1, 1515.43, 1.58)  # Strubell et al. Table 3: 1515.43 W for 8 P100s
print("  Transformer big, Strubell 2019: %.1f kWh x 0.954 lb/kWh = %.1f lb (%.1f kg)"
      % (e, e * 0.954, e * 0.954 / LB_PER_KG))
e_nas = energy_kwh(274120, 1, 1515.43, 1.58)  # 274,120 hours on 8 P100s, assumed full-size runs
print("  NAS as estimated in 2019:      %.0f kWh -> %.0f lb = %.0f t CO2e"
      % (e_nas, e_nas * 0.954, e_nas * 0.954 / LB_PER_KG / 1000))
e_act = energy_kwh(6.8 * 24, 200, 208, 1.10)  # Patterson et al.: the search as actually run
print("  NAS as measured in 2021:       %.0f kWh x 0.431 kg/kWh = %.2f t CO2e (ratio %.0fx)"
      % (e_act, e_act * 0.431 / 1000, (e_nas * 0.954 / LB_PER_KG) / (e_act * 0.431)))
e_gpt3 = energy_kwh(14.8 * 24, 10000, 330, 1.10)
print("  GPT-3, Patterson 2021:         %.0f MWh x 0.429 kg/kWh = %.0f t CO2e"
      % (e_gpt3 / 1000, e_gpt3 * 0.429 / 1000))
e_bloom = energy_kwh(1082990, 1, 400)  # Luccioni et al.: GPU hours x 400 W TDP, no PUE
print("  BLOOM, Luccioni 2023:          %.0f kWh x 0.057 kg/kWh = %.2f t; with PUE 1.2: %.1f t"
      % (e_bloom, e_bloom * 0.057 / 1000, e_bloom * 1.2 * 0.057 / 1000))
print("  BLOOM API: 914 kWh / 230768 requests = %.2f Wh per request (GPU share %.2f Wh)"
      % (914e3 / 230768, 688.38e3 / 230768))

print()
print("2. Same job, different data centre: BLOOM's 433196 kWh of chip energy")
for name, pue, grid in [("PUE 1.58, 0.429 kg/kWh", 1.58, 0.429), ("PUE 1.10, 0.429 kg/kWh", 1.10, 0.429),
                        ("PUE 1.10, 0.057 kg/kWh", 1.10, 0.057)]:
    print("  %-24s %7.0f kWh  %6.1f t CO2e" % (name, e_bloom * pue, e_bloom * pue * grid / 1000))

print()
print("3. Moving a 6-hour, 100 kW job to cleaner hours (INVENTED daily grid curve)")
hours = np.arange(24)
grid = 0.30 + 0.12 * np.cos(2 * np.pi * (hours - 19) / 24) - 0.10 * np.exp(-((hours - 13) / 3.0) ** 2)
job = 6
window = np.array([grid[(s + np.arange(job)) % 24].mean() for s in range(24)])
best, worst = int(np.argmin(window)), int(np.argmax(window))
for label, s in [("start 18:00", 18), ("best start %02d:00" % best, best), ("worst start %02d:00" % worst, worst)]:
    print("  %-18s energy %4.0f kWh, %5.1f kg CO2e" % (label, 100 * job, 100 * job * window[s]))
print("  saving vs 18:00: %.0f%%; energy unchanged" % (100 * (1 - window[best] / window[18])))

print()
print("4. Energy per query on one server (INVENTED constants)")
P_IDLE, P_BUSY = 1.0, 2.5            # kW drawn when idle and when computing
TIMES = {"16-bit": (0.40, 0.020), "8-bit": (0.24, 0.016)}  # seconds per batch: fixed + per query
print("  %-8s %6s %10s %16s" % ("weights", "batch", "s/batch", "Wh/query (busy)"))
for prec, (a, c) in TIMES.items():
    for b in [1, 8, 32]:
        t = a + c * b
        print("  %-8s %6d %10.3f %16.4f" % (prec, b, t, P_BUSY * t / b * 1000 / 3600))
print("  with idle power counted, 16-bit, batch 1:")
for rate in [100, 1000, 5000]:
    busy = min(1.0, rate * (0.40 + 0.020) / 3600)
    wh = (P_IDLE * (1 - busy) + P_BUSY * busy) * 1000 / rate
    print("    %5d queries/hour: busy %5.1f%% of the time, %6.2f Wh/query" % (rate, 100 * busy, wh))
