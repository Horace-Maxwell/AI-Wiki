# Responsible AI in miniature: (1) coding a small synthetic set of "guideline
# documents" into principles and counting how often principles appear and
# co-occur; (2) a documentation-completeness check that gates a release.
# The documents, models and fields are invented for teaching. Only the
# JOBIN_TABLE2 counts are published figures (Jobin, Ienca & Vayena, Table 2).
from itertools import combinations

# Code book: raw phrases a coder might tag -> principle (grouping in the
# spirit of Jobin et al.'s "included codes"; the phrase list is ours).
CODE_BOOK = {
    "explainability": "transparency", "disclosure": "transparency",
    "interpretability": "transparency",
    "fairness": "justice", "non-discrimination": "justice",
    "bias mitigation": "justice", "redress": "justice",
    "safety": "non-maleficence", "security": "non-maleficence",
    "harm prevention": "non-maleficence",
    "accountability": "responsibility", "liability": "responsibility",
    "privacy": "privacy", "data protection": "privacy",
    "well-being": "beneficence", "social good": "beneficence",
    "consent": "autonomy", "human control": "autonomy",
    "trust": "trust", "environment": "sustainability",
    "dignity": "dignity", "solidarity": "solidarity",
}

# Twelve synthetic documents: (issuer type, tagged phrases, transparency means).
# A phrase may be tagged several times in one document.
DOCS = {
    "D01": ("company", ["explainability", "fairness", "safety", "privacy",
                        "explainability", "trust"], ["plain-language explanation"]),
    "D02": ("company", ["disclosure", "bias mitigation", "security",
                        "accountability", "well-being"], ["notify users of AI use"]),
    "D03": ("government", ["explainability", "non-discrimination", "harm prevention",
                           "liability", "data protection", "consent"], ["external audit"]),
    "D04": ("government", ["fairness", "redress", "safety", "accountability",
                           "privacy", "dignity"], []),
    "D05": ("ngo", ["disclosure", "non-discrimination", "redress", "accountability",
                    "privacy", "human control", "solidarity"], ["publish source code"]),
    "D06": ("academic", ["interpretability", "fairness", "safety", "well-being",
                         "environment"], ["plain-language explanation"]),
    "D07": ("company", ["explainability", "safety", "security", "accountability",
                        "trust", "social good"], ["model documentation"]),
    "D08": ("intergovernmental", ["disclosure", "fairness", "safety", "accountability",
                                  "privacy", "well-being", "environment"],
            ["notify users of AI use", "plain-language explanation"]),
    "D09": ("government", ["fairness", "harm prevention", "data protection",
                           "consent"], []),
    "D10": ("ngo", ["explainability", "bias mitigation", "accountability", "privacy",
                    "dignity"], ["external audit"]),
    "D11": ("company", ["disclosure", "fairness", "fairness", "safety", "trust"],
            ["model documentation"]),
    "D12": ("academic", ["explainability", "safety", "liability", "human control"],
            ["publish source code"]),
}

N = len(DOCS)
doc_principles = {d: {CODE_BOOK[p] for p in tags} for d, (_, tags, _) in DOCS.items()}
mentions = {}
for _, tags, _ in DOCS.values():
    for p in tags:
        mentions[CODE_BOOK[p]] = mentions.get(CODE_BOOK[p], 0) + 1
doc_counts = {}
for ps in doc_principles.values():
    for p in ps:
        doc_counts[p] = doc_counts.get(p, 0) + 1

print(f"Part 1: coding {N} synthetic guideline documents")
print("principle         docs  share  mentions  >half?")
order = sorted(doc_counts, key=lambda p: (-doc_counts[p], p))
for p in order:
    share = doc_counts[p] / N
    flag = "yes" if doc_counts[p] > N / 2 else ""
    print(f"  {p:<15} {doc_counts[p]:>4}  {share:5.2f}  {mentions[p]:>8}  {flag}")
in_all = [p for p in order if doc_counts[p] == N]
print("principles in every document:", in_all if in_all else "none")

