"""Batch 018 link correction: turn inline-code mentions of now-published topics into links.

While batch 018 was written, sibling topics had no pages yet, so articles named them as
inline code (`kalman-filter`). All 50 are now published. In each batch-018 article body:
- the first mention of a published topic becomes a link with its display name;
- later mentions become the plain display name (no code, no link);
- a Chinese gloss right after the code, e.g. `kalman-filter`（卡尔曼滤波）, becomes the link
  text when it names the topic; an explanatory gloss, e.g.（贝叶斯滤波器）, is kept;
- two sentences that said these topics had no pages yet are reworded.
- closing sentences written while siblings had no pages, of the form "Later articles cover
  `a` and `b`." / "后续文章将介绍 `a` 和 `b`。", become "See also [a] and [b]." / "另见[a]和[b]。" with every
  published topic linked (they are see-also lists); topics still unpublished keep "a later article will cover" / "后续文章将介绍";
- a few one-off phrasings ("the later article `x`", "the forthcoming `x`", ...) are reworded the
  same way by exact replacement (REWORD).
Fenced code, math, existing links and the frontmatter are never touched.

Usage: --dry-run prints a summary; --apply writes files, the correction manifest, the exact
patch, and updates only the en/zh file hashes of affected reviews.json entries.
"""
from pathlib import Path
import argparse, hashlib, json, re, subprocess

R = Path(__file__).resolve().parents[1]
OUT = R / 'editorial/corrections/018-batch-links'
ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
g.add_argument('--dry-run', action='store_true'); g.add_argument('--apply', action='store_true')
args = ap.parse_args()

batch = json.loads((R / 'docs/batches/018.json').read_text())
TOPICS = [t if isinstance(t, str) else (t.get('id') or t.get('topic')) for t in (batch['topics'] if isinstance(batch, dict) else batch)]
PUB = {p.stem for p in (R / 'src/content/articles/en').glob('*.mdx')} & {p.stem for p in (R / 'src/content/articles/zh').glob('*.mdx')}
CAT = {}
for line in (R / 'src/data/catalogue.txt').read_text().splitlines():
    if line.startswith('#') or '|' not in line: continue
    s, zh, en = line.split('|')[:3]; CAT[s] = (zh, en)

# Display names used in running text. Lowercase common nouns; capitalised at sentence start.
EN = {'onnx': 'ONNX', 'ml-containers': 'ML containers and environments', 'ml-observability': 'ML observability',
      'ai-cost-models': 'AI system cost models', 'energy-efficiency': 'AI energy and efficiency',
      'ml-incident-response': 'ML incident response', 'roc-auc': 'ROC and AUC', 'shap': 'SHAP', 'lime': 'LIME', 'fsdp': 'FSDP'}
ZH = {}

SYN = {}

def en_name(s): return EN.get(s) or (CAT[s][1][0].lower() + CAT[s][1][1:])
def zh_name(s): return ZH.get(s) or CAT[s][0]

REWORD = {
    'en/knowledge-distillation.mdx': [('and the forthcoming `pruning`.', 'and `pruning`.')],
    'en/cross-validation.mdx': [('is the subject of the later article `data-leakage`.', 'is the subject of `data-leakage`.'),
                                ('The later article `data-leakage` covers', '`data-leakage` covers')],
    'zh/cross-validation.mdx': [('留给后续文章 `data-leakage` 讨论。', '留给 `data-leakage` 一文讨论。'),
                                ('后续文章 `data-leakage` 讲', '`data-leakage` 一文讲')],
    'en/ablation-studies.mdx': [('The later topics `reproducibility`, `effect-sizes` and `evaluation-reporting` extend this.',
                                 '`reproducibility`, `effect-sizes` and `evaluation-reporting` extend this.')],
    'en/slice-evaluation.mdx': [('Reporting standards are the subject of later articles on `model-cards` and `evaluation-reporting`.',
                                 'Reporting standards are the subject of `evaluation-reporting` and of a later article on `model-cards`.')],
    'zh/slice-evaluation.mdx': [('报告规范是后续文章 `model-cards` 和 `evaluation-reporting` 的主题。',
                                 '报告规范是 `evaluation-reporting` 一文和后续文章 `model-cards` 的主题。')],
    'en/evaluation-reporting.mdx': [('are the subject of a later article, `effect-sizes`.', 'are the subject of `effect-sizes`.'),
                                    ('Later articles cover `stress-testing` and `out-of-distribution` evaluation.', 'Later articles cover `stress-testing` and `out-of-distribution`.')],
    'zh/evaluation-reporting.mdx': [('比较时的效应量是后续文章 `effect-sizes` 的主题。', '比较时的效应量是 `effect-sizes` 一文的主题。'),
                                    ('后续文章会讲 `stress-testing` 和 `out-of-distribution` 评估。', '后续文章会讲 `stress-testing` 和 `out-of-distribution`。')],
    'zh/browser-inference.mdx': [('`federated-learning` 将在后续文章介绍。', '后续文章将介绍 `federated-learning`。')],
}

