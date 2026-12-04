# A datasheet-style record for a synthetic review dataset: check which required
# fields are missing, compute the composition section from the data itself,
# and compare it with what the authors typed. Everything here is invented.
import numpy as np

rng = np.random.default_rng(1803)

# Synthetic dataset: short product reviews from three regions.
n = 1200
region = rng.choice(["north", "south", "coast"], size=n, p=[0.6, 0.3, 0.1])
p_pos = {"north": 0.65, "south": 0.55, "coast": 0.40}
label = np.array([rng.uniform() < p_pos[r] for r in region]).astype(int)
p_age_missing = {"north": 0.04, "south": 0.10, "coast": 0.35}
age_missing = np.array([rng.uniform() < p_age_missing[r] for r in region])
text_id = rng.integers(0, 10**6, n)
dup_rows = rng.choice(n, 30, replace=False)
text_id[dup_rows] = text_id[rng.choice(np.setdiff1d(np.arange(n), dup_rows), 30)]  # 30 re-posted reviews

# The datasheet as written by the (fictional) dataset team.
REQUIRED = {
    "motivation": ["purpose", "creators", "funding"],
    "composition": ["instances", "count", "sampling", "label", "missing", "splits", "sensitive"],
    "collection": ["mechanism", "timeframe", "collectors", "consent"],
    "preprocessing": ["steps", "raw_kept"],
    "uses": ["intended", "not_for"],
    "distribution": ["license", "access"],
    "maintenance": ["maintainer", "contact", "updates"],
}
sheet = {
    "motivation": {"purpose": "sentiment classifier for a shop", "creators": "review team", "funding": ""},
    "composition": {"instances": "one review each", "count": 1200, "sampling": "unknown",
                    "label": "positive / negative, star rating >= 4", "missing": "age sometimes blank",
                    "splits": "", "sensitive": "region of reviewer"},
    "collection": {"mechanism": "export from shop database", "timeframe": "2024-01 to 2024-06",
                   "collectors": "", "consent": "unknown"},
    "preprocessing": {"steps": "lower-cased, emojis removed", "raw_kept": "no"},
    "uses": {"intended": "product sentiment", "not_for": ""},
    "distribution": {"license": "internal only", "access": "team bucket"},
    "maintenance": {"maintainer": "review team"},
}
claimed = {"positive share": 0.50, "duplicates": 0}

missing, unknown = [], []
for section, fields in REQUIRED.items():
    for f in fields:
        value = sheet.get(section, {}).get(f, "")
        if value == "":
            missing.append(section + "." + f)
        elif value == "unknown":
            unknown.append(section + "." + f)
total = sum(len(v) for v in REQUIRED.values())
print("datasheet check: %d required fields, %d missing, %d answered 'unknown'"
      % (total, len(missing), len(unknown)))
print("  missing:", ", ".join(missing))
print("  unknown:", ", ".join(unknown))

# Composition section computed from the data, not typed by hand.
print()
print("composition (computed from %d rows):" % n)
print("  %-8s %6s %7s %10s %13s" % ("region", "rows", "share", "positive", "age missing"))
for r in ["north", "south", "coast"]:
    m = region == r
    print("  %-8s %6d %7.3f %10.3f %13.3f" % (r, m.sum(), m.mean(), label[m].mean(), age_missing[m].mean()))
print("  %-8s %6d %7.3f %10.3f %13.3f" % ("all", n, 1.0, label.mean(), age_missing.mean()))
n_unique = len(np.unique(text_id))
print("  duplicate rows (same review id): %d, unique reviews: %d" % (n - n_unique, n_unique))
coast_share_of_missing = age_missing[region == "coast"].sum() / age_missing.sum()
print("  share of all missing ages that come from the coast: %.3f" % coast_share_of_missing)

# Compare typed claims with computed values.
print()
print("claims versus data:")
for name, value in [("positive share", round(float(label.mean()), 3)), ("duplicates", int(n - n_unique))]:
    flag = "OK" if abs(value - claimed[name]) < 0.02 else "MISMATCH"
    print("  %-15s claimed %-6s computed %-6s %s" % (name, claimed[name], value, flag))

# What a random 10% test split would contain for the smallest region.
test = rng.permutation(n)[:120]
print()
print("a random 120-row test split holds %d coast reviews (%.3f of the split)"
      % ((region[test] == "coast").sum(), (region[test] == "coast").mean()))
