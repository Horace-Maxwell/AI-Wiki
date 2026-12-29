"""Typeset a pair of illustrated workbooks from paper-print-input.mjs and checked notebooks.

Run the print commands in docs/DEVELOPMENT.md. Only local, first-party records
and diagrams are used. ReportLab draws the page, charts and navigation.
PyMuPDF places the typeset KaTeX pages and verifies every destination.
"""

from pathlib import Path
import argparse
import base64
import hashlib
import json
import re
import os
import unicodedata
from functools import lru_cache
from collections import Counter
from io import BytesIO

import fitz
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# 210 x 297 mm portrait, 16 mm side margins. Coordinates below start at the top left.
W, H = 595.276, 841.89
left, right = 44, 551
width = right - left
navy = "#102143"
blue = "#214AC8"
teal = "#006B64"
copper = "#A14406"
ink = "#192D4B"
mute = "#455A79"
faint = "#D1DEEC"
cool = "#F0F5FF"
cyan = "#EAF8F6"
cream = "#FFF4E6"
paper = "#FFFFFF"
swatches = [blue, teal, "#6645AC", "#985125"]


@lru_cache(None)
def color(c):
    return HexColor(c)


supers = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁻ᵀ", "0123456789−T"))
subscripts = dict(zip("₀₁₂₃₄₅₆₇₈₉ᵢᵤᵥₐₒₓₖₙₚₛₜⱼ꜀", "0123456789iuvaoxknpstjc"))


def fonts(root):
    # Font inputs are local. Never package the complete font files.
    for name, path, face in [
        ("Book", root / "Jakarta520.ttf", 0),
        ("Bold", root / "Jakarta730.ttf", 0),
        (
            "SC",
            os.getenv("PAPER_CJK_REGULAR", "/System/Library/Fonts/STHeiti Light.ttc"),
            int(os.getenv("PAPER_CJK_INDEX", "1")),
        ),
        (
            "Strong",
            os.getenv("PAPER_CJK_MEDIUM", "/System/Library/Fonts/STHeiti Medium.ttc"),
            int(os.getenv("PAPER_CJK_INDEX", "1")),
        ),
    ]:
        font = TTFont(name, str(path), subfontIndex=face)
        if name in ("Book", "Bold"):
            font.face.name = ("WikiStudyText-" + name).encode()
        pdfmetrics.registerFont(font)


@lru_cache(None)
def metric(ch, bold):
    k = ch
    r = 1.0
    y = 0
    if ch in supers:
        k = supers[ch]
        r = 0.71
        y = -0.36
    if ch in subscripts:
        k = subscripts[ch]
        r = 0.72
        y = 0.2
    for face in ("Bold", "Strong", "SC") if bold else ("Book", "SC", "Strong"):
        font = pdfmetrics.getFont(face)
        if ord(k) in font.face.charWidths:
            return k, face, r, y, font.stringWidth(k, r)
    raise ValueError((repr(ch), ord(ch), unicodedata.name(ch, "?")))


def clean(s):
    return (
        unicodedata.normalize("NFC", str(s))
        .replace("\u00a0", " ")
        .replace("\u3000", " ")
        .replace("ᾱ", "α\u0304")
    )


def measure(s, size=1, bold=False):
    return sum(metric(c, bold)[-1] for c in clean(s)) * size


NO_START = set("·:?!,，。！？：；、.,)）】》”’』」%…")
NO_END = set("(（“‘【《「『")
TOK = re.compile(
    r"(?:[\x21-\x7e\u00c0-\u02ff\u0300-\u036f\u0370-\u03ff\u1d00-\u1dff\u2010-\u2011\u2070-\u209f\u2212\u00b2\u00b3\u00b9])+|\s+|.",
    re.S,
)


@lru_cache(70000)
def wrap(s, maxw, sz, bold=False):
    words = []
    for token in TOK.findall(clean(s)):
        if (
            words
            and (token[0] in NO_START or words[-1][-1] in NO_END)
            and not words[-1].isspace()
        ):
            words[-1] += token
        else:
            words.append(token)
    lines = []
    line = ""
    x = 0.0
    for tok in words:
        if tok.isspace():
            if line:
                line += " "
                x += measure(" ", sz, bold)
            continue
        w = measure(tok, sz, bold)
        if line and x + w > maxw + 0.02:
            lines.append(line.rstrip())
            line = ""
            x = 0
        if w > maxw + 0.02:
            for c in tok:
                if x + measure(c, sz, bold) > maxw + 0.02:
                    lines.append(line)
                    line = ""
                    x = 0
                line += c
                x += measure(c, sz, bold)
        else:
            line += tok
            x += w
    if line.strip():
        lines.append(line.rstrip())
    return lines


def number(n):
    return f"{n:02d}"


def labelnum(n):
    return f"{n:03d}"