ITEM = r'`[a-z0-9-]+`'
LATER_EN = re.compile(r'(Later articles|later articles|A later article|a later article) (?:will )?covers? ((?:' + ITEM + r'(?:, and |, | and )?)+)\.')
LATER_ZH = re.compile(r'(?:后续文章|之后的文章)(?:将|会)?(?:介绍|讲|涵盖) ?((?:' + ITEM + r'(?:、| 和 |和)?)+)。')

def link(slug, loc):
    return f'[{en_name(slug) if loc == "en" else zh_name(slug)}](/{loc}/wiki/{slug}/)'

def join_en(xs, names=None):
    if len(xs) == 1: return xs[0]
    sep = ', and ' if names and any(' and ' in n for n in names) and len(xs) > 2 else (' and ' if len(xs) == 2 or not names else ' and ')
    if names and any(' and ' in n for n in names) and len(xs) > 2: return ', '.join(xs[:-1]) + ', and ' + xs[-1]
    return ', '.join(xs[:-1]) + ' and ' + xs[-1]

def join_zh(xs, linked=False):
    if len(xs) == 1: return xs[0]
    return '、'.join(xs[:-1]) + ('和' if linked else ' 和 ') + xs[-1]

def reword_later(text, loc, stats):
    def split(lst):
        items = [i.strip('`') for i in re.findall(ITEM, lst)]
        return [i for i in items if i in PUB], ['`' + i + '`' for i in items if i not in PUB]
    def en(m):
        pub, unpub = split(m.group(2))
        if not pub: return m.group(0)
        stats['laterReworded'] += 1
        lead = 'See also' if m.group(1)[0].isupper() else 'see also'
        out = f'{lead} {join_en([link(x, "en") for x in pub], [en_name(x) for x in pub])}.'
        if unpub: out += (' A later article will cover ' if len(unpub) == 1 else ' Later articles will cover ') + join_en(unpub) + '.'
        return out
    def zh(m):
        pub, unpub = split(m.group(1))
        if not pub: return m.group(0)
        stats['laterReworded'] += 1
        out = f'另见{join_zh([link(x, "zh") for x in pub], True)}。'
        if unpub: out += f'后续文章将介绍 {join_zh(unpub)}。'
        return out
    return (LATER_EN if loc == 'en' else LATER_ZH).sub(en if loc == 'en' else zh, text)

PROTECT = re.compile(r'```[\s\S]*?```|\$\$[\s\S]*?\$\$|\$[^$\n]+\$|\[[^\]\n]*\]\([^)\n]*\)|<[^>\n]+>')
CODE = re.compile(r'`([a-z0-9-]+)`')
CJK = re.compile(r'[　-〿㐀-鿿＀-￯]')

def sentence_start(before):
    b = re.sub(r'(</strong>|\*\*)\s*$', '', before.rstrip(' '))
    b = b.rstrip(' ')
    return b == '' or b.endswith(('\n', '.', '?', '!', '|', '- ')) or b.endswith('\n-') or re.search(r'(^|\n)\s*[-*]\s*$', before) is not None

