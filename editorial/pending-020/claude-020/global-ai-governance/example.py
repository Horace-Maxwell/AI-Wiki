# A hand-coded comparison of nine AI governance texts, summarising only what the read texts
# (or, for the Council of Europe convention, a UK government page) state. Not legal analysis.
from datetime import date

# binding: "yes" or "no" only where a read source says so; otherwise "not stated".
# listed: number of participants the read text itself lists (None if it lists none).
INSTRUMENTS = [
    dict(key="OECD-REC", name="OECD Recommendation on AI", body="OECD Council",
         when=date(2019, 5, 22), level="international", binding="no",
         basis="OECD: Recommendations are not legally binding",
         addressees="adhering states; all AI actors", scope="AI systems in general",
         units="5 principles + 5 recommendations", listed=None, cites=[]),
    dict(key="UNESCO-REC", name="UNESCO Recommendation on the Ethics of AI", body="UNESCO General Conference",
         when=date(2021, 11, 23), level="international", binding="no",
         basis="member states apply it on a voluntary basis",
         addressees="member states; all AI actors", scope="AI ethics within UNESCO's mandate",
         units="4 values + 10 principles + 11 policy areas", listed=None, cites=[]),
    dict(key="G7-GP", name="Hiroshima Guiding Principles", body="G7 (welcomed by leaders)",
         when=date(2023, 10, 30), level="international", binding="not stated",
         basis="non-exhaustive living document",
         addressees="organisations developing advanced AI", scope="most advanced AI systems",
         units="11 principles", listed=None, cites=["OECD-REC"]),
    dict(key="G7-COC", name="Hiroshima Code of Conduct", body="G7 (welcomed by leaders)",
         when=date(2023, 10, 30), level="international", binding="no",
         basis="provides voluntary guidance",
         addressees="organisations developing advanced AI", scope="most advanced AI systems",
         units="11 actions", listed=None, cites=["OECD-REC"]),
    dict(key="BLETCHLEY", name="Bletchley Declaration", body="countries at the AI Safety Summit",
         when=date(2023, 11, 1), level="international", binding="not stated",
         basis="a declaration; no legal effect stated",
         addressees="the signing governments", scope="AI, with a focus on frontier AI",
         units="one declaration", listed=29, cites=[]),
    dict(key="UNGA-78/265", name="UN General Assembly resolution 78/265", body="UN General Assembly",
         when=date(2024, 3, 21), level="international", binding="not stated",
         basis="encourages and calls upon states",
         addressees="member states; other stakeholders", scope="AI systems in the non-military domain",
         units="13 operative paragraphs", listed=None, cites=["UNESCO-REC"]),
    dict(key="COE-CONV", name="Council of Europe Framework Convention on AI", body="Council of Europe",
         when=date(2024, 9, 5), level="international", binding="yes",
         basis="UK government calls it the first legally-binding international AI treaty",
         addressees="states that sign and ratify", scope="AI and human rights, democracy, rule of law",
         units="treaty (text not read)", listed=None, cites=[]),
    dict(key="UNGA-79/325", name="UN General Assembly resolution 79/325", body="UN General Assembly",
         when=date(2025, 8, 26), level="international", binding="not stated",
         basis="establishes a scientific panel and a dialogue",
         addressees="UN bodies; member states", scope="AI in the non-military domain",
         units="12 operative paragraphs", listed=None, cites=["UNGA-78/265"]),
    dict(key="CN-GENAI", name="China Interim Measures for Generative AI Services", body="CAC and 6 other bodies",
         when=date(2023, 8, 15), level="domestic", binding="yes",
         basis="penalty provisions in Article 21",
         addressees="providers of public generative AI services", scope="generative AI services to the public in China",
         units="24 articles", listed=None, cites=[]),
]

print("Instruments (date = adoption, welcome, signature or entry into force; see notes):")
for r in sorted(INSTRUMENTS, key=lambda r: r["when"]):
    print("  %s  %-12s %-13s binding: %-10s scope: %s" % (r["when"], r["key"], r["level"], r["binding"], r["scope"]))

def count(field):
    out = {}
    for r in INSTRUMENTS:
        out[r[field]] = out.get(r[field], 0) + 1
    return dict(sorted(out.items()))

print()
print("Counts derived from the table above (n = %d):" % len(INSTRUMENTS))
print("  by level:   ", count("level"))
print("  by binding: ", count("binding"))
print("  by year:    ", dict(sorted({y: sum(r["when"].year == y for r in INSTRUMENTS) for y in {r["when"].year for r in INSTRUMENTS}}.items())))
intl = [r for r in INSTRUMENTS if r["level"] == "international"]
intl_binding = [r["key"] for r in intl if r["binding"] == "yes"]
print("  international texts stated as binding: %d of %d -> %s" % (len(intl_binding), len(intl), intl_binding))
org = [r["key"] for r in INSTRUMENTS if r["addressees"].startswith(("organisations", "providers"))]
print("  texts whose main addressees are organisations or providers, not states: %d -> %s" % (len(org), org))

print()
print("Which text explicitly builds on or recalls which (edges stated in the read texts):")
indeg = {}
for r in INSTRUMENTS:
    for c in r["cites"]:
        print("  %-12s -> %s" % (r["key"], c))
        indeg[c] = indeg.get(c, 0) + 1
print("  times referenced:", dict(sorted(indeg.items())))

print()
bl = next(r for r in INSTRUMENTS if r["key"] == "BLETCHLEY")
print("Bletchley list: %d entries (28 countries + the EU); 1 later joiner (New Zealand, 2024-10-23) -> %d"
      % (bl["listed"], bl["listed"] + 1))
first, last = min(r["when"] for r in intl), max(r["when"] for r in intl)
print("Span of the international texts: %s to %s = %d days" % (first, last, (last - first).days))
oecd = next(r for r in INSTRUMENTS if r["key"] == "OECD-REC")
coe = next(r for r in INSTRUMENTS if r["key"] == "COE-CONV")
print("OECD Recommendation to UK signature of the CoE convention: %d days" % (coe["when"] - oecd["when"]).days)
