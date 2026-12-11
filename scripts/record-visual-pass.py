#!/usr/bin/env python3
"""Record a checked visual-and-readability pass in src/data/reviews.json.

Usage: python3 scripts/record-visual-pass.py <record-dir-name> <date> <topic> [<topic> ...]

For each topic: appends one dated check (en/zh) saying what the pass changed and how it
was checked, and rebinds the en/zh file hashes. Older checks are kept unchanged as the
audit record. Run only after the separate Claude check of that topic has passed.
"""
import hashlib, json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
record, date, topics = sys.argv[1], sys.argv[2], sys.argv[3:]
path = R / 'src' / 'data' / 'reviews.json'
reviews = json.loads(path.read_text())


def sha(lang, topic):
    return hashlib.sha256((R / 'src' / 'content' / 'articles' / lang / f'{topic}.mdx').read_bytes()).hexdigest()


for topic in topics:
    entry = reviews[topic]
    figs = sorted({p['name'] for p in json.loads((R / 'editorial' / 'visual-pass' / topic / 'placement.json').read_text())})
    entry['checks'].append({
        'zh': (f'可读性与图示修订（{date}）：开篇“直觉”一节由 Gemini 应用（Neon 模型）改写得更浅显，事实、数字、限定语、引用与链接保持不变；'
               f'新增 {len(figs)} 张静态示意图（{"、".join(figs)}），图中数字由文章自带代码或文中给出的算术生成（editorial/visual-pass/{topic}/figures.py）。'
               f'改动由另一个 Claude 子代理独立核查（AI 核查，非人工审稿）。记录见 editorial/corrections/{record}。'),
        'en': (f'Readability and figure revision ({date}): the opening intuition section was rewritten in plainer words by the Gemini app (Neon model), '
               f'keeping every fact, number, hedge, citation and link; {len(figs)} static figures were added ({", ".join(figs)}), with every plotted number '
               f'produced by the article\'s own code or arithmetic the article states (editorial/visual-pass/{topic}/figures.py). '
               f'A separate Claude subagent checked the change independently (an AI check, not human review). Record: editorial/corrections/{record}.'),
    })
    entry['files'] = {'en': sha('en', topic), 'zh': sha('zh', topic)}
    print(topic, entry['files'])

path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
