"""Audit every built guide and its hidden targets. Does not fetch external material.

The static link check cannot see the data used to construct the on-demand
dialog. Decode those records and verify the real local targets in this build.
"""
from collections import Counter
from html import unescape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit, unquote

EXPECTED = dict(article=1000, lesson=45, paper=200, lab=24, study=12,
                explainer=14, project=12, route=16)
ROUTES = dict(wiki="article", study="study", learn="lesson", papers="paper",
              labs="lab", projects="project", explainers="explainer")
FIELD = re.compile(r'\bdata-reading-guide="([^"]+)"')
IDS = re.compile(r'(?:^|[\s])id="([^"]+)"')
FRAME = re.compile(r'<figure\b[^>]*\bdata-anim="([^"]+)"')
ORIGIN = 'https://local.invalid'
MANDATORY = ('idea', 'context', 'example', 'title')


# Controls should never silently accept an input that the first React
# render will discard. These four islands already have their own startup
# logic or an initially closed dialog. Check the rendered markup rather
# than relying on a filename list of activities or a fixed page count.
ISLAND = re.compile(
    r'<astro-island\b[^>]*\bcomponent-url="[^"]*/([^/".]+)\.[^"]+"[^>]*>'
    r'(.*?)</astro-island>', re.S)
GUARD = re.compile(r'^\s*<fieldset\b(?=[^>]*class="activity-controls")(?=[^>]*\bdisabled\b)[^>]*>')
INDIVIDUAL = {'ArticleActions', 'KnowledgeCheck', 'ProjectCompletion', 'SearchDialog'}


def check_controls(raw, file):
    counts = Counter()
    islands = ISLAND.findall(raw)
    assert len(islands) == raw.count('<astro-island '), (file, 'unrecognized island')
    for component, markup in islands:
        if component not in INDIVIDUAL:
            assert GUARD.search(markup), (file, component, 'unguarded activity')
            counts[component] += 1
        elif component == 'SearchDialog':
            assert re.match(r'<dialog\b(?![^>]*\bopen\b)', markup), (file, component)
            assert re.search(r'<button\b(?=[^>]*data-open-search)(?=[^>]*\bdisabled\b)', raw), file
        elif component == 'KnowledgeCheck':
            assert re.search(r'<fieldset\b[^>]*\bdisabled\b', markup), file
            assert re.search(r'<button\b[^>]*\bdisabled\b', markup), file
        else:
            buttons = re.findall(r'<(?:button|input|select|textarea)\b[^>]*>', markup)
            assert buttons and all(re.search(r'\bdisabled\b', b) for b in buttons), (file, component)
    return counts


def read(file, controls=None):
    raw = file.read_text(encoding='utf8')
    if controls is not None:
        controls.update(check_controls(raw, file))
    matches = FIELD.findall(raw)
    assert len(matches) == 1, (file, "guide count", len(matches))
    record = json.loads(unescape(matches[0]))
    assert raw.count('data-reader-open="start"') == 1, file
    assert 'data-pagefind-ignore' in raw, file
    assert re.search(r'<template [^>]*data-pagefind-ignore[^>]*data-reading-guide=', raw), file
    assert all(record.get(k, '').strip() for k in MANDATORY), (file, 'empty guide')
    task = record['task']
    assert task['ask'].strip() and task['answer'].strip() and record['links'], file
    for name in ['steps', 'terms']:
        for step in record.get(name, []):
            fields = ('label', 'body') if name == 'steps' else ('term', 'means')
            assert all(step[key].strip() for key in fields), (file, name, step)
    if record['kind'] in ('article', 'lab', 'study'):
        opts = task['options']
        assert len(opts) >= 2 and all(opt.strip() for opt in opts), file
        assert 0 <= task['correct'] < len(opts), (file, 'answer')
    if record['kind'] in ('article', 'paper'):
        scenes = [record['scene'], *record.get('extra', [])]
        assert len(set(scenes)) == len(scenes), file
        assert scenes == [unescape(src) for src in FRAME.findall(raw)], (file, scenes)
        assert raw.count('data-reader-open="compare"') == 1, file
        assert len(record['terms']) >= 2, file
    if record['kind'] == 'article':
        assert [s['href'] for s in record['steps']] == ['#theory', '#implementation', '#limitations'], file
        assert len(record['goals']) >= 2 and all(record['goals']), file
        for s in record['steps']:
            excerpt=raw.split('id="'+s['href'][1:]+'">',1)[1].split('<h2',1)[0]
            assert re.search(r'<(?:p|li)[ >]',excerpt), (file,s['href'])
    if record['kind'] == 'lesson':
        assert raw.count('data-reader-open="example"') == 1, file
        assert len(record['steps']) == 3 and record['lesson'] == file.parent.name, file
        for step in record['steps']:
            assert bool(step.get('rule')) != bool(step.get('code')), (file, 'example')
    if record['kind'] == 'study':
        assert record['study']['id'] and len(record['steps']) == 4, file
        assert all(s.get('rule') and s.get('value') for s in record['steps']), file
    if record['kind'] == 'lab':
        assert len(record['table']['names']) == 2, file
        rows = record['table']['items']
        assert len(rows) >= 3 and sum(x['input'] for x in rows) == 2, file
        assert all(len(x['values']) == 2 for x in rows), file
    if record['kind'] == 'project':
        assert all(x.get('code') and x.get('href') for x in record['steps']), file
    if record['kind'] == 'explainer':
        assert record['demo']['id'] == file.parent.name and record['demo']['end'] > 0, file
    if record['kind'] == 'paper':
        anchors = [x['href'] for x in record['steps']]
        assert anchors == ['#finding-'+str(i) for i in range(1, len(anchors))]+['#limits'], file
    return record, set(IDS.findall(raw))


