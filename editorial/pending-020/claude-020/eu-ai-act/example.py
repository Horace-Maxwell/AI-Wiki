# Teaching toy, not legal analysis. It encodes a few article criteria of
# Regulation (EU) 2024/1689 as read for this article, applied to invented
# use-case descriptions. Real classification needs the full text, guidance
# and qualified legal advice.

OJ = "OJ 2024"           # text as published in the Official Journal, 12.7.2024
CONS = "cons. 2026-07-27" # consolidated text as at 27 July 2026

PROHIBITED_OJ = {"social_scoring", "untargeted_face_scraping",
                 "emotion_recognition_work_or_school", "crime_prediction_profiling_only"}
PROHIBITED_NEW = {"nonconsensual_intimate_imagery"}   # Art. 5(1)(ba), amended text
ANNEX_III = {"biometrics", "critical_infrastructure", "education", "employment",
             "essential_services", "law_enforcement", "migration", "justice_democracy"}
GPAI_FLOP_PRESUMPTION = 10 ** 25                     # Art. 51(2)

CASES = [
    ("U1", "infers staff emotions from webcams at work", {"practice": "emotion_recognition_work_or_school"}),
    ("U2", "ranks job applicants, profiles them", {"area": "employment", "profiling": True}),
    ("U3", "scores consumer creditworthiness", {"area": "essential_services", "profiling": True}),
    ("U4", "flags duplicate job applications", {"area": "employment", "narrow_procedural": True}),
    ("U5", "detects payment fraud", {"area": "essential_services", "fraud_detection": True}),
    ("U6", "Annex I product safety part, 3rd-party check", {"annex_i_third_party": True}),
    ("U7", "customer-service chatbot", {"interacts": True}),
    ("U8", "image generator for marketing", {"generates": True}),
    ("U9", "app made to sexualise real people w/o consent", {"practice": "nonconsensual_intimate_imagery", "generates": True}),
    ("U10", "spam filter", {}),
    ("U11", "general-purpose model, 3e24 FLOP", {"gpai_flop": 3 * 10 ** 24}),
    ("U12", "general-purpose model, 2e25 FLOP", {"gpai_flop": 2 * 10 ** 25}),
]

def classify(case, text):
    """Return (category, articles, date the main obligations apply)."""
    if "gpai_flop" in case:
        if case["gpai_flop"] > GPAI_FLOP_PRESUMPTION:
            return "GPAI-systemic", "51(2), 52(1), 53, 55", "2025-08-02"
        return "GPAI", "53", "2025-08-02"
    practice = case.get("practice")
    if practice in PROHIBITED_OJ:
        return "prohibited", "5(1)", "2025-02-02"
    if text == CONS and practice in PROHIBITED_NEW:
        return "prohibited", "5(1)(ba)", "2026-12-02"
    if case.get("annex_i_third_party"):
        return "high-risk-I", "6(1), 8-27", "2027-08-02" if text == OJ else "2028-08-02"
    if case.get("area") in ANNEX_III and not case.get("fraud_detection"):  # Annex III 5(b)
        if case.get("narrow_procedural") and not case.get("profiling"):
            return "6(3)-exempt", "6(3)-(4), 49(2)", "2026-08-02" if text == OJ else "2027-12-02"
        return "high-risk-III", "6(2), 8-27", "2026-08-02" if text == OJ else "2027-12-02"
    if case.get("generates"):
        return "transparency", "50(2)", "2026-08-02"
    if case.get("interacts"):
        return "transparency", "50(1)", "2026-08-02"
    return "minimal", "4", "2025-02-02"

print("Teaching toy, not legal analysis: synthetic use cases mapped by encoded criteria")
print(f"{'id':<4s} {'use case':<46s} {'OJ 2024 text':<26s} {'consolidated 2026-07-27':<26s} articles")
tally = {}
for cid, desc, case in CASES:
    c1, a1, d1 = classify(case, OJ)
    c2, a2, d2 = classify(case, CONS)
    tally[c2] = tally.get(c2, 0) + 1
    print(f"{cid:<4s} {desc:<46s} {c1:<14s}{d1:<12s} {c2:<14s}{d2:<12s} {a2}")
print()
changed = [cid for cid, _, case in CASES if classify(case, OJ) != classify(case, CONS)]
print("rows that differ between the two texts:", ", ".join(changed))
print("categories under the consolidated text:",
      "; ".join(f"{k}={v}" for k, v in sorted(tally.items())))

# Art. 99(3)-(6): maximum fine is the higher of a fixed sum and a turnover share;
# for SMEs (incl. start-ups) the lower of the two.
TIERS = {"Art. 5 prohibition": (35_000_000, 7),
         "operator obligations, Art. 99(4)": (15_000_000, 3),
         "misleading information, Art. 99(5)": (7_500_000, 1)}

def max_fine(tier, turnover, sme=False):
    fixed, pct = TIERS[tier]
    share = turnover * pct // 100
    return min(fixed, share) if sme else max(fixed, share)

print()
print("Maximum administrative fines, Art. 99 (EUR, worldwide annual turnover)")
for tier in TIERS:
    row = []
    for turnover in (50_000_000, 400_000_000, 2_000_000_000):
        row.append(f"{turnover // 10 ** 6:>5d}M -> {max_fine(tier, turnover) / 10 ** 6:7.1f}M")
    print(f"  {tier:<36s} " + " | ".join(row))
print(f"  SME, Art. 5 tier, turnover 50M -> {max_fine('Art. 5 prohibition', 50_000_000, sme=True) / 10 ** 6:.1f}M")
