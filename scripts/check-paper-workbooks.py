"""Independently render and verify the two AI Wiki paper workbooks.

Use the same working folder as print-paper-workbooks.py.
Requires PyMuPDF, pypdfium2 and NumPy. Does not fetch external links.
"""

from pathlib import Path
from collections import defaultdict
import argparse
import hashlib
import json

import fitz
import numpy as np
import pypdfium2 as pdfium


def inspect_pixels(source, metadata, book):
    """Look inside placed figure and formula regions with a second PDF engine."""
    expressions = defaultdict(list)
    for page, _, rect in metadata["math"]:
        expressions[page].append(tuple(rect))
    count = sum(map(len, expressions.values()))
    assert count == 1600 and len(expressions) == 578
    seen = set()
    pictures = 0
    with pdfium.PdfDocument(source) as viewer:
        assert len(viewer) == len(book) == 888
        for i, page in enumerate(book):
            text = page.get_text()
            assert text.strip() and "\ufffd" not in text, i + 1
            pg = viewer[i]
            bmp = pg.render(scale=1, grayscale=True, draw_annots=False)
            try:
                image = bmp.to_numpy().reshape(bmp.height, bmp.width)
                checksum = hashlib.sha256(image.tobytes()).digest()
                assert checksum not in seen, ("Duplicate", i + 1)
                seen.add(checksum)
                assert np.count_nonzero(image < 185) > 600, ("Empty", i + 1)

                def ink(box):
                    x, y, u, v = map(round, box)
                    assert 0 <= x < u <= bmp.width and 0 <= y < v <= bmp.height, (
                        i + 1,
                        box,
                    )
                    return np.count_nonzero(image[y:v, x:u] < 185)

                for info in page.get_image_info():
                    assert ink(info["bbox"]) > 30, ("Illustration", i + 1)
                    pictures += 1
                for j, box in enumerate(expressions.get(i, [])):
                    assert ink(box) > 20, ("Formula", i + 1, box)
                    x, y, u, v = box
                    for other in expressions[i][:j] + [
                        pos["bbox"] for pos in page.get_image_info()
                    ]:
                        a, b, c, d = other
                        assert min(u, c) <= max(a, x) or min(v, d) <= max(b, y), (
                            "overlap",
                            i + 1,
                            box,
                            other,
                        )
                    for a, b, c, size, _ in metadata["lines"][str(i + 1)]:
                        assert min(u, c) <= max(a, x) or min(v, b) <= max(
                            b - 0.84 * size, y
                        ), ("text on formula", i + 1, box, (a, b, c, size))
            finally:
                bmp.close()
                pg.close()
    assert pictures == 1400
    print(
        source.name,
        len(seen),
        "distinct pages,",
        pictures,
        "illustrations,",
        count,
        "equations",
    )


def destination(link):
    if link["kind"] == fitz.LINK_GOTO:
        return link["page"] + 1
    if link["kind"] == fitz.LINK_NAMED and link.get("view") == "Fit":
        return int(link["page"])
    raise AssertionError(link)


def inspect_links(book, targets, paths, lang):
    """Derive the expected destinations from the route data and page numbers."""
    assert len(targets) == len(set(targets.values())) == 888
    assert len(book.get_toc()) == 267
    inside, sources = {}, {}
    internal = external = turns = 0
    for n, page in enumerate(book, 1):
        inside[n] = set()
        sources[n] = set()
        for link in page.get_links():
            if link["kind"] == fitz.LINK_URI:
                sources[n].add(link["uri"])
                external += 1
                continue
            p = destination(link)
            assert 1 <= p <= len(book), (n, p)
            inside[n].add(p)
            internal += 1
            rect = link["from"]
            if n > 1 and rect.y0 > 790 and rect.x0 > 420:
                assert p == n + (-1 if rect.x0 < 465 else 1), (n, p)
                turns += 1
    assert turns == 2 * (len(book) - 2) + 1
    ids = set()
    assert len(paths) == 32
    for seq in paths:
        path = targets[seq["id"]]
        key = targets[seq["id"] + "-answer"]
        assert path in inside[2] and key in inside[path], seq["id"]
        for record in seq["papers"]:
            paper = record["id"]
            assert paper not in ids
            ids.add(paper)
            model, chart, answer = (
                targets[paper + suffix] for suffix in ("", "-evidence", "-answer")
            )
            steps = targets[paper + "-steps"]
            # The two run labels must survive PDF font embedding. Count the
            # input headings plus all three pairs of intermediate readings.
            labels = ("Start", "Then") if lang == "en" else ("第一次", "第二次")
            walked = "".join(book[steps - 1].get_text().split())
            assert all(walked.count(label) >= 4 for label in labels), (paper, steps)
            assert model in inside[path] and {chart, steps}.issubset(
                inside[model]
            ), paper
            assert len(book[model - 1].get_image_info()) == 1, paper
            assert (
                model in inside[steps] and len(book[steps - 1].get_image_info()) == 6
            ), paper
            assert steps == model + 1
            equation_sheet = len(record["runs"][0]["parts"]) != 3
            assert chart == steps + 1 + int(equation_sheet)
            if equation_sheet:
                detail = targets[paper + "-math"]
                assert detail == steps + 1 and detail in inside[steps]
                assert {model, chart}.issubset(inside[detail])
            else:
                assert chart in inside[steps], paper
            assert {path, key, model, answer}.issubset(inside[chart]), paper
            assert chart in inside[key] and {model, chart}.issubset(
                inside[answer]
            ), paper
            assert record["primary"] in sources[model], paper
            for n in [chart, answer]:
                assert {record["primary"], record["companion"]}.issubset(sources[n]), (
                    paper,
                    n,
                )
    assert len(ids) == 200
    print(
        internal,
        "internal links,",
        external,
        "external links,",
        turns,
        "page turns,",
        len(ids),
        "paper and companion pairs",
    )
    return inside


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root", type=Path, help="Working folder with sheets.json and measures files"
    )
    parser.add_argument("--out", type=Path, default=Path("output/pdf"))
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run Python without -O to enable the checks.")
    sheets = json.loads((args.root / "sheets.json").read_bytes())
    editions = []
    for lang in ("en", "zh"):
        file = args.out / f"AI-Wiki-200-{lang}.pdf"
        data = json.loads((args.root / f"measures-{lang}.json").read_bytes())
        with fitz.open(file) as book:
            links = inspect_links(book, data["targets"], sheets[lang], lang)
            inspect_pixels(file, data, book)
            editions.append((data["targets"], links))
        print(hashlib.sha256(file.read_bytes()).hexdigest())
    assert editions[0] == editions[1], "The English and Chinese page maps differ"


if __name__ == "__main__":
    main()
