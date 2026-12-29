"""Check paper guides against the brief and against the papers: python3 scripts/check-paper-guides.py [file ...].

Without files: every job and the original Attention example in editorial/papers/out. The rules are in editorial/papers/BRIEF.md. A result is only
accepted when its locator phrase and its numbers stand on the page it names (needs .paper-text, see
scripts/fetch-paper-text.py; papers without a local text are reported once and checked for form only).
"""
import importlib.util, json, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('plain', ROOT / 'scripts/check-plain-words.py')
plain = importlib.util.module_from_spec(spec); spec.loader.exec_module(plain)
size, HARD, HAN, LESSONS = plain.size, plain.HARD, plain.HAN, plain.LESSONS
PAPERS = {p['id']: p for p in json.loads((ROOT / 'editorial/papers/list.json').read_text())}
LIMIT = {
    'en': {'one': 32, 'stuck': 45, 'idea': 65, 'like': 60, 'found': 38, 'limits': 45, 'why': 24, 'means': 18},
    'zh': {'one': 60, 'stuck': 80, 'idea': 120, 'like': 110, 'found': 70, 'limits': 80, 'why': 44, 'means': 32},
}
BANNED = {
    'en': plain.BANNED['en'][:-3] + r'|groundbreaking|revolutionary|seminal|landmark)\b',
    'zh': plain.BANNED['zh'] + '|开创性|革命性|里程碑',
}
KEYS = ['one', 'stuck', 'idea', 'like', 'found', 'limits', 'read', 'words']
# Names a beginner has met in the lessons, or that only name a thing.
KNOWN = r'AI|IQ|GPT(?:-\d(?:\.\d)?)?|ChatGPT|BERT|ImageNet|AlexNet|YouTube|OpenAI|DeepMind|AlphaGo|AlphaZero|AlphaFold|LaTeX|Q|K|V|US|UK|U\.S|PhD|CD|DVD|TV|DNA|3D|2D|I+|IBM|MIT|NASA|IMDb|GitHub|StarCraft|DeepSeek|LLaMA|LoRA|[KMGT]B|iPhone|McDonald|JavaScript|OK'
# Words that are clear to a researcher only; the list of the plain-words boxes is used as well.
JARGON = {
    'en': r'\b(baselines?|zero-shot|few-shot|one-shot|fine-tun\w*|low-rank|batch size|dot products?|benchmarks?|compute(?= |\.|,)(?<!to compute)|converge\w*|exponents?|'
          r'supervised|unsupervised|downstream|entailment|state-of-the-art|adversarial\w*|checkpoints?|end-to-end|throughput|latency|sequential\w*|'
          r'architectures?|parameters?|dev|templates?|prompt tuning|residuals?|bound|sampling|autoencoders?|kernels?|corpus|corpora|tokeniz\w*)\b',
    'zh': r'基线|零样本|少样本|单样本|微调|低秩|批大小|批量大小|点积|内积|基准|收敛|指数幂|有监督|无监督|监督学习|下游|蕴含|端到端|吞吐|延迟|架构|参数量|对抗网络|残差|自编码器|语料',
}
SENTENCE = {'en': 24, 'zh': 48}
WORDS = dict(zip('zero one two three four five six seven eight nine ten eleven twelve'.split(), range(13)))


def flat(text):
    """Letters, digits and dots only, so line breaks, hyphenation and ligatures do not matter."""
    text = unicodedata.normalize('NFKC', text).lower()
    text = re.sub(r'(?<=\w)-\s*\n\s*(?=\w)', '', text)
    return re.sub(r'[^a-z0-9.%]+', '', text)


def pages(pid):
    f = ROOT / '.paper-text' / f'{pid}.txt'
    if not f.exists():
        return None
    parts = re.split(r'=== (?:page (\d+)|web page) ===\n', f.read_text())
    return {int(parts[i] or 1): parts[i + 1] for i in range(1, len(parts), 2)}


