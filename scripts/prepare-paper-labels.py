"""Recreate OFL label outlines for builds with no system Chinese fonts.

Run once after changing the label alphabet. No font software is fetched or
executed here. Pass the original font explicitly. See THIRD_PARTY_NOTICES.md.
"""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.roundingPen import RoundingPen

source = Path(sys.argv[1])
expected = 'ca094f6b0001fb048ca39ddd797a0cdb0179e1e55c6561e111c49c3e6a61d7b7'
if hashlib.sha256(source.read_bytes()).hexdigest() != expected:
    raise SystemExit('Expected Noto Sans CJK SC Medium, release Sans2.004')
folder = Path('vendor/paper-labels')
latin = Path('node_modules/@fontsource-variable/plus-jakarta-sans')
faces = [
    TTFont(latin / 'files/plus-jakarta-sans-latin-wght-normal.woff2'),
    TTFont(source)
]
glyphs = [faces[0].getGlyphSet(location={'wght': 620}), faces[1].getGlyphSet()]
maps = [face.getBestCmap() for face in faces]
chars = subprocess.check_output(['node','--import','tsx','scripts/paper-labels.mjs']).decode('utf-8')
lines=[]
missing=[]
for c in chars:
    # Some subsets omit raised/lowered digits. Derive them from the same
    # base numerals, scaled to 65% with the baseline moved up or down.
    glyph, size, shift = {'⁰':('0',.65,-310),'⁸':('8',.65,-310),'¹':('1',.65,-310),'⁻':('−',.65,-310),
                          '₁':('1',.65,145),'₂':('2',.65,145)}.get(c,(c,1,0))
    i = 0 if ord(glyph) in maps[0] else 1
    if ord(glyph) not in maps[i]:
        missing.append(c)
        continue
    gs=glyphs[i]
    name=maps[i][ord(glyph)]
    g=gs[name]
    scale=size*1000/faces[i]['head'].unitsPerEm
    drawing=SVGPathPen(gs)
    g.draw(TransformPen(RoundingPen(drawing), (scale,0,0,-scale,0,shift)))
    bounds=BoundsPen(gs)
    g.draw(TransformPen(RoundingPen(bounds), (scale,0,0,-scale,0,shift)))
    box=[round(n) for n in (bounds.bounds or (0,0,0,0))]
    advance=round(g.width*scale)
    lines.append(json.dumps([c,advance,*box,drawing.getCommands()],ensure_ascii=False,separators=(',',':')))
if missing:
    raise SystemExit('Missing shapes '+repr(missing))
folder.mkdir(parents=True,exist_ok=True)
(folder/'Latin-LICENSE.txt').write_text('\n'.join(t.rstrip() for t in (latin/'LICENSE').read_text().splitlines()).strip()+'\n')
(folder/'glyphs.json').write_text('[\n'+',\n'.join(lines)+'\n]\n')
print(len(chars),'characters',sum(len(k)for k in lines),'outline bytes')
