"""Extract layout text while keeping the PDF viewer's one-based page numbers.

Some embedded plot fonts emit a literal form feed. Splitting pdftotext output
on that character alone shifts every later citation. Compare the number of
pages with pdfinfo, falling back to physical page ranges on disagreement.
"""

from pathlib import Path
import re
import subprocess


def _read(command):
    return subprocess.run(
        command, check=True, capture_output=True, encoding="utf-8", errors="replace",
    ).stdout


def pages_of_pdf(file: Path) -> list[str]:
    path = str(file.resolve())
    info = _read(["pdfinfo", path])
    match = re.search(r"^Pages:[ \t]+(\d+)[ \t]*$", info, re.MULTILINE)
    if not match or int(match[1]) < 1:
        raise ValueError("PDF page count unavailable")
    count = int(match[1])
    base = ["pdftotext", "-layout"]
    text = _read([*base, path, "-"])
    # Poppler terminates every page, even a blank page, with one form feed.
    if text.endswith("\f") and text.count("\f") == count:
        return text[:-1].split("\f")
    pages = []
    for n in range(1, count + 1):
        part = _read([*base, "-f", str(n), "-l", str(n), path, "-"])
        pages.append(part.removesuffix("\f").replace("\f", " "))
    if text.strip() and not any(page.strip() for page in pages):
        raise ValueError("Individual page extraction lost the PDF text")
    return pages


def with_page_numbers(pages: list[str]) -> str:
    """Skip empty page bodies while counting their physical positions."""
    return "".join(
        f"=== page {n} ===\n{body}\n"
        for n, body in enumerate(pages, 1) if body.strip()
    )