top5 = order[:5]
print("\nJaccard co-occurrence among the five most frequent principles")
for a, b in combinations(top5, 2):
    da = {d for d, ps in doc_principles.items() if a in ps}
    db = {d for d, ps in doc_principles.items() if b in ps}
    print(f"  {a:<15} {b:<15} both {len(da & db):>2}  J = {len(da & db) / len(da | db):.2f}")

means = {}
for _, tags, how in DOCS.values():
    for m in how:
        means[m] = means.get(m, 0) + 1
n_transp = doc_counts["transparency"]
n_with_means = sum(1 for d, (_, _, how) in DOCS.items()
                   if how and "transparency" in doc_principles[d])
print(f"\ntransparency: in {n_transp} documents, {n_with_means} name a means, "
      f"{len(means)} different means:")
for m in sorted(means, key=lambda m: (-means[m], m)):
    print(f"  {m:<28} {means[m]}")

by_type = {}
for d, (kind, _, _) in DOCS.items():
    by_type.setdefault(kind, []).append(d)
print("\nshare of documents naming 'justice', by issuer type")
for kind in sorted(by_type):
    ds = by_type[kind]
    k = sum(1 for d in ds if "justice" in doc_principles[d])
    print(f"  {kind:<18} {k}/{len(ds)}")

JOBIN_TABLE2 = {"transparency": 73, "justice & fairness": 68, "non-maleficence": 60,
                "responsibility": 60, "privacy": 47, "beneficence": 41,
                "freedom & autonomy": 34, "trust": 28, "sustainability": 14,
                "dignity": 13, "solidarity": 6}
print("\nPublished counts out of 84 documents (Jobin et al., Table 2) as shares")
for p, c in JOBIN_TABLE2.items():
    print(f"  {p:<19} {c:>2}/84 = {c / 84:.3f}{'  > half' if c > 42 else ''}")

print("\nPart 2: documentation completeness gate (synthetic model records)")
FIELDS = {  # field -> critical?
    "intended_use": True, "out_of_scope_uses": True, "training_data_source": True,
    "evaluation_data": True, "metrics_by_group": True, "known_limitations": True,
    "human_oversight": False, "risk_owner": True, "appeal_channel": False,
    "doc_model_version": True,
}
RECORDS = {
    "triage-v3": {"intended_use": "route support tickets", "out_of_scope_uses": "medical advice",
                  "training_data_source": "tickets 2023-2024", "evaluation_data": "held-out 2025 tickets",
                  "metrics_by_group": "accuracy by language", "known_limitations": "weak on rare languages",
                  "human_oversight": "agent confirms routing", "risk_owner": "support ops lead",
                  "appeal_channel": "", "doc_model_version": "v3"},
    "loan-pre-screen-v2": {"intended_use": "flag applications for manual review",
                           "out_of_scope_uses": "", "training_data_source": "applications 2019-2023",
                           "evaluation_data": "2024 applications", "metrics_by_group": "",
                           "known_limitations": "", "human_oversight": "officer decides",
                           "risk_owner": "credit risk team", "appeal_channel": "branch form",
                           "doc_model_version": "v2"},
    "photo-tagger-v5": {"intended_use": "suggest album tags", "out_of_scope_uses": "identify people",
                        "training_data_source": "licensed stock photos", "evaluation_data": "stock test split",
                        "metrics_by_group": "recall by skin-tone bucket", "known_limitations": "low light",
                        "human_oversight": "", "risk_owner": "media team",
                        "appeal_channel": "", "doc_model_version": "v4"},
}
DEPLOYED = {"triage-v3": "v3", "loan-pre-screen-v2": "v2", "photo-tagger-v5": "v5"}
for name, rec in RECORDS.items():
    filled = [f for f in FIELDS if rec.get(f, "").strip()]
    missing = [f for f in FIELDS if f not in filled]
    stale = rec["doc_model_version"] != DEPLOYED[name]
    crit = [f for f in missing if FIELDS[f]] + (["doc_model_version (stale)"] if stale else [])
    status = "BLOCK" if crit else "pass"
    print(f"  {name:<19} complete {len(filled)}/{len(FIELDS)} = {len(filled) / len(FIELDS):.1f}  {status}")
    if missing:
        print(f"    missing: {', '.join(missing)}")
    if stale:
        print(f"    record describes {rec['doc_model_version']}, deployed {DEPLOYED[name]}")