def numbers(text, plain=False):
    text = re.sub(r'(?<=\d),(?=\d{3})', '', text)
    if plain:
        return [n.rstrip('.') for n in re.findall(r'\d+(?:\.\d+)?', text)]
    # 126 million and 1.26 亿 are the same number, so large units are worked out before comparing.
    units = {'thousand': 1e3, 'million': 1e6, 'billion': 1e9, 'trillion': 1e12, '千': 1e3, '万亿': 1e12, '万': 1e4, '亿': 1e8}
    return [f'{round(float(n) * units[u], 6):.12g}' if u else n
            for n, u in re.findall(r'(\d+(?:\.\d+)?)(?:[ -]?(thousand|million|billion|trillion|千|万亿|万|亿))?', text)]


def check(path):
    problems = []
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        return [f'{path.name}: {error}'], 0
    job = ROOT / f'editorial/papers/jobs/{path.stem}.md'
    if job.exists():
        wanted = set(re.findall(r'^- `([a-z0-9-]+)`', job.read_text(), re.M))
        problems += [f'{p}: missing' for p in sorted(wanted - set(data))]
        problems += [f'{p}: not in this job' for p in sorted(set(data) - wanted)]
    for pid, g in data.items():
        say = lambda text: problems.append(f'{pid}: {text}')
        if pid not in PAPERS:
            say('unknown paper'); continue
        if set(g) != {'title', 'venue', 'lesson', 'en', 'zh', 'proof'}:
            say(f'needs exactly title, venue, lesson, en, zh, proof (has {", ".join(g)})'); continue
        if g['lesson'] is not None and g['lesson'] not in LESSONS:
            say(f'unknown lesson {g["lesson"]}')
        text = pages(pid)
        whole = flat('\n'.join(text.values())) if text else ''
        if text is None:
            say('no local text of the paper; run scripts/fetch-paper-text.py')
        elif flat(g['title']) not in whole and not any(p.get('scan') for p in g['proof']):
            say('the title is not printed like that in the paper')
        nums = {}
        for lang in ('en', 'zh'):
            part = g[lang]
            if list(part) != KEYS:
                say(f'{lang} needs exactly {", ".join(KEYS)}, in that order'); continue
            terms = ' '.join(w['term'] for w in part['words']).lower()
            pieces = [(k, part[k]) for k in ('one', 'stuck', 'idea', 'like', 'limits')] + [('found', f) for f in part['found']]
            pieces += [('why', r['why']) for r in part['read']] + [('means', w['means']) for w in part['words']]
            for key, value in pieces:
                n, most = size(value, lang), LIMIT[lang][key]
                if n > most:
                    say(f'{lang}.{key} has {n}, limit {most}: {value[:50]}')
                for sentence in re.split(r'(?<=[.!?;:])\s+(?=[A-Z0-9“"a-z])|(?<=[。！？；])', value):
                    if size(sentence, lang) > SENTENCE[lang]:
                        say(f'{lang}.{key} has a sentence of {size(sentence, lang)}, limit {SENTENCE[lang]}; split it: {sentence[:44]}')
                if key == 'found' and len(set(numbers(re.sub(r'[A-Za-z]+-?\d[\w.]*', '', value))) - {'100'}) > 3:
                    say(f'{lang}.found has more than 3 numbers; keep the ones that make the point: {value[:44]}')
                if m := re.search(BANNED[lang], value, re.I):
                    say(f'{lang}.{key} uses "{m[0]}"')
                if re.search(r'[α-ωΑ-Ω\\$]|\w_\w', value):
                    say(f'{lang}.{key} has a formula, a Greek letter or code: {value[:50]}')
                hard = {m[0].lower() for m in re.finditer(HARD[lang], value, re.I)}
                hard |= {m[0].lower() for m in re.finditer(JARGON[lang], value, re.I)}
                if key not in ('one', 'like'):
                    hard = {h for h in hard if h not in terms and h.rstrip('s') not in terms}
                if hard:
                    say(f'{lang}.{key} has hard words not explained in "words": {", ".join(sorted(hard))}')
                if key not in ('why', 'means'):
                    short = {m[0] for m in re.finditer(r'(?<![\w-])(?:[A-Za-z]*[A-Z][a-z]*[A-Z][A-Za-z]*(?:-?\d+)?)(?![\w])', value)}
                    named = {m[1] for m in re.finditer(r'(?:called|named|name is|叫作?|称为|名为|取名|命名为)\s*[“"]?([A-Za-z][\w-]*)', part['idea'])}
                    short -= named
                    short = {a for a in short if not re.fullmatch(KNOWN, a) and a.lower() not in terms and a.lower().rstrip('s') not in terms and a.lower() not in g['title'].lower()}
                    if short:
                        say(f'{lang}.{key} uses unexplained names: {", ".join(sorted(short))}')
                if lang == 'en' and HAN.search(value):
                    say(f'en.{key} has Chinese characters')
                if lang == 'zh' and re.search(r'[\u3400-\u9fff][,;:?!]|[,;:?!][\u3400-\u9fff]', value):
                    say(f'zh.{key} has half-width punctuation: {value[:40]}')
            if not 2 <= len(part['found']) <= 3: say(f'{lang}.found needs 2 or 3 results')
            if len(part['read']) != 3: say(f'{lang}.read needs 3 stops')
            if not 2 <= len(part['words']) <= 4: say(f'{lang}.words needs 2 to 4 words')
            nums[lang] = [sorted(numbers(f)) for f in part['found']]
        if len(nums) < 2: continue
        if len(g['en']['found']) != len(g['zh']['found']): say('found has a different number of results in the two languages')
        for i, f in enumerate(g['en']['found']):
            digits = {n for n in numbers(f)}
            zh = set(numbers(g['zh']['found'][i])) if i < len(g['zh']['found']) else set()
            spelled = {str(v) for w, v in WORDS.items() if re.search(rf'\b{w}\b', f, re.I)}
            han = {str(v) for v, w in enumerate('零一二三四五六七八九十') if i < len(g['zh']['found']) and w in g['zh']['found'][i]} | {'2'}
            if (digits - zh - han) or (zh - digits - spelled):
                say(f'found {i + 1}: numbers differ between English {sorted(digits)} and Chinese {sorted(zh)}')
        if len(g['proof']) != len(g['en']['found']) + 1:
            say('proof needs one entry per result and one for limits'); continue
        for i, p in enumerate(g['proof']):
            name = f'proof {i + 1}'
            if not {'page', 'where', 'find'} <= set(p): say(f'{name} needs page, where, find'); continue
            if text is None or p.get('scan'): continue
            if p['page'] not in text: say(f'{name}: the paper has no page {p["page"]}'); continue
            here = text[p['page']]
            if not p['find'] or not 2 <= len(p['find'].split()) <= 9: say(f'{name}: find needs 3 to 8 words'); continue
            if flat(p['find']) not in flat(here):
                on = [n for n, t in text.items() if flat(p['find']) in flat(t)]
                say(f'{name}: "{p["find"]}" is not on page {p["page"]}' + (f' (it is on {on})' if on else ''))
            if i < len(g['en']['found']) and 'about' not in g['en']['found'][i].lower():
                have = set(numbers(here, True)) | {str(v) for w, v in WORDS.items() if re.search(rf'\b{w}\b', here, re.I)}
                gone = [n for n in numbers(g['en']['found'][i], True) if n not in have and n not in {'100'} and not re.fullmatch(r'0\.\d+', n)]
                if gone: say(f'{name}: {", ".join(gone)} not on page {p["page"]}; name the page it is on, or say "about" if you rounded')
        for r in g['en']['read']:
            m = re.match(r'(Figure|Fig\.?|Table|Section|Page|Algorithm)\s*([\dIVX]+(?:\.\d+)*)', r['at'])
            if m and text and m[1] != 'Page':
                label = {'Figure': r'fig(?:ure|\.)?s?', 'Fig': r'fig(?:ure|\.)?s?', 'Fig.': r'fig(?:ure|\.)?s?'}.get(m[1], m[1].lower() + 's?')
                pattern = rf'{label}\s*{re.escape(m[2])}(?!\d)' if m[1] != 'Section' else rf'(?:section\s*|^\s*|\n\s*){re.escape(m[2])}[.\s]'
                if not re.search(pattern, '\n'.join(text.values()), re.I): say(f'read: the paper has no {m[0]}')
    return problems, len(data)


if __name__ == '__main__':
    files = [pathlib.Path(a) for a in sys.argv[1:]] or sorted((ROOT / 'editorial/papers/out').glob('*.json'))
    bad = total = 0
    for f in files:
        found, n = check(f); total += n; bad += len(found)
        for line in found: print(f.name, line)
    print(f'{total} guides in {len(files)} files, {bad} problems')
    sys.exit(bool(bad))
