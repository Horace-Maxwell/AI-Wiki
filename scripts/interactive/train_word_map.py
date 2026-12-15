"""Train the small word vectors used by the retrieval explainer, from this site's own articles.

Counts which words appear near each other, turns the counts into PPMI scores, and keeps the
strongest directions (SVD). Vectors are stored as one signed byte per number.
Run: python3 scripts/interactive/train_word_map.py   (needs numpy, scipy and node)
Writes src/data/word-map-en.json and src/data/word-map-zh.json.
"""

import base64
import collections
import json
import re
import subprocess
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.linalg import svds

ROOT = Path(__file__).resolve().parents[2]
WORDS, SIZE, WINDOW = 3200, 32, 6


def prose(path):
    text = path.read_text()
    text = re.sub(r"\A---.*?\n---\n", " ", text, flags=re.S)
    text = re.sub(r"```.*?```|\$\$.*?\$\$", "\n", text, flags=re.S)
    text = re.sub(r"^(import|export) .*$", " ", text, flags=re.M)
    text = re.sub(r"\$[^$\n]*\$|`[^`\n]*`", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]*>|\{[^}]*\}", " ", text)
    return text.lower()


def split_chinese(runs):
    """Splits Chinese text into words with the splitter built into node."""
    code = """const s = new Intl.Segmenter('zh', { granularity: 'word' });
const text = require('fs').readFileSync(0, 'utf8').split('\\n');
console.log(JSON.stringify(text.map((t) => [...s.segment(t)].map((x) => x.segment))));"""
    done = subprocess.run(["node", "-e", code], input="\n".join(runs), capture_output=True, text=True, check=True)
    return dict(zip(runs, json.loads(done.stdout)))


def cutter(words):
    """Longest match first, the same rule as src/lib/retrieve-lab.ts."""
    longest = max(map(len, words))

    def cut(run):
        out, i = [], 0
        while i < len(run):
            for n in range(min(longest, len(run) - i), 0, -1):
                if n == 1 or run[i : i + n] in words:
                    out.append(run[i : i + n])
                    i += n
                    break
        return out

    return cut


def pieces(text, cut):
    """Lists of words, broken at the end of every sentence."""
    for part in re.split(r"[.!?;:\n。！？；：]", text):
        out = []
        for run in re.findall(r"[a-z]+(?:'[a-z]+)?|[一-鿿]+", part):
            if run[0] < "一":
                out.append(run)
            else:
                out += cut(run)
        if out:
            yield out


def train(locale):
    zh = locale == "zh"
    texts = [prose(p) for p in sorted((ROOT / "src/content/articles" / locale).glob("*.mdx"))]
    runs = sorted({r for t in texts for r in re.findall(r"[\u4e00-\u9fff]+", t)}) if zh else []
    known = split_chinese(runs) if zh else {}
    count = collections.Counter(w for t in texts for s in pieces(t, lambda r: known.get(r, [])) for w in s)
    if zh:
        # Article titles count as whole words, so that 过拟合 is not cut into 过 and 拟合.
        files = sorted((ROOT / "src/content/articles/zh").glob("*.mdx"))
        titles = {t for f in files for t in re.findall(r'"title":"(.*?)"', f.read_text())}
        whole = "\n".join(texts)
        for t in {p for t in titles for p in re.split(r"[^\u4e00-\u9fff]+|[与和的]", t)}:
            if 2 <= len(t) <= 6:
                count[t] = max(count[t], whole.count(t))
    words = [w for w, n in count.most_common(WORDS) if n >= 5 and (zh or len(w) > 1 or w == "a")]
    cut = cutter(set(words)) if zh else list
    lines = [s for t in texts for s in pieces(t, cut)]
    count = collections.Counter(w for s in lines for w in s)
    total = sum(count.values())
    at = {w: i for i, w in enumerate(words)}
    near = collections.Counter()
    for s in lines:
        ids = [at.get(w, -1) for w in s]
        for i, a in enumerate(ids):
            if a < 0:
                continue
            for d in range(1, WINDOW + 1):
                if i + d < len(ids) and ids[i + d] >= 0:
                    near[a, ids[i + d]] += 1 / d
                    near[ids[i + d], a] += 1 / d
    r, c = zip(*near)
    m = coo_matrix((list(near.values()), (r, c)), shape=(len(words),) * 2).tocsr()
    side = np.asarray(m.sum(1)).ravel()
    smooth = side**0.75 / (side**0.75).sum()
    k = m.tocoo()
    score = np.log(k.data / (side[k.row] * smooth[k.col]))
    u, s, _ = svds(csr_matrix((np.maximum(score, 0), (k.row, k.col)), shape=m.shape), SIZE, random_state=0)
    v = u * np.sqrt(s)
    v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    # Remove the one direction that all sentences share, then set every vector to length 1 again.
    share = np.array([count[w] / total for w in words])
    weight = 1e-3 / (1e-3 + share)
    means = np.array([np.mean([weight[at[w]] * v[at[w]] for w in s if w in at] or [np.zeros(SIZE)], 0) for s in lines[::3]])
    common = np.linalg.svd(means, full_matrices=False)[2][0]
    v -= np.outer(v @ common, common)
    top = np.abs(v).max()
    small = np.clip(np.round(v / top * 127), -127, 127).astype(np.int8)
    (ROOT / f"src/data/word-map-{locale}.json").write_text(json.dumps({
        "size": SIZE, "articles": len(texts), "read": total, "scale": round(float(top) / 127, 8),
        "words": words, "weight": [round(float(x), 3) for x in weight],
        "vectors": base64.b64encode(small.tobytes()).decode(),
    }, ensure_ascii=False) + "\n")
    print(locale, len(words), "words from", total)
    unit = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    for w in (["过拟合", "梯度", "图片", "搜索", "记住", "奖励"] if zh else ["overfitting", "gradient", "image", "search", "memorizes", "reward"]):
        if w in at:
            print(w, [words[i] for i in np.argsort(-(unit @ unit[at[w]]))[1:8]])


if __name__ == "__main__":
    for locale in ["en", "zh"]:
        train(locale)
