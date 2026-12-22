#!/usr/bin/env python3
"""Check the plain sentences of the timeline against editorial/timeline/BRIEF.md.

Usage: python3 scripts/check-timeline-plain.py [file ...]      (default: every job)
       python3 scripts/check-timeline-plain.py --merge         writes src/data/timeline-plain.json
"""
import importlib.util, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('plain', ROOT / 'scripts/check-plain-words.py')
plain = importlib.util.module_from_spec(spec); spec.loader.exec_module(plain)
size, HARD = plain.size, plain.HARD
B = ROOT / 'editorial' / 'timeline'
TOTAL, SENTENCE = {'en': 34, 'zh': 62}, {'en': 22, 'zh': 48}
BANNED = {'en': r'\b(simply|just|obviously|basically|powerful|crucial|groundbreaking|revolutionary|landmark|milestone|pav(?:e|ed|ing) the way)\b',
          'zh': r'显然|其实|至关重要|开创性|革命性|里程碑|奠定基础'}


def check(path):
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        return [str(error)], {}
    job = (B / 'jobs' / f'{path.stem}.md').read_text()
    blocks = dict(re.findall(r'^- `([^`]+)` (.*?)(?=^- `|\Z)', job, re.M | re.S))
    out = [f'{i}: missing' for i in blocks if i not in data] + [f'{i}: not in this job' for i in data if i not in blocks]
    for i, entry in data.items():
        if set(entry) != {'en', 'zh'}:
            out.append(f'{i}: needs exactly en and zh'); continue
        for lang, text in entry.items():
            say = lambda what: out.append(f'{i}.{lang}: {what}')
            if size(text, lang) > TOTAL[lang]: say(f'{size(text, lang)} long, limit {TOTAL[lang]}')
            for s in re.split(r'(?<=[.!?])\s+(?=[A-Z“"])|(?<=[。！？])', text):
                if size(s, lang) > SENTENCE[lang]: say(f'a sentence of {size(s, lang)}, limit {SENTENCE[lang]}: {s[:40]}')
            if m := re.search(BANNED[lang], text, re.I): say(f'uses "{m[0]}"')
            if m := re.search(HARD[lang], text, re.I): say(f'hard word "{m[0]}": say what it does')
            if lang == 'zh' and re.search(r'[\u3400-\u9fff][,;:?!]|[,;:?!][\u3400-\u9fff]', text): say('half-width punctuation')
            if lang == 'en' and (m := re.search(r'\b(first|invent\w*|prove[sd]?|best)\b', text, re.I)) and m[0].lower()[:5] not in blocks.get(i, '').lower():
                say(f'"{m[0]}" does not stand in the description')
            for n in re.findall(r'\d+(?:\.\d+)?', text.replace(',', '')):
                if n not in blocks.get(i, '').replace(',', ''): say(f'the number {n} does not stand in the description')
    return out, data


if __name__ == '__main__':
    files = [pathlib.Path(a) for a in sys.argv[1:] if a != '--merge'] or sorted((B / 'out').glob('job-*.json'))
    bad, merged = 0, {}
    for f in files:
        found, data = check(f); bad += len(found); merged.update(data)
        for line in found: print(f.name, line)
    print(f'{len(merged)} events in {len(files)} files, {bad} problems')
    if '--merge' in sys.argv and not bad:
        (ROOT / 'src/data/timeline-plain.json').write_text(json.dumps(merged, ensure_ascii=False, indent=1) + '\n')
    sys.exit(bool(bad))