def signature(record):
    def neutral(url):
        return re.sub('^/(en|zh)/', '/', url)
    task = record['task']
    return (record['kind'], len(record.get('terms', [])),len(record.get('goals', [])),record.get('scene'),
            record.get('extra'), record.get('lesson'), record.get('study'),
            task.get('correct'), len(task.get('options', [])),
            record.get('demo', {}).get('end'),
            [row['values'] for row in record.get('table', {}).get('items', [])],
            [(x.get('rule'), x.get('value'), bool(x.get('code')),
              neutral(x.get('href', ''))) for x in record.get('steps', [])],
            [neutral(link['href']) for link in record['links']])


def verify(root):
    ids, bilingual, targets, seen, counts = {}, {}, [], set(), Counter()
    guards = {'en':Counter(), 'zh':Counter()}
    for locale in ['en', 'zh']:
        index_file = root / locale / 'explainers' / 'index.html'
        extra = re.findall(r'data-lab-guide="([^"]+)"',index_file.read_text(encoding='utf8'))
        assert len(extra)==1, index_file
        index_guide=json.loads(unescape(extra[0]))
        assert index_guide['locale']==locale and len(index_guide['steps'])==3
        for link in index_guide['links']:
            ref=urlsplit(link['href'])
            targets.append(('/'+locale+'/explainers/', ref.path, ref.fragment))
        total = Counter()
        pages = sorted((root / locale).rglob('index.html'))
        for page in pages:
            slug = page.parent.relative_to(root / locale).as_posix()
            route = '/' + page.parent.relative_to(root).as_posix() + '/'
            if slug == 'labs':
                # The old lab directory is a noindex redirect, not a reading page.
                expected = '/' + locale + '/explainers/#experiments'
                assert 'url='+expected+'"' in page.read_text(encoding='utf8'), page
                targets.append((route, '/' + locale + '/explainers/', 'experiments'))
                continue
            record, ids[route] = read(page, guards[locale])
            prefix, _, suffix = slug.partition('/')
            kind = ROUTES[prefix] if suffix and slug != 'learn/practice' else 'route'
            assert record['kind'] == kind and record['locale'] == locale, page
            total[kind] += 1
            if locale == 'en':
                bilingual[slug] = signature(record)
            else:
                assert bilingual.pop(slug) == signature(record), (page, 'language drift')
            for link in record['links'] + record.get('steps', [])+record.get('before',[]):
                url = link.get('href')
                if not url:
                    continue
                assert url.startswith(('/'+locale+'/', '#')), (page, url)
                address = urlsplit(urljoin(ORIGIN+route, url))
                assert address.netloc == 'local.invalid' and address.path.startswith('/'+locale+'/'), (page, url)
                targets.append((route, unquote(address.path), unquote(address.fragment)))
            for scene in ([record['scene']] + record.get('extra', []) if 'scene' in record else []):
                assert scene.startswith('/anim/') and '..' not in scene and scene.endswith('.json'), page
                if scene in seen:
                    continue
                seen.add(scene)
                source = json.loads((root / scene.lstrip('/')).read_text(encoding='utf8'))
                assert len(source['steps']) >= 2 and len(source['els']) > 0, scene
                for lang in ['en', 'zh']:
                    assert source['title'][lang].strip(), scene
                    assert all(s['cap'][lang].strip() for s in source['steps']), scene
                counts['frames'] += len(source['steps'])
            counts['terms'] += len(record.get('terms', []))
            counts['steps'] += len(record.get('steps', []))
        assert total == EXPECTED, (locale, total)
        print(locale, dict(sorted(total.items())))
    assert guards['en'] == guards['zh'], 'mismatched activities'
    print(len(guards['en']), 'distinct activities,', sum(guards['en'].values()),
          'guarded instances per language. Separate controls checked on each applicable page.')
    assert not bilingual, list(bilingual)[:5]
    assert len(seen) == 1203, ('missing diagrams', len(seen))
    if (root / '404.html').exists():
        recovery, _ = read(root / '404.html')
        assert recovery['kind'] == 'route'
        for link in recovery['links']:
            ref = urlsplit(link['href'])
            targets.append(('/404.html', ref.path, ref.fragment))
    missing = [(a,b,c) for a,b,c in targets if b not in ids or (c and c not in ids[b])]
    assert not missing, ('missing destinations', len(missing), missing[:10])
    print(f'{len(ids)} reading pages across two languages, {len(targets)} local destinations, '
          f'{len(seen)} drawings with {counts["frames"]} paired frames, '
          f'{counts["terms"]} term entries and {counts["steps"]} example steps checked.')


if __name__ == '__main__':
    verify(Path(sys.argv[1] if len(sys.argv)>1 else 'dist'))
