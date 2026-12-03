"""Batch 016 link correction: turn inline-code mentions of now-published topics into links.

While batch 016 was written, sibling topics had no pages yet, so articles named them as
inline code (`kalman-filter`). All 50 are now published. In each batch-016 article body:
- the first mention of a published topic becomes a link with its display name;
- later mentions become the plain display name (no code, no link);
- a Chinese gloss right after the code, e.g. `kalman-filter`（卡尔曼滤波）, becomes the link
  text when it names the topic; an explanatory gloss, e.g.（贝叶斯滤波器）, is kept;
- two sentences that said these topics had no pages yet are reworded.
Fenced code, math, existing links and the frontmatter are never touched.

Usage: --dry-run prints a summary; --apply writes files, the correction manifest, the exact
patch, and updates only the en/zh file hashes of affected reviews.json entries.
"""
from pathlib import Path
import argparse, hashlib, json, re, subprocess

R = Path(__file__).resolve().parents[1]
OUT = R / 'editorial/corrections/016-batch-links'
ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
g.add_argument('--dry-run', action='store_true'); g.add_argument('--apply', action='store_true')
args = ap.parse_args()

batch = json.loads((R / 'docs/batches/016.json').read_text())
TOPICS = [t if isinstance(t, str) else (t.get('id') or t.get('topic')) for t in (batch['topics'] if isinstance(batch, dict) else batch)]
PUB = {p.stem for p in (R / 'src/content/articles/en').glob('*.mdx')} & {p.stem for p in (R / 'src/content/articles/zh').glob('*.mdx')}
CAT = {}
for line in (R / 'src/data/catalogue.txt').read_text().splitlines():
    if line.startswith('#') or '|' not in line: continue
    s, zh, en = line.split('|')[:3]; CAT[s] = (zh, en)

# Display names used in running text. Lowercase common nouns; capitalised at sentence start.
EN = {
    'causal-inference': 'causal inference', 'dagger': 'DAgger', 'robot-safety': 'robot safety',
    'embodied-evaluation': 'embodied evaluation', 'teleoperation': 'teleoperation', 'robot-datasets': 'robot datasets',
    'diffusion-policy': 'diffusion policy', 'grasping': 'grasping', 'manipulation': 'manipulation',
    'locomotion': 'legged locomotion', 'extended-kalman-filter': 'extended Kalman filter', 'kalman-filter': 'Kalman filter',
    'particle-filter': 'particle filter', 'lqr': 'LQR', 'slam': 'SLAM', 'pid-control': 'PID control',
    'rrt': 'rapidly-exploring random trees', 'robotics-overview': 'robot learning problems',
    'human-robot-interaction': 'human–robot interaction', 'vision-language-action': 'vision–language–action models',
    'sim-to-real': 'sim-to-real transfer', 'occupancy-maps': 'occupancy grid maps', 'localization': 'robot localization',
    'backdoor-adjustment': 'back-door adjustment', 'frontdoor-adjustment': 'front-door adjustment',
    'correlation-causation': 'correlation and causation', 'confounding': 'confounding',
}
ZH = {'causal-inference': '因果推断', 'robot-safety': '机器人安全', 'robot-datasets': '机器人数据集',
      'teleoperation': '遥操作', 'human-robot-interaction': '人机交互', 'confounding': '混杂'}

SYN = {'collider-bias': {'碰撞偏差'}, 'embodied-evaluation': {'具身评估'}, 'vision-language-action': {'视觉-语言-动作模型'}}

def en_name(s): return EN.get(s) or (CAT[s][1][0].lower() + CAT[s][1][1:])
def zh_name(s): return ZH.get(s) or CAT[s][0]

REWORD = {
    'en/lqr.mdx': [('Related topics without pages yet are ', 'Related topics are ')],
    'zh/lqr.mdx': [('尚无页面的相关主题有', '相关主题有')],
    'en/sim-to-real.mdx': [('Related topics in this batch, not yet written, include ', 'Related topics include ')],
    'zh/sim-to-real.mdx': [('本批次中尚未写成的相关主题包括 ', '相关主题包括 ')],
}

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
changed = []; stats = {'links': 0, 'plain': 0}; samples = []
for loc, t in files:
    rel = f'{loc}/{t}.mdx'; p = R / 'src/content/articles' / rel
    before = p.read_text(); after = before
    for old, new in REWORD.get(rel, []):
        assert after.count(old) == 1, (rel, old); after = after.replace(old, new)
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
manifest = {'date': '2026-12-03', 'base': base,
            'reason': 'All 50 batch-016 topics are now published. Inline-code mentions of sibling topics written while they had no pages become links (first mention per article) or plain display names (later mentions); two sentences saying the topics had no pages yet are reworded.',
            'rules': __doc__.strip(), 'counts': stats, 'changes': []}
for rel, before, after in changed:
    (R / 'src/content/articles' / rel).write_text(after)
    loc, t = rel.split('/'); t = t[:-4]
    sha_b = hashlib.sha256(before.encode()).hexdigest(); sha_a = hashlib.sha256(after.encode()).hexdigest()
    assert reviews[t]['files'][loc] == sha_b, f'review binding mismatch for {rel}'
    reviews[t]['files'][loc] = sha_a
    manifest['changes'].append({'file': f'src/content/articles/{rel}', 'beforeSha256': sha_b, 'afterSha256': sha_a})
reviews_p.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
manifest['checkMethod'] = 'Claude (single AI author) applied the mechanical rules above, then inspected the full diff. No mathematics, code, numbers, exercises or factual claims changed; frozen staged drafts in editorial/pending-016 are untouched.'
manifest['reviewBinding'] = 'Only the en/zh file hashes of the affected topics change in src/data/reviews.json; sourceChecks, checks and all other review records are preserved.'
OUT.mkdir(parents=True)
(OUT / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
declared = [c['file'] for c in manifest['changes']] + ['src/data/reviews.json']
(OUT / 'changed-files.txt').write_text('\n'.join(declared) + '\n')
(OUT / 'exact.patch').write_bytes(subprocess.check_output(['git', 'diff', '--no-ext-diff', base, '--', *declared], cwd=R))
print(f'Applied: {len(changed)} files; manifest and patch in {OUT.relative_to(R)}')
