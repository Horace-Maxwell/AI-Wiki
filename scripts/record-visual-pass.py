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
    pkg = R / 'editorial' / 'visual-pass' / topic
    figs = sorted({p['name'] for p in json.loads((pkg / 'placement.json').read_text())})
    anim = (pkg / 'scenes.py').exists()
    kind_zh = '分步动画' if anim else '静态示意图'
    kind_en = 'stepped animations' if anim else 'static figures'
    src = 'scenes.py' if anim else 'figures.py'
    if not (pkg / 'intuition-en.md').exists():   # picture-only package
        n = len(figs)
        entry['checks'].append({
            'zh': (f'图示补充（{date}）：新增 {n} 个分步动画（{"、".join(figs)}），正文、公式、代码与练习未改动。'
                   f'动画由 Gemini（经 Antigravity 应用）编写，其中的数字与说法取自文章正文或文章代码（editorial/visual-pass/{topic}/scenes.py），'
                   f'并由另一个 Claude 子代理独立核查（AI 核查，非人工审稿）。记录见 editorial/corrections/{record}。'),
            'en': (f'Picture added ({date}): {n} stepped animation{"s" if n > 1 else ""} ({", ".join(figs)}); text, formulas, code and exercises are unchanged. '
                   f'Gemini (through the Antigravity app) wrote the animation, taking its numbers and statements from the article text or the article\'s code '
                   f'(editorial/visual-pass/{topic}/scenes.py). A separate Claude subagent checked it independently (an AI check, not human review). '
                   f'Record: editorial/corrections/{record}.'),
        })
        entry['files'] = {'en': sha('en', topic), 'zh': sha('zh', topic)}
        print(topic, 'picture only')
        continue
    entry['checks'].append({
        'zh': (f'可读性与图示修订（{date}）：开篇“直觉”一节由 Gemini 应用（Neon 模型）改写得更浅显，事实、数字、限定语、引用与链接保持不变；'
               f'新增 {len(figs)} 个{kind_zh}（{"、".join(figs)}），其中数字由文章自带代码或文中给出的数据生成（editorial/visual-pass/{topic}/{src}）。'
               f'改动由另一个 Claude 子代理独立核查（AI 核查，非人工审稿）。记录见 editorial/corrections/{record}。'),
        'en': (f'Readability and figure revision ({date}): the opening intuition section was rewritten in plainer words by the Gemini app (Neon model), '
               f'keeping every fact, number, hedge, citation and link; {len(figs)} {kind_en} were added ({", ".join(figs)}), with every number shown '
               f'produced by the article\'s own code or stated in the article (editorial/visual-pass/{topic}/{src}). '
               f'A separate Claude subagent checked the change independently (an AI check, not human review). Record: editorial/corrections/{record}.'),
    })
    entry['files'] = {'en': sha('en', topic), 'zh': sha('zh', topic)}
    print(topic, entry['files'])

path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