class Workbook:
    def __init__(self, root, out, data, lang, site):
        self.root = root
        self.out = out
        self.data = data
        self.lang = lang
        self.zh = lang == "zh"
        self.site = site
        self.form = json.loads((root / "equations.json").read_bytes())
        self.eqpdf = fitz.open(root / "equations.pdf")
        assert len(self.form["boxes"]) == len(self.eqpdf)
        self.sketch = root / ("base-" + lang + ".pdf")
        self.c = Canvas(
            str(self.sketch),
            pagesize=(W, H),
            invariant=1,
            pageCompression=1,
            initialFontName="Book",
            initialFontSize=10,
        )
        self.title = self.t(
            "AI Wiki  /  200 papers in 32 reading paths",
            "AI Wiki  /  200 篇论文，32 条串读路线",
        )
        self.c.setAuthor("AI Wiki")
        self.c.setTitle(self.title)
        self.c.setCreator("AI Wiki · ReportLab & KaTeX")
        self.c.setSubject(
            self.t(
                "Worked examples and evidence checks for AI papers",
                "人工智能论文的计算示例与证据练习",
            )
        )
        self.count = 0
        self.targets = {}
        self.to_place = []
        self.urls = []
        self.links = []
        self.measures = []
        self.layout = {}
        self.stack = []
        self.scratch = False
        self.minEquation = 100
        self.rendered = Counter()

    def t(self, en, zh):
        return zh if self.zh else en

    def block(self, x, y, w, h, bg, rad=0, stroke=None):
        if self.scratch:
            return
        assert w >= 0 and h >= 0, (self.count, x, y, w, h)
        self.c.setFillColor(color(bg))
        if stroke:
            self.c.setStrokeColor(color(stroke))
            self.c.setLineWidth(0.7)
        if rad:
            self.c.roundRect(
                x,
                H - y - h,
                w,
                h,
                min(rad, h / 2, w / 2),
                fill=1,
                stroke=int(stroke is not None),
            )
        else:
            self.c.rect(x, H - y - h, w, h, fill=1, stroke=int(stroke is not None))

    def rule(self, x, y, x2, y2=None, tone=faint, thick=0.65):
        if self.scratch:
            return
        self.c.setStrokeColor(color(tone))
        self.c.setLineWidth(thick)
        self.c.line(x, H - y, x2, H - (y if y2 is None else y2))

    def dot(self, x, y, r, c):
        if self.scratch:
            return
        self.c.setFillColor(color(c))
        self.c.circle(x, H - y, r, fill=1, stroke=0)

    def words(self, x, y, s, size=10, bold=False, c=ink, align="left", limit=None):
        s = clean(s)
        w = measure(s, size, bold)
        if limit and w > limit:
            size *= limit / w
            w = limit
        if align == "right":
            x -= w
        elif align == "center":
            x -= w / 2
        if self.scratch:
            return w
        assert x > 15 and x + w < W - 15 and 9 < y < H - 15 and size >= 6.8, (
            self.count,
            x,
            y,
            s[:49],
            size,
            w,
        )
        self.stack.append(
            (round(x, 2), round(y, 2), round(x + w, 2), round(size, 2), s)
        )
        self.c.setFillColor(color(c))
        part = []

        def draw(start, values):
            if not values:
                return
            text = "".join(v[0] for v in values)
            _, font, r, shift, _ = values[0]
            self.c.setFont(font, size * r)
            self.c.drawString(start, H - y - shift * size, text)

        start = x
        for ch in s:
            m = metric(ch, bold)
            if part and part[-1][1:4] != m[1:4]:
                draw(start, part)
                part = []
                start = x
            part.append(m)
            x += m[4] * size
        draw(start, part)
        return w

    def para(
        self, x, y, text, w, sz=10.6, bold=False, c=ink, leading=1.38, center=False
    ):
        ls = wrap(text, w, sz, bold)
        for i, s in enumerate(ls):
            self.words(
                x + (w / 2 if center else 0),
                y + sz * (1 + leading * i),
                s,
                sz,
                bold,
                c,
                "center" if center else "left",
            )
        return y + len(ls) * sz * leading

    def big(self, x, y, text, w, sz=20, color=navy, maxlines=2):
        while len(wrap(text, w, sz, True)) > maxlines and sz > 12:
            sz -= 0.5
        return self.para(x, y, text, w, sz, True, color, 1.19)

    def jump(self, x, y, w, h, target):
        if self.scratch:
            return
        box = (x, H - y - h, x + w, H - y)
        if target.startswith(("https://", "http://")):
            self.c.linkURL(target, box, relative=0, thickness=0)
            self.urls.append((self.count, target))
        else:
            self.c.linkAbsolute("", target, box, thickness=0)
            self.links.append((self.count, target))

    def illustration(self, raw, x, y, w, h):
        if self.scratch:
            return
        img = ImageReader(BytesIO(raw))
        self.c.drawImage(
            img, x, H - y - h, w, h, mask="auto", preserveAspectRatio=True, anchor="c"
        )
        self.rendered["images"] += 1

    def equation(self, index, x, y, w, h, sz=13.0):
        box = fitz.Rect(self.form["boxes"][index])
        z = min(sz / (27 * 0.75 * 1.21), w / box.width, h / box.height)
        if self.scratch:
            return
        dx = box.width * z
        dy = box.height * z
        self.minEquation = min(self.minEquation, z * 27 * 0.75 * 1.21)
        l = x + (w - dx) / 2
        t = y + (h - dy) / 2
        self.to_place.append((self.count - 1, index, [l, t, l + dx, t + dy]))
        self.rendered["equations"] += 1

    def start(self, key, bookmark=None, level=0):
        assert key not in self.targets, key
        assert self.order[self.count] == key
        self.count += 1
        self.stack = []
        self.targets[key] = self.count
        self.c.bookmarkPage(key)
        if bookmark:
            self.c.addOutlineEntry(bookmark, key, level=level, closed=True)

    def done(self):
        assert not self.scratch
        # Fail before delivery if runs collide. Label and answer columns use
        # different type sizes, so account for both baselines.
        for i, (x, y, r, s, t) in enumerate(self.stack):
            for a, b, c, d, u in self.stack[i + 1 :]:
                if min(r, c) <= max(x, a):
                    continue
                if 0 <= y - b < s * 0.97 or 0 <= b - y < d * 0.97:
                    raise ValueError((self.count, t, u, x, y, a, b))
        self.layout[self.count] = self.stack
        self.c.showPage()

    def heading(self, label, right_text, index=0):
        self.block(left, 29, 14, 14, blue, 4)
        self.block(left + 4, 33, 6, 6, paper, 1.4)
        self.words(left + 21, 40, "AI Wiki", 10, True, navy)
        self.rule(left + 72, 31, left + 72, 42)
        self.words(left + 84, 40, label, 9.4, True, blue, limit=286)
        self.words(right, 40, right_text, 8.8, True, mute, "right", limit=125)
        self.rule(left, 55, right)

    def footer(self, center, where):
        # Only the middle link is contextual. Prev and Next turn a single leaf.
        back = self.order[self.count - 2] if self.count > 1 else None
        forward = self.order[self.count] if self.count < len(self.order) else None
        self.rule(left, 790, right)
        self.words(left, 809, self.t("Contents", "目录"), 9.4, True, blue)
        self.jump(left - 3, 794, 59, 24, "contents")
        if center:
            self.words(W / 2, 809, center, 9.3, True, blue, "center", limit=263)
            self.jump(W / 2 - 132, 795, 264, 23, where)
        if back:
            self.words(
                right - 83, 809, self.t("Prev", "上页"), 8.4, True, blue, "right"
            )
            self.jump(right - 115, 795, 39, 23, back)
        if forward:
            self.words(
                right - 43, 809, self.t("Next", "下页"), 8.4, True, blue, "right"
            )
            self.jump(right - 72, 795, 36, 23, forward)
        self.words(right, 809, labelnum(self.count), 9.5, True, navy, "right")

    def section(self, x, y, num, name, accent=blue):
        self.block(x, y, 18, 17, accent, 4)
        self.words(x + 9, y + 12.2, num, 8.8, True, paper, "center")
        self.words(x + 25, y + 12.3, name, 11.6, True, navy)
        return y + 23

    def inputfields(self, p):
        f = self.site / self.lang / "examples" / "papers" / (p["id"] + ".ipynb")
        notebook = json.loads(f.read_bytes())
        sections = {c["id"]: c for c in notebook["cells"]}
        base = sections["start-math"]["attachments"]
        after = sections["then-math"]["attachments"]
        assert p["title"] in sections["guide"]["source"].splitlines()[0].replace(
            "\\", ""
        ), (p["id"], sections["guide"]["source"].splitlines()[0])
        assert self.form["eqs"][p["equation"]] in sections["mechanism"]["source"], p[
            "id"
        ]
        if p["math"] is not None:
            assert self.form["eqs"][p["math"]] in sections["path-answer"]["source"]
        assert p["claim"]["target"] in (0, 1)
        assert len(base) == len(after) == 3, p["id"]
        extract = lambda c: [
            base64.b64decode(v["image/png"], validate=True)
            for _, v in sorted(c.items())
        ]
        # Validate the input for every plotted substitution against the cell
        # in the distributed book. A changed exercise requires a fresh build.
        for j, key in enumerate(("start-math", "then-math")):
            cell = sections[key]
            assert list(cell["attachments"]) == [
                key.split("-")[0] + f"-{i}.png" for i in range(1, 4)
            ]
            for part in p["runs"][j]["parts"]:
                for index in part["math"]:
                    assert self.form["eqs"][index] in cell["source"], p["id"]
        plot = base64.b64decode(
            sections["plot"]["attachments"]["inputs.png"]["image/png"], validate=True
        )
        return plot, (extract(base), extract(after))

    def flex(self, fn, ceiling=778):
        # The same text runs through the measuring pass and the drawing pass.
        self.scratch = True
        opts = [
            (12, 1.1),
            (11.7, 1.05),
            (11.4, 1.0),
            (11.1, 0.98),
            (10.9, 0.94),
            (10.65, 0.88),
            (10.4, 0.84),
            (10.2, 0.80),
            (10, 0.76),
            (9.8, 0.72),
            (9.6, 0.68),
            (9.4, 0.65),
            (9.2, 0.62),
            (9, 0.6),
        ]
        for size, gap in opts:
            end = fn(size, gap)
            if end <= ceiling:
                break
        assert end <= ceiling, ("overflow", self.count, end)
        self.scratch = False
        end = fn(size, gap)
        self.measures.append([self.count, size, gap, end])
        return end

    def cover(self):
        self.start("cover", self.t("Start here", "从这里开始"))
        self.block(0, 0, W, 391, navy)
        self.block(44, 39, 20, 20, "#527CFF", 5)
        self.block(50, 45, 8, 8, paper, 1.7)
        self.words(72, 55, "AI Wiki", 16, True, paper)
        self.words(
            right,
            54,
            self.t("STUDY EDITION    /    EN", "研读版    /    中文"),
            10,
            True,
            "#CDDAFE",
            "right",
        )
        self.words(
            left,
            113,
            self.t("THE PAPER WORKBOOK", "人工智能研究手册"),
            13,
            True,
            "#9BB7FF",
        )
        self.words(
            left,
            175,
            self.t("200 AI papers", "200 篇 AI 论文"),
            43,
            True,
            paper,
            limit=335,
        )
        self.words(
            left,
            215,
            self.t("32 paths through the math", "32 条路线，逐步验算"),
            21,
            True,
            "#E3EDFF",
            limit=350,
        )
        self.para(
            left,
            250,
            self.t(
                "What changes if you turn one knob? Make a prediction, follow the numbers, then check how far the evidence takes you.",
                "只改一个量，结果会变吗？先写下猜想，再一步步验算。读完原表，想想证据能支持多强的结论。",
            ),
            294,
            13,
            False,
            "#D9E7FF",
            1.5,
        )
        # A small, fully specified decoder example. The position of each value
        # matches the first worked calculation in the Transformer chapter.
        p = next(
            p for p in self.data[0]["papers"] if p["id"] == "attention-all-you-need"
        )
        assert p["calculation"][-1][1] == p["calculation"][-1][2] == "3.2449"
        self.words(
            363,
            108,
            self.t("One attention row", "一行注意力权重"),
            10.4,
            True,
            "#D6EBFF",
        )
        self.words(362, 132, "Q", 9, True, "#A3CAFF")
        self.words(437, 132, "K", 9, True, "#A3CAFF")
        self.words(491, 132, "V", 9, True, "#A3CAFF")
        for i, (w, v) in enumerate(
            zip((0.37754, 0.62246, 0, 0), ("2", "4", "−1", "8"))
        ):
            y = 155 + 39 * i
            col = ("#8CB6FE", "#56E0CF", "#7B90B9", "#7B90B9")[i]
            if w:
                self.rule(372, 208, 438, y, col, 2 + 6 * w)
            else:
                self.c.setDash(2, 4)
                self.rule(372, 208, 438, y, col, 1)
                self.c.setDash()
            self.dot(438, y, 4.6, col)
            self.rule(444, y, 489, y, col, 1.15)
            self.block(486, y - 11, 26, 22, "#20385F", 5)
            self.words(499, y + 4, v, 10.2, True, paper, "center")
            self.words(
                551, y + 3.4, (f"{100*w:.2f}%" if w else "0%"), 8.3, True, col, "right"
            )
        self.dot(372, 208, 11, navy)
        self.dot(372, 208, 7, "#EDF4FF")
        self.words(
            363,
            316,
            self.t("Word 2  /  masked", "词 2  /  因果掩码"),
            9.3,
            True,
            "#C0D2FF",
        )
        self.words(right, 317, "3.2449", 15, True, paper, "right")
        self.words(
            363,
            343,
            self.t("See Transformer attention", "打开 Transformer 注意力"),
            9.6,
            True,
            "#7EF4E6",
            limit=181,
        )
        self.jump(352, 88, 205, 270, p["id"])
        self.words(
            left, 436, self.t("Start with a question", "从一个问题出发"), 21, True, navy
        )
        samples = [
            ("training", "Where did the gradient go?", "梯度跑哪儿去了？"),
            (
                "context",
                "What can the next token see?",
                "预测下一个词时，模型能看到什么？",
            ),
            (
                "serving",
                "Why can a smaller draft model be faster?",
                "为什么草稿模型更小，反而能更快？",
            ),
            (
                "agents",
                "Does one passing patch make a good agent?",
                "一次修复通过测试，就能说明智能体可靠吗？",
            ),
        ]
        for i, (k, en, zh) in enumerate(samples):
            j = next(n for n, a in enumerate(self.data) if a["id"] == k)
            y = 463 + i * 52
            self.rule(left, y, right)
            self.words(left, y + 30, number(j + 1), 11, True, swatches[j % 4])
            self.words(left + 37, y + 30, self.t(en, zh), 12, True, ink, limit=330)
            self.words(
                right,
                y + 30,
                self.data[j]["label"],
                10,
                True,
                swatches[j % 4],
                "right",
                126,
            )
            self.jump(left, y, width, 48, k)
        self.rule(left, 671, right)
        self.words(
            left,
            711,
            self.t("Browse all 32 paths", "查看全部 32 条路线"),
            12,
            True,
            blue,
        )
        self.jump(left - 4, 689, 198, 31, "contents")
        self.para(
            left,
            735,
            self.t(
                "Pick a path above. Click a title to read the original study, or use the bookmarks to move between examples and answers. Each paper also has an interactive lesson in the AI Wiki reader.",
                "配合 AI Wiki 互动版使用。每篇都有一个算例和一份证据练习。点蓝色链接或打开 PDF 书签可以跳转。",
            ),
            width,
            10.4,
            False,
            mute,
        )
        self.rule(left, 790, right)
        self.words(left, 809, "AI Wiki   /   2026.12", 9.2, True, mute)
        self.words(right, 809, "CC BY-SA 4.0", 9.2, True, blue, "right")
        self.jump(
            right - 96, 793, 102, 23, "https://creativecommons.org/licenses/by-sa/4.0/"
        )
        self.done()

    def contents(self):
        title = self.t("Reading paths", "串读路线")
        self.start("contents", title)
        self.heading(self.t("INDEX", "目录"), self.t("200 papers", "200 篇论文"))
        self.words(left, 98, title, 26, True, navy)
        self.words(
            right,
            95,
            self.t("Open a path by name", "点路线名开始阅读"),
            10,
            True,
            blue,
            "right",
        )
        self.para(
            left,
            113,
            self.t(
                "Each path starts with a question. Work through the papers in order or go straight to one study. Try the last problem before reading the worked answer.",
                "每条路线从一个问题开始。可以顺着读，也可以直达某篇。到最后一页时，先试答，再看解析。",
            ),
            width,
            11,
            False,
            mute,
            1.48,
        )
        for i, seq in enumerate(self.data):
            x = 44 + 260 * (i // 16)
            y = 162 + 31 * (i % 16)
            dest = self.chapter_page[i]
            c = swatches[i % 4]
            self.rule(x, y, x + 247)
            self.words(x + 1, y + 20, number(i + 1), 9, True, c)
            self.words(
                x + 25,
                y + 20,
                seq["label"],
                10.25 if not self.zh else 11.8,
                True,
                ink,
                limit=180,
            )
            self.words(x + 245, y + 20, labelnum(dest), 9.2, True, blue, "right")
            self.jump(x, y, 247, 30, seq["id"])
        self.block(left, 667, width, 104, cool, 8)
        y = self.para(
            57,
            678,
            self.t("How to read the numbers", "数字怎么看"),
            width - 26,
            11.4,
            True,
            blue,
        )
        y = self.para(
            57,
            y + 5,
            self.t(
                "The two inputs use a small teaching model. Blue and orange mark selected rows in the evidence chart. A reported result comes from the linked source. A teaching comparison follows stated assumptions. Differences use the printed precision. For percentages, subtract in percentage points.",
                "左右两种输入用小模型计算。证据图里蓝色和橙色标出两行。论文报告值取自所引原文，教学对照由假设推得。按图上精度相减，百分数之差用百分点表示。",
            ),
            width - 26,
            9.7,
            False,
            ink,
            1.34,
        )
        y = self.para(
            57,
            y + 6,
            self.t(
                "AI-assisted writing and self-check. Check important claims in the cited edition.",
                "AI 辅助撰写与自查。关键结论请核对所引版本。",
            ),
            width - 26,
            9.1,
            True,
            mute,
        )
        assert y < 769, y
        self.footer(
            self.t("Try the first worked example", "先试第一个算例"),
            self.data[0]["papers"][0]["id"],
        )
        self.done()

    def route(self, seq, index):
        accent = swatches[index % 4]
        self.start(seq["id"], number(index + 1) + "   " + seq["label"])
        assert self.count == self.chapter_page[index]
        self.heading(
            self.t("PATH ", "路线 ") + number(index + 1) + "   /   " + seq["label"],
            self.t("Reading order", "阅读顺序"),
        )
        y = self.big(left, 81, seq["title"], width, 23, navy)
        y = self.para(left, y + 14, seq["mission"], width, 12.8, False, ink, 1.48)
        self.rule(left, y + 17, right, tone=accent, thick=1.8)
        y += 33
        n = len(seq["papers"])
        h = min(103, (752 - y) / n)
        for i, p in enumerate(seq["papers"]):
            mid = y + h / 2
            if i < n - 1:
                self.rule(59, mid, 59, mid + h, tone=faint, thick=1.2)
            self.dot(59, mid, 10.8, accent)
            self.words(59, mid + 3.1, str(i + 1), 9.1, True, paper, "center")
            size = 10.4 if not self.zh else 11
            while len(wrap(p["goal"], 394, size)) > 2:
                size -= 0.2
            length = len(wrap(p["goal"], 394, size))
            top = mid - ((17 + length * size * 1.25) / 2)
            self.words(85, top + 12, p["alias"], 12.1, True, navy, limit=343)
            self.words(right - 40, top + 11, str(p["year"]), 8.7, False, mute, "right")
            self.words(
                right,
                top + 11,
                labelnum(self.order.index(p["id"]) + 1),
                9.4,
                True,
                blue,
                "right",
            )
            self.para(85, top + 17, p["goal"], 394, size, False, mute, 1.25)
            self.jump(left, y, width, h - 2, p["id"])
            if i < n - 1:
                self.rule(85, y + h, right)
            y += h
        if len(seq["papers"]) <= 4 and y < 636:
            self.block(left, y + 11, width, 93, cool, 7)
            y = self.para(
                58,
                y + 22,
                self.t("Try this while you read", "边读边试"),
                460,
                11,
                True,
                blue,
            )
            y = self.para(58, y + 7, seq["papers"][0]["prompt"], 463, 11)
        self.footer(
            self.t("Compare your answer", "核对这条路线的解答"),
            seq["id"] + "-answer",
        )
        self.done()

    def run_label(self, idx):
        # A and B can be experts, events, documents or answer choices.
        # Keep them distinct from the two inputs in the workbook.
        return self.t(("Start", "Then"), ("第一次", "第二次"))[idx]

    def trial_chart(self, p, graph, y, sz, g):
        # A discrete overview shares its scale and two point markers with
        # the notebook. The extra panel magnifies close points independently.
        iw, ih = ImageReader(BytesIO(graph)).getSize()
        assert iw == 1640 and ih in (632, 936)
        size = min(365, 317 + 40 * g)
        side = width - size - 13
        start = y
        self.illustration(graph, right - size, y, size, size * ih / iw)
        caption_size = min(10.2, sz * 0.95)
        for tag, name in (
            ("x", p["input"]),
            (
                "y",
                p["output"]
                + (" (%)" if p["percentages"] and "%" not in p["output"] else ""),
            ),
        ):
            self.words(left, y + caption_size, tag, caption_size, True, blue)
            y = (
                self.para(left + 15, y, name, side - 15, caption_size, True, navy, 1.29)
                + 4 * g
            )
        y += 4
        for i in range(2):
            self.block(left, y, side, 20, cool if not i else cream, 4)
            x = p["settings"][i]
            out = p["calculation"][-1][i + 1]
            shade = blue if not i else copper
            if i:
                self.block(left + 7, y + 6, 8, 8, shade, 1)
            else:
                self.dot(left + 11, y + 10, 4.5, shade)
                self.dot(left + 11, y + 10, 2.2, paper)
            self.words(
                left + 21,
                y + 13.3,
                self.run_label(i) + "   " + x + " → " + out,
                9.7,
                True,
                shade,
                limit=side - 25,
            )
            y += 24
        if ih == 936:
            y = self.para(
                left,
                y + 3,
                self.t(
                    "The lower panel enlarges the two points. Both scales change.",
                    "下图只放大这两个点，横纵轴比例都变了。",
                ),
                side,
                9.1,
                False,
                mute,
                1.33,
            )
        end = max(y, start + size * ih / iw)
        self.jump(left, start, width, end - start, p["id"] + "-steps")
        return end

    def paired_heading(self, p, seq, index, i, name):
        self.heading(number(index + 1) + "    /    " + seq["label"], name)
        self.words(
            left,
            80,
            number(i + 1) + "    " + p["alias"],
            12.1,
            True,
            swatches[index % 4],
            limit=348,
        )
        self.words(
            right,
            80,
            self.t("Return to the model", "回看模型") + "   →",
            9.4,
            True,
            blue,
            "right",
        )
        self.jump(right - 123, 62, 127, 24, p["id"])
        for j, x in enumerate([left, left + 260]):
            self.block(x, 94, 247, 25, cool if not j else cream, 5)
            self.words(
                x + 9,
                110.6,
                self.run_label(j) + "    " + p["input"] + " = " + p["settings"][j],
                10.4,
                True,
                blue if not j else copper,
                limit=229,
            )

    def walked_page(self, p, seq, index, i, sketches):
        k = p["id"]
        separate = len(p["runs"][0]["parts"]) != 3
        self.start(k + "-steps")
        self.paired_heading(
            p, seq, index, i, self.t("02   /   Three steps", "02   /   三步推演")
        )

        def body(sz, g):
            y = 128
            span = min(244, 174 + 65 * g)
            for step, (title, first, second) in enumerate(p["calculation"]):
                if step:
                    self.rule(left, y, right)
                    y += 8 * g
                accent = teal if step == 2 else blue
                self.block(left, y, 19, 17, accent, 4)
                self.words(
                    left + 9.5, y + 12.1, number(step + 1), 8.5, True, paper, "center"
                )
                self.words(left + 26, y + 12.5, title, 10.8, True, navy, limit=254)
                self.words(
                    right - 109, y + 12.5, self.run_label(0) + "    " + first, 10, True, blue, "right", 103
                )
                self.words(
                    right, y + 12.5, self.run_label(1) + "    " + second, 10, True, copper, "right", 104
                )
                y += 20 + 3 * g
                captions = []
                for j, x in enumerate([left, left + 260]):
                    self.illustration(
                        sketches[j][step], x + (247 - span) / 2, y, span, span / 2
                    )
                    captions.append(p["runs"][j]["steps"][step])
                y += span / 2 + 4
                if not separate:
                    equations = [run["parts"][step]["math"][0] for run in p["runs"]]
                    h = max(
                        22,
                        max(
                            self.form["boxes"][ix][3] - self.form["boxes"][ix][1]
                            for ix in equations
                        )
                        * 0.47
                        + 4,
                    )
                    for j, ix in enumerate(equations):
                        self.equation(ix, left + 260 * j + 3, y, 241, h, 11.4)
                    y += h + 3
                font = min(10.8, sz * 0.95)
                if captions[0] == captions[1]:
                    y = self.para(left, y, captions[0], width, font, False, ink, 1.31)
                else:
                    y = max(
                        [
                            self.para(left + j * 260, y, s, 247, font, False, ink, 1.31)
                            for j, s in enumerate(captions)
                        ]
                    )
                y += 9 * g
            return y

        self.flex(body, 775)
        if separate:
            self.footer(self.t("Check the substitutions", "逐项代入公式"), k + "-math")
        else:
            self.footer(self.t("Check the evidence", "核对证据"), k + "-evidence")
        self.done()

    def substitution_page(self, p, seq, index, i):
        # Here the algebra has one or two related groups, independent of
        # the three quantities on the diagram page. Do not force a 1:1 match.
        k = p["id"]
        self.start(k + "-math")
        self.paired_heading(
            p, seq, index, i, self.t("02b   /   Substitution", "02b   /   代入公式")
        )
        y = self.para(left, 135, p["prompt"], width, 11.4, True, navy, 1.33) + 10
        parts = [r["parts"] for r in p["runs"]]
        count = len(parts[0])
        assert count == len(parts[1]) and count in (1, 2)
        bottom = 675
        height = min(312, (bottom - y) / count)
        for j in range(count):
            for col, x in enumerate([left, left + 260]):
                part = parts[col][j]
                self.words(
                    x + 2,
                    y + 13,
                    part["name"],
                    10.4,
                    True,
                    blue if not col else copper,
                    limit=243,
                )
                rule, value = part["math"]
                spans = [
                    self.form["boxes"][z][3] - self.form["boxes"][z][1]
                    for z in [rule, value]
                ]
                available = height - 38
                h1 = available * (spans[0] + 18) / (sum(spans) + 36)
                self.block(x, y + 22, 247, h1, cool if not col else cream, 5)
                self.equation(rule, x + 4, y + 26, 239, h1 - 8, 13.6)
                self.equation(value, x + 4, y + 26 + h1, 239, available - h1, 13.6)
            y += height
            self.rule(left, y - 3, right)
        y = self.section(
            left, y + 14, "=", self.t("Compare the outputs", "对照两次输出"), teal
        )
        end = self.para(left, y, p["why"], width, 10.9, False, ink, 1.36)
        assert end <= 776, ("substitution", p["id"], end)
        self.footer(self.t("Check the evidence", "核对证据"), k + "-evidence")
        self.done()

    def model_page(self, p, seq, index, i):
        ac = swatches[index % 4]
        k = p["id"]
        self.start(k, number(i + 1) + "   " + p["alias"], 1)
        self.heading(
            number(index + 1) + "    /    " + seq["label"],
            self.t("01   /   Model", "01   /   计算"),
        )
        self.words(
            left, 81, f"{number(i+1)}    {p['alias']}", 11.9, True, ac, limit=350
        )
        authors = p["authors"].split("; ")
        credit = (
            authors[0] if len(authors) == 1 else authors[0] + self.t(" et al.", " 等")
        )
        if len(credit) > 31 and ", " in credit and not "; " in p["authors"]:
            credit = credit.split(", ")[0] + self.t(" et al.", " 等")
        self.words(
            right,
            81,
            credit + "   ·   " + str(p["year"]),
            9.4,
            True,
            mute,
            "right",
            min(237, width - 52 - measure(p["alias"], 11.9, True)),
        )
        y = self.big(left, 95, p["question"], width, 21.5, navy, 2)
        byline = y + 6
        y = self.para(left, byline, p["title"] + "  ↗", width, 9.5, True, blue, 1.28)
        self.jump(left, byline - 2, width, y - byline + 5, p["primary"])
        start = y + 14
        overview, figures = self.inputfields(p)

        def body(sz, g):
            y = self.para(left, start, p["baseline"], width, sz, False, ink, 1.36)
            y = self.section(
                left, y + 12 * g, "1", self.t("Follow the rule", "拆开公式"), ac
            )
            y = self.para(left, y, p["mechanism"], width, sz, False, ink, 1.36)
            idx = p["equation"]
            a, b, c, d = self.form["boxes"][idx]
            h = min(128, max(40, (d - b) * 0.58 + 17)) * max(0.85, g)
            y += 6 * g
            self.block(left, y, width, h, cool, 7)
            self.equation(idx, left + 13, y + 6, width - 26, h - 12, 14.3)
            y += h + 6 * g
            for j, s in enumerate(p["notes"]):
                self.dot(left + 4.2, y + sz * 0.69, 2.35, ac)
                y = (
                    self.para(left + 16, y, s, width - 17, sz * 0.95, False, mute, 1.31)
                    + 2 * g
                )
            y = self.section(
                left,
                y + 10 * g,
                "2",
                self.t("Predict the second run", "先猜第二次的结果"),
                teal,
            )
            y = self.para(left, y, p["prompt"], width, sz, True, ink, 1.35)
            y = self.trial_chart(p, overview, y + 8 * g, sz, g)
            return self.para(left, y + 8 * g, p["why"], width, sz, False, ink, 1.35)

        self.flex(body)
        self.words(left + 71, 809, self.t("Evidence", "核对证据"), 9.2, True, blue)
        self.jump(left + 64, 796, 63, 22, k + "-evidence")
        self.footer(
            self.t("Follow the three steps", "逐步对照两次输入"),
            k + "-steps",
        )
        self.done()
        self.walked_page(p, seq, index, i, figures)
        if len(p["runs"][0]["parts"]) != 3:
            self.substitution_page(p, seq, index, i)

    def bars(self, e, y, g):
        isrep = e["reported"]
        x0 = left + 203
        x1 = right - 78
        rows = e["rows"]
        low = min(0, min(x["value"] for x in rows))
        high = max(0, max(x["value"] for x in rows))
        factor = (x1 - x0) / (high - low or 1)
        zero = x0 - low * factor
        rowheight = 16.8 + 4.8 * g
        self.words(left, y + 11, e["metric"], 10.7, True, navy, limit=288)
        self.words(right, y + 11, e["direction"], 9.35, True, mute, "right", 190)
        y += 19
        self.rule(left, y, right)
        a, b = e["pair"]
        for j, r in enumerate(rows):
            fill = blue if j == a else copper if j == b else "#93A6C4"
            baseline = y + rowheight / 2 + 3.38
            self.words(
                left + 2, baseline, str(j + 1), 8.1, True, fill if j in (a, b) else mute
            )
            self.words(
                left + 19, baseline, r["name"], 9.55, j in (a, b), ink, limit=173
            )
            self.block(x0, y + rowheight / 2 - 3.5, x1 - x0, 7, "#EEF2FA", 2)
            xx = zero + factor * r["value"]
            if xx != zero:
                self.block(
                    min(xx, zero), y + rowheight / 2 - 3.5, abs(xx - zero), 7, fill, 1
                )
            self.rule(
                zero,
                y + rowheight / 2 - 5,
                zero,
                y + rowheight / 2 + 5,
                "#7E8DA3",
                0.66,
            )
            self.words(
                right,
                baseline,
                r["printed"].replace("-", "−") + e["unit"],
                9.6,
                True,
                fill if j in (a, b) else navy,
                "right",
                72,
            )
            y += rowheight
        self.rule(left, y, right)
        y += 8 * g
        self.words(
            left, y + 10, e["label"], 9.0, True, teal if isrep else blue, limit=166
        )
        end = right
        for loc in reversed(e["pages"]):
            w = self.words(end, y + 10, loc["label"], 9.2, True, blue, "right")
            self.jump(end - w - 3, y - 3, w + 7, 17, loc["href"])
            end -= w + 14
        return self.para(
            left,
            y + 14,
            e["source"] + (" " + e["note"] if e.get("note") else ""),
            width,
            9.4,
            False,
            mute,
            1.31,
        )

    def evidence_page(self, p, seq, index, i):
        k = p["id"]
        self.start(k + "-evidence")
        self.heading(
            number(index + 1) + "    /    " + seq["label"],
            self.t("03   /   Evidence", "03   /   证据"),
        )
        self.words(
            left,
            81,
            number(i + 1) + "    " + p["alias"],
            11.9,
            True,
            swatches[index % 4],
            limit=327,
        )
        self.words(
            right,
            81,
            self.t("Open paper", "查阅原文") + "   ↗",
            9.5,
            True,
            blue,
            "right",
        )
        self.jump(right - 105, 64, 105, 24, p["primary"])
        e = p["evidence"]
        starter = self.big(left, 94, e["title"], width, 19.5)
        q = p["claim"]

        def body(sz, g):
            y = self.para(
                left, starter + 7, p["experiment"], width, sz, False, ink, 1.34
            )
            y = self.bars(e, y + 12 * g, g)
            y = self.section(
                left,
                y + 12 * g,
                "3",
                self.t("Compare two rows", "选两行，算差值"),
                copper,
            )
            a, b = e["pair"]
            if e.get("ask"):
                y = self.para(left, y, e["ask"], width, sz, True, navy, 1.34)
                y = self.para(
                    left, y + 3 * g, e["find"], width, sz * 0.96, False, mute, 1.34
                )

            def term(v):
                return ("(" + v + ")").replace("-", "−") if v.startswith("-") else v

            diff = (
                term(e["rows"][b]["printed"])
                + " − "
                + term(e["rows"][a]["printed"])
                + " = "
                + e["difference"].replace("-", "−")
                + " "
                + e["gapUnit"]
            )
            y += 5 * g
            self.block(left, y, width, 26, cream, 5)
            tag = self.t(f"Row {b+1} minus row {a+1}", f"第 {b+1} 行减第 {a+1} 行")
            self.words(left + 11, y + 17, tag, 9.4, True, copper)
            self.words(right - 10, y + 17, diff.strip(), 11.4, True, navy, "right", 301)
            y = self.para(left, y + 26 + 5 * g, e["why"], width, sz, False, ink, 1.32)
            y = self.para(
                left, y + 6 * g, p["interpretation"], width, sz, False, ink, 1.34
            )
            self.block(left, y + 11 * g, 3, 11, copper, 1.4)
            self.words(
                left + 11,
                y + 11 * g + 9,
                self.t("Where the comparison stops", "比较的边界"),
                10.4,
                True,
                copper,
            )
            y = self.para(
                left, y + 11 * g + 14, p["caveat"], width, sz * 0.97, False, mute, 1.33
            )
            y = self.section(left, y + 12 * g, "4", q["title"], teal)
            for j, text in enumerate(q["choices"]):
                self.block(left + 1, y + 2, 14, 14, paper, 3, teal)
                self.words(left + 8, y + 12.5, "AB"[j], 8.3, True, teal, "center")
                y += (
                    max(
                        15,
                        self.para(
                            left + 23, y, text, width - 24, sz * 0.98, False, ink, 1.34
                        )
                        - y,
                    )
                    + 3 * g
                )
            y += 6 * g
            self.rule(left, y, right)
            y = self.para(left, y + 7, p["goal"], width, sz, True, navy, 1.35)
            return y

        self.flex(body, 756)
        for start, bound, title, target in [
            (
                left,
                83,
                self.t("Model", "回看模型") + "   →",
                k,
            ),
            (
                left + 91,
                104,
                self.t("Check A or B", "核对 A 或 B") + "   →",
                seq["id"] + "-answer",
            ),
            (
                left + 207,
                132,
                self.t("Worked answer", "查看逐题解答") + "   →",
                k + "-answer",
            ),
        ]:
            self.words(start, 777, title, 9.6, True, blue, limit=bound)
            self.jump(start - 3, 760, bound + 4, 24, target)
        self.words(
            right,
            777,
            self.t("Companion paper", "延伸阅读") + "   ↗",
            9.5,
            True,
            blue,
            "right",
        )
        self.jump(right - 151, 760, 153, 24, p["companion"])
        self.footer(
            self.t("Back to path ", "回到路线 ") + number(index + 1),
            seq["id"],
        )
        self.done()

    def review_page(self, seq, index):
        name = seq["id"] + "-answer"
        self.start(name, self.t("Worked answers", "逐题验算"), 1)
        self.heading(
            number(index + 1) + "    /    " + seq["label"],
            self.t("Worked answers", "逐题验算"),
        )
        accent = swatches[index % 4]
        y = self.big(left, 76, seq["title"], width, 19.5)
        y = self.para(left, y + 9, seq["answer"], width, 11.4, False, ink, 1.4)
        y += 19
        self.rule(left, y, right, tone=accent, thick=1.6)
        y += 12
        self.words(left, y + 8, self.t("PAPER", "论文"), 8.8, True, mute)
        self.words(207, y + 8, self.t("EVIDENCE CHECK", "判断依据"), 8.8, True, mute)
        y += 23
        n = len(seq["papers"])
        h = min(92, (770 - y) / n)
        for i, p in enumerate(seq["papers"]):
            q = p["claim"]
            self.words(left, y + 12, number(i + 1), 9, True, accent)
            end = self.para(left + 21, y, p["alias"], 106, 9.9, True, navy, 1.29)
            assert end <= y + h - 4, (p["id"], end, y, h)
            self.block(178, y, 18, 17, cyan, 4)
            self.words(187, y + 12, "AB"[q["target"]], 9.3, True, teal, "center")
            size = 10.5
            while len(wrap(q["reason"], 344, size)) * 1.32 * size > h - 9:
                size -= 0.2
            self.para(207, y, q["reason"], 344, size, False, ink, 1.32)
            self.jump(left - 2, y - 3, width + 3, h - 3, p["id"] + "-evidence")
            if i + 1 < n:
                self.rule(left, y + h - 7, right)
            y += h
        assert y <= 771
        if len(seq["papers"]) <= 4 and y < 664:
            self.block(left, y + 5, width, 93, cool, 7)
            self.words(
                left + 13,
                y + 24,
                self.t("Test the idea on a new case", "换个例子再试一次"),
                10.9,
                True,
                blue,
            )
            self.para(
                left + 13,
                y + 34,
                seq["papers"][-1]["checks"][1][0],
                462,
                10.75,
                False,
                ink,
            )
            self.words(
                left + 13,
                y + 83,
                self.t("Read the answer", "核对解答") + "   →",
                9.5,
                True,
                blue,
            )
            self.jump(left, y + 5, width, 93, seq["papers"][-1]["id"] + "-answer")
        self.footer(
            self.t("Step-by-step answers", "查看逐题解答"),
            seq["papers"][0]["id"] + "-answer",
        )
        self.done()

    def answer_page(self, p, seq, index, i):
        ac = swatches[index % 4]
        k = p["id"]
        self.start(k + "-answer")
        self.heading(
            number(index + 1) + "    /    " + seq["label"],
            self.t("04   /   Answers", "04   /   解析"),
        )
        self.words(
            left, 81, number(i + 1) + "    " + p["alias"], 11.9, True, ac, limit=340
        )
        self.words(
            right,
            81,
            self.t("Return to the model", "回看模型") + "   →",
            9.4,
            True,
            blue,
            "right",
        )
        self.jump(right - 121, 62, 125, 26, k)
        start = self.big(left, 94, p["goal"], width, 18.9, navy)

        def body(sz, g):
            y = self.para(left, start + 10, p["answer"], width, sz, False, ink, 1.36)
            if p["math"] is not None:
                box = fitz.Rect(self.form["boxes"][p["math"]])
                h = max(38, min(100, box.height * 0.57 + 14)) * max(g, 0.83)
                y += 9 * g
                self.block(left, y, width, h, cyan, 6)
                self.equation(p["math"], left + 10, y + 6, width - 20, h - 12, 14.7)
                y += h
            y = self.section(
                left, y + 15 * g, "1", self.t("Work through a case", "跟着算一遍"), teal
            )
            y = self.para(left, y, p["example"], width, sz, False, ink, 1.37)
            for j, (question, answer) in enumerate(p["checks"]):
                y += 12 * g
                self.block(left, y + 1, 17, 17, cool, 4)
                self.words(left + 8.5, y + 13, str(j + 2), 9.7, True, blue, "center")
                y = self.para(left + 25, y, question, width - 25, sz, True, navy, 1.33)
                y = self.para(
                    left + 25, y + 3 * g, answer, width - 25, sz, False, ink, 1.34
                )
            y += 12 * g
            self.rule(left, y, right, tone=ac, thick=1.2)
            y += 11 * g
            self.words(
                left,
                y + 11,
                self.t("Original study", "原始论文") + "    ↗",
                10.3,
                True,
                blue,
            )
            self.jump(left - 1, y - 5, 136, 23, p["primary"])
            self.words(right, y + 11, p["edition"], 9, True, mute, "right", 357)
            y = self.para(
                left, y + 17, p["locations"], width, sz * 0.91, False, mute, 1.32
            )
            y += 10 * g
            self.words(
                left,
                y + 11,
                self.t("Read alongside", "对照阅读") + "    ↗",
                10.3,
                True,
                blue,
            )
            self.jump(left - 1, y - 4, 136, 22, p["companion"])
            slot = y + 17
            y = self.para(
                left, slot, p["nextTitle"], width, sz * 0.96, True, navy, 1.33
            )
            y = self.para(left, y + 3, p["where"], width, sz * 0.92, False, blue, 1.33)
            self.jump(left, slot + 2, width, y - slot, p["companion"])
            return self.para(
                left, y + 3, p["further"], width, sz * 0.95, False, mute, 1.33
            )

        self.flex(body)
        self.footer(
            self.t("Return to the chart", "回看对照图"),
            k + "-evidence",
        )
        self.done()

    def end(self):
        self.start("colophon", self.t("How the book was made", "版本说明"))
        self.heading(
            self.t("EDITION NOTES", "版本说明"),
            self.t("Sources & rights", "来源与许可"),
        )
        self.big(
            left,
            77,
            self.t("What to verify as you read", "读论文时，怎样核实结论？"),
            width,
            22.9,
        )
        doc = [
            (
                self.t("Try the calculation", "先复算一个例子"),
                self.t(
                    "Each dot on the model page is one tested input. Compare both runs step by step on the next page. Some papers have a separate sheet of substitutions. Use the four Python cells in the notebook to try a third input.",
                    "计算页上的每个点代表一次试算。下一页逐步对照两次试算，有些算例还另附一页公式代入过程。每本笔记都有四个可运行的 Python 单元，试着换成第三种输入。",
                ),
            ),
            (
                self.t("Check the evidence", "回到数据和证据"),
                self.t(
                    "The charts use 519 measurements from 148 papers and 224 rows from 52 illustrative comparisons. The latter follow assumptions in the lesson. The horizontal bars include zero. For a difference, subtract the first selected value from the second. A difference of speedups is distinct from their ratio.",
                    "148 张图合计 519 个论文报告值。另有 52 张教学对照图，224 行均按课内假设推得。条形从零起画。差值用第二个选中值减第一个，两个加速比的差和它们的商含义不同。",
                ),
            ),
            (
                self.t("Identify the edition", "确认版本"),
                self.t(
                    "Select the title or “Open paper” for the primary work. Chart page links use physical PDF pages. The answer page names a companion reading and the relevant passage. An earlier preprint can differ from the published version. External links require an internet connection.",
                    "点题名或“查阅原文”打开论文。图表页码指 PDF 文件中的页序。解析页给出延伸阅读与相关位置。早期预印本和发表版可能不同。打开外部链接需要联网。",
                ),
            ),
            (
                self.t("Scope", "审读范围"),
                self.t(
                    "These are original study notes with selected equations, examples and interpretation. They cover 200 papers in 32 paths. The calculations demonstrate mechanisms under stated conditions. They do not reproduce the original training runs. AI-assisted writing and checks still call for independent review.",
                    "全书按 32 条路线研读 200 篇论文，选取关键公式，配合自写算例与解读。教学计算只展示给定条件下的机制，未复现原论文的训练过程。内容由 AI 辅助编写和自查，尚需独立审阅。",
                ),
            ),
            (
                self.t("Credits", "署名与许可"),
                self.t(
                    "AI Wiki contributors. Study text and original diagrams use CC BY-SA 4.0. Code examples use MIT. Linked papers retain their own rights. The formulas use KaTeX. The text uses Plus Jakarta Sans and STHeiti SC. See the notices with the offline reader.",
                    "AI Wiki 贡献者。学习材料和原创图解按 CC BY-SA 4.0 分享。配套代码使用 MIT 许可。论文著作权归各自权利人所有。公式由 KaTeX 排版，正文使用 Plus Jakarta Sans 和华文黑体。其他声明见离线包。",
                ),
            ),
        ]
        y = 136
        for i, (title, body) in enumerate(doc):
            y = self.section(left, y, str(i + 1), title, swatches[i % 4])
            y = self.para(left, y, body, width, 11.3, False, ink, 1.39) + 21
        assert y < 741, y
        self.words(left, 755, "CC BY-SA 4.0   ↗", 10.4, True, blue)
        self.jump(left, 738, 118, 23, "https://creativecommons.org/licenses/by-sa/4.0/")
        self.words(
            right,
            755,
            self.t("Source project", "项目主页") + "    ↗",
            10.4,
            True,
            blue,
            "right",
        )
        self.jump(
            right - 127, 738, 127, 23, "https://github.com/Horace-Maxwell/AI-Wiki"
        )
        self.footer(
            self.t("Back to the cover", "返回封面"),
            "cover",
        )
        self.done()

    def write(self):
        self.order = ["cover", "contents"]
        self.chapter_page = []
        for seq in self.data:
            self.chapter_page.append(len(self.order) + 1)
            self.order.append(seq["id"])
            for p in seq["papers"]:
                k = p["id"]
                self.order.extend([k, k + "-steps"])
                if len(p["runs"][0]["parts"]) != 3:
                    self.order.append(k + "-math")
                self.order.append(k + "-evidence")
            self.order.append(seq["id"] + "-answer")
            self.order.extend(p["id"] + "-answer" for p in seq["papers"])
        self.order.append("colophon")
        assert len(self.order) == len(set(self.order)) == 888
        self.cover()
        self.contents()
        for index, seq in enumerate(self.data):
            self.route(seq, index)
            for i, p in enumerate(seq["papers"]):
                self.model_page(p, seq, index, i)
                self.evidence_page(p, seq, index, i)
            self.review_page(seq, index)
            for i, p in enumerate(seq["papers"]):
                self.answer_page(p, seq, index, i)
        self.end()
        self.c.save()
        assert self.count == len(self.targets) == 888
        assert self.rendered["equations"] == 1600 and self.rendered["images"] == 1400
        path = self.out / f"AI-Wiki-200-{self.lang}.pdf"
        book = fitz.open(self.sketch)
        assert len(book) == 888
        for n, i, rect in self.to_place:
            clip = fitz.Rect(self.form["boxes"][i])
            book[n].show_pdf_page(
                fitz.Rect(rect), self.eqpdf, i, clip=clip, keep_proportion=True
            )
        book.set_page_labels([{"startpage": 0, "style": "D", "firstpagenum": 1}])
        book.save(path, garbage=4, deflate=True, no_new_id=True)
        book.close()
        m = dict(self.targets)
        report = {
            "targets": m,
            "lines": self.layout,
            "sizes": self.measures,
            "math": self.to_place,
        }
        (self.root / f"measures-{self.lang}.json").write_text(
            json.dumps(report, ensure_ascii=False)
        )
        print(
            path.name,
            "pages",
            self.count,
            "outgoing",
            len(self.urls),
            "local",
            len(self.links),
            "figures",
            self.rendered,
            "body size range",
            min(z[1] for z in self.measures),
            max(z[1] for z in self.measures),
            "smallest formula",
            round(self.minEquation, 1),
        )
        self.inspect(path)
        print("Verified", hashlib.sha256(path.read_bytes()).hexdigest())

    def inspect(self, path):
        book = fitz.open(path)
        assert len(book) == 888
        assert len(book.get_toc()) == 267, len(book.get_toc())
        inner = []
        outer = []
        for page in book:
            assert page.get_text().strip(), page.number
            turns = {}
            for link in page.get_links():
                if link["kind"] == fitz.LINK_URI:
                    outer.append((page.number + 1, link["uri"]))
                elif (
                    link["kind"] == fitz.LINK_NAMED
                    and link.get("view") == "Fit"
                    and str(link.get("page", "")).isdigit()
                ):
                    # PyMuPDF 1.27 exposes one-based named Fit destinations as strings.
                    assert 1 <= int(link["page"]) <= len(book)
                    inner.append((page.number + 1, int(link["page"])))
                elif link["kind"] == fitz.LINK_GOTO:
                    inner.append((page.number + 1, link["page"] + 1))
                else:
                    raise ValueError((page.number, link))
                zone = link["from"]
                if zone.y0 > 790 and zone.x0 > 420 and page.number > 0:
                    assert link["kind"] != fitz.LINK_URI
                    side = "previous" if zone.x0 < 465 else "next"
                    assert side not in turns
                    turns[side] = inner[-1][1]
            if page.number > 0:
                expected = {"previous": page.number}
                if page.number + 1 < len(book):
                    expected["next"] = page.number + 2
                assert turns == expected, (page.number + 1, turns, expected)
        assert sorted(inner) == sorted((num, self.targets[k]) for num, k in self.links)
        assert sorted(outer) == sorted(self.urls)
        assert len(inner) > 1500 and len(outer) >= 1000
        book.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path, help="Folder prepared by paper-print-input.mjs")
    ap.add_argument("--site", default=Path("dist"), type=Path)
    ap.add_argument("--out", default=Path("output/pdf"), type=Path)
    ap.add_argument("--lang", choices=("en", "zh", "both"), default="both")
    args = ap.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    data = json.loads((args.root / "sheets.json").read_bytes())
    fonts(args.root)
    for lang in ("en", "zh") if args.lang == "both" else [args.lang]:
        book = Workbook(args.root, args.out, data[lang], lang, args.site)
        book.write()
        book.eqpdf.close()


if __name__ == "__main__":
    main()
