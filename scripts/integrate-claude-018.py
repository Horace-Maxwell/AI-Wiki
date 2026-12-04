"""Integrate staged batch-018 topics written by Claude subagents (see editorial/pending-018/claude-018/BRIEF.md).

  python3 scripts/integrate-claude-018.py stage TOPIC...   # copy articles + register metadata (review stays "written")
  python3 scripts/integrate-claude-018.py record TOPIC...  # after an independent AI check: mark checked, bind SHA-256

`record` reads editorial/pending-018/claude-018/<topic>/review.json written by the checking subagent:
  {"verdict": "pass", "reviewedAt": "YYYY-MM-DD", "reviewMethod": "...", "checks": [{"zh": "...", "en": "..."}]}
Existing entries are never overwritten; a second run on the same topic refuses instead of refreshing hashes.
"""
from hashlib import sha256
from pathlib import Path
import json
import re
import sys

root = Path(__file__).resolve().parents[1]
stage_root = root / 'editorial/pending-018/claude-018'
articles = root / 'src/content/articles'
data_dir = root / 'src/data'


def load(topic):
    folder = stage_root / topic
    return folder, json.loads((folder / 'data.json').read_text())


def insert_after(text, marker, block):
    index = text.index(marker) + len(marker)
    return text[:index] + block + text[index:]


def stage(topic):
    folder, data = load(topic)
    for locale in ('en', 'zh'):
        target = articles / locale / f'{topic}.mdx'
        if target.exists():
            raise SystemExit(f'{target} already exists; refusing to overwrite')
        target.write_text((folder / f'{locale}.mdx').read_text())

    sources_path = data_dir / 'sources.ts'
    sources = sources_path.read_text()
    rows = ''.join(
        '\n  ' + ', '.join('undefined' if v is None else json.dumps(v, ensure_ascii=False) for v in row).join('[]') + ','
        for row in data['sources']
        if not re.search(r'\[\s*["\']' + re.escape(row[0]) + r'["\'],', sources)
    )
    if rows:
        sources_path.write_text(insert_after(sources, 'const rows: Row[] = [', rows + '\n'))

    guides_path = data_dir / 'topic-guides.json'
    guides = json.loads(guides_path.read_text())
    assert topic not in guides, topic
    guides[topic] = data['guide']
    guides_path.write_text(json.dumps(guides, ensure_ascii=False, indent=2) + '\n')

    aliases_path = data_dir / 'aliases.json'
    aliases = json.loads(aliases_path.read_text())
    if data.get('aliases'):
        assert topic not in aliases, topic
        aliases[topic] = data['aliases']
        aliases_path.write_text(json.dumps(aliases, ensure_ascii=False, indent=2) + '\n')

    checks_path = data_dir / 'checks.ts'
    checks = checks_path.read_text()
    assert f'\n  "{topic}": ' not in checks, topic
    entry = f'\n  {json.dumps(topic)}: {json.dumps(data["check"], ensure_ascii=False)},'
    checks_path.write_text(insert_after(checks, 'export const checks: Record<string, KnowledgeCheck> = {', entry))

    rel_path = data_dir / 'relationships.ts'
    rel = rel_path.read_text()
    if data.get('prerequisites'):
        assert f'\n  "{topic}": [' not in rel, topic
        rel = insert_after(rel, 'export const prerequisites: Record<string, string[]> = {',
                           f'\n  {json.dumps(topic)}: {json.dumps(data["prerequisites"])},')
    pairs = ''.join(f'\n  {json.dumps(pair)},' for pair in data.get('related', [])
                    if json.dumps(pair) not in rel and json.dumps(pair[::-1]) not in rel)
    if pairs:
        rel = insert_after(rel, 'export const relatedPairs: [string, string][] = [', pairs)
    rel_path.write_text(rel)
    print(f'staged {topic}')


def record(topic):
    folder, data = load(topic)
    review = json.loads((folder / 'review.json').read_text())
    if review.get('verdict') != 'pass':
        raise SystemExit(f'{topic}: checker verdict is {review.get("verdict")!r}, not recording')
    reviews_path = data_dir / 'reviews.json'
    reviews = json.loads(reviews_path.read_text())
    if topic in reviews:
        raise SystemExit(f'{topic} already has a review record; refusing to refresh hashes')
    hashes = {}
    for locale in ('en', 'zh'):
        path = articles / locale / f'{topic}.mdx'
        text = path.read_text()
        match = re.match(r'^---\s*\n([\s\S]*?)\n---\s*\n', text)
        front = json.loads(match.group(1))
        assert front['review'] == 'written', (topic, locale)
        front.update(review='checked', reviewedAt=review['reviewedAt'],
                     reviewMethod=review['reviewMethod'], reviewRecord=topic)
        text = '---\n' + json.dumps(front, ensure_ascii=False) + '\n---\n' + text[match.end():]
        path.write_text(text)
        hashes[locale] = sha256(text.encode()).hexdigest()
    reviews[topic] = {
        'topic': topic,
        'reviewedAt': review['reviewedAt'],
        'reviewer': 'Claude',
        'kind': 'ai-technical-check',
        'sourceChecks': data['sourceChecks'],
        'checks': review['checks'],
        'files': hashes,
    }
    reviews_path.write_text(json.dumps(reviews, ensure_ascii=False, indent=2) + '\n')
    print(f'recorded {topic}')


if __name__ == '__main__':
    command, *topics = sys.argv[1:]
    for topic in topics:
        {'stage': stage, 'record': record}[command](topic)