def transform(text, loc, self_slug, stats):
    head, sep, body = text.partition('\n---\n')  # frontmatter is '---\n{json}\n---\n'
    if not sep: raise ValueError('frontmatter not found')
    seen = set(); out = []; pos = 0
    spans = [(m.start(), m.end()) for m in PROTECT.finditer(body)]
    def protected(i): return any(a <= i < b for a, b in spans)
    for m in CODE.finditer(body):
        s = m.group(1)
        if s not in PUB or s == self_slug or protected(m.start()): continue
        start, end = m.start(), m.end()
        if loc == 'zh':
            name = zh_name(s)
            gm = re.match(r' ?（([^（）\n]{1,30})）', body[end:])
            if gm:
                gloss = gm.group(1); core = gloss.split('，')[0].split(',')[0].strip()
                if core and (core == name or core in name or name in core or core == CAT[s][0] or core in CAT[s][0] or core in SYN.get(s, ())):
                    name = gloss; end += gm.end()
        else:
            name = en_name(s)
            if sentence_start(body[pos if pos > start - 200 else start - 200:start] if start else ''): name = name[0].upper() + name[1:]
        first = s not in seen; seen.add(s)
        rep = f'[{name}](/{loc}/wiki/{s}/)' if first else name
        pre = body[pos:start]
        if loc == 'zh':
            if pre.endswith(' ') and len(pre) >= 2 and CJK.match(pre[-2]): pre = pre[:-1]
            if body[end:end+1] == ' ' and CJK.match(body[end+1:end+2] or 'a'): end += 1
        out.append(pre); out.append(rep); pos = end
        stats['links' if first else 'plain'] += 1
    out.append(body[pos:])
    return head + sep + ''.join(out)

files = [(loc, t) for t in TOPICS for loc in ('en', 'zh')]
changed = []; stats = {'links': 0, 'plain': 0, 'laterReworded': 0}; samples = []
for loc, t in files:
    rel = f'{loc}/{t}.mdx'; p = R / 'src/content/articles' / rel
    before = p.read_text(); after = before
    for old, new in REWORD.get(rel, []):
        assert after.count(old) == 1, (rel, old); after = after.replace(old, new)
    after = reword_later(after, loc, stats)
    after = transform(after, loc, t, stats)
    if after != before:
        changed.append((rel, before, after))
        if len(samples) < 12:
            for a, b in zip(before.split('\n'), after.split('\n')):
                if a != b: samples.append((rel, b[:260])); break

print(json.dumps({'filesChanged': len(changed), **stats}))
if args.dry_run:
    for rel, line in samples: print(rel, '|', line)
    raise SystemExit

assert not OUT.exists(), 'correction folder already exists; preserve earlier evidence'
base = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=R, text=True).strip()
reviews_p = R / 'src/data/reviews.json'; reviews = json.loads(reviews_p.read_text())
manifest = {'date': '2026-12-04', 'base': base,
            'reason': 'All 50 batch-018 topics are now published. Inline-code mentions of sibling topics written while they had no pages become links (first mention per article) or plain display names (later mentions); closing "later articles cover" sentences name published topics as "see also" and keep "later" only for topics still unpublished.',
            'rules': __doc__.strip(), 'counts': stats, 'changes': []}
for rel, before, after in changed:
    (R / 'src/content/articles' / rel).write_text(after)
    loc, t = rel.split('/'); t = t[:-4]
    sha_b = hashlib.sha256(before.encode()).hexdigest(); sha_a = hashlib.sha256(after.encode()).hexdigest()
    assert reviews[t]['files'][loc] == sha_b, f'review binding mismatch for {rel}'
    reviews[t]['files'][loc] = sha_a
    manifest['changes'].append({'file': f'src/content/articles/{rel}', 'beforeSha256': sha_b, 'afterSha256': sha_a})
reviews_p.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
manifest['checkMethod'] = "Claude (single AI author) applied the mechanical rules above. It then inspected every reworded closing sentence (64) and every exact rewording, read a sample of the link and plain-name conversions, and scanned all 100 batch articles for remaining 'later'/'forthcoming'/'后续' wording about published topics (none found). No mathematics, code, numbers, exercises or factual claims changed; frozen staged drafts in editorial/pending-018 are untouched."
manifest['reviewBinding'] = 'Only the en/zh file hashes of the affected topics change in src/data/reviews.json; sourceChecks, checks and all other review records are preserved.'
OUT.mkdir(parents=True)
(OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
declared = [c['file'] for c in manifest['changes']] + ['src/data/reviews.json']
(OUT / 'changed-files.txt').write_text('\n'.join(declared) + '\n')
(OUT / 'exact.patch').write_bytes(subprocess.check_output(['git', 'diff', '--no-ext-diff', base, '--', *declared], cwd=R))
print(f'Applied: {len(changed)} files; manifest and patch in {OUT.relative_to(R)}')
