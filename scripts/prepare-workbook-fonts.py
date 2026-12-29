"""Build the two local print weights from the locked Plus Jakarta Sans package."""

import argparse
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "root", type=Path, help="Working directory for the print scripts"
    )
    root = parser.parse_args().root
    root.mkdir(parents=True, exist_ok=True)
    source = (
        Path(__file__).resolve().parents[1]
        / "node_modules/@fontsource-variable/plus-jakarta-sans/files"
        / "plus-jakarta-sans-latin-wght-normal.woff2"
    )
    with TTFont(source, recalcTimestamp=False) as font:
        for weight in (520, 730):
            face = instantiateVariableFont(font, {"wght": weight}, inplace=False)
            face.flavor = None
            target = root / f"Jakarta{weight}.ttf"
            face.save(target)
            print(target, len(face.getBestCmap()), "characters")


if __name__ == "__main__":
    main()
