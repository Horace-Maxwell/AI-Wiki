"""Run every guided project the way a reader does and check its text: python3 scripts/check-projects.py [file ...].

Without files: src/data/projects/*.json. Every step runs after the steps before it; every answer runs after all steps.
--write stores what each piece prints next to it (`out`), so nobody types output by hand.
--draft puts it into editorial/projects/results/<id>.out.txt instead, for a writer at work.
--zip also builds the downloads in public/projects. The rules for writers are in editorial/projects/BRIEF.md.
"""
import ast, importlib.util, json, pathlib, re, subprocess, sys, time
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location('plain', ROOT / 'scripts/check-plain-words.py')
plain = importlib.util.module_from_spec(spec); spec.loader.exec_module(plain)
size, HARD, HAN = plain.size, plain.HARD, plain.HAN
LESSONS = plain.LESSONS
TOPICS = {line.split('|')[0] for line in (ROOT / 'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
ALLOWED = {'random', 'math', 'json', 'io', 'collections', 'time', 'string', 'statistics'}
BAD = {'eval', 'exec', 'compile', '__import__', 'open', 'input', 'breakpoint', 'globals', 'locals', 'vars', 'getattr', 'setattr', 'delattr', '__builtins__'}
LIMIT = {'en': {'build': 34, 'scene': 95, 'text': 95, 'seen': 60, 'try': 45, 'ask': 45, 'hint': 40, 'limits': 75},
         'zh': {'build': 62, 'scene': 170, 'text': 175, 'seen': 110, 'try': 85, 'ask': 85, 'hint': 75, 'limits': 140}}
SENTENCE = {'en': 24, 'zh': 46}
WIDTH = {'en': 62, 'zh': 50}
SMALL = {str(n) for n in range(0, 13)} | {'100'}
END = '\n@@@ part @@@\n'
MARK = END.strip()


def shape(code):
    """The program without its words, so that both languages can be compared."""
    tree = ast.parse(code)
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str): node.value = ''
    return ast.dump(tree)


def forbidden(code):
    """Projects compute and print; a program that reaches for anything else is not run."""
    try: tree = ast.parse(code)
    except SyntaxError as e: return [f'line {e.lineno}: {e.msg}']
    found = []
    for node in ast.walk(tree):
        names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ''] if isinstance(node, ast.ImportFrom) else []
        found += [f'imports {n}; only {", ".join(sorted(ALLOWED))}' for n in names if n.split('.')[0] not in ALLOWED]
        if isinstance(node, ast.Name) and node.id in BAD: found.append(f'uses {node.id}')
        if isinstance(node, ast.Attribute) and node.attr.startswith('_'): found.append(f'uses .{node.attr}')
    return found


def run(parts):
    """What each part prints when they run one after another in one program."""
    program = f'\nprint({MARK!r})\n'.join('\n'.join(p) for p in parts)
    done = subprocess.run([sys.executable, '-I', '-c', program], capture_output=True, text=True, timeout=60)
    return [o.strip('\n') for o in done.stdout.split(MARK)], done.stderr.strip()


def numbers(text):
    return re.findall(r'\d+(?:\.\d+)?', text.replace(',', ''))


def check(path, write, draft=False):
    problems, shown = [], []
    def say(where, what): problems.append(f'{path.name} {where}: {what}')
    p = json.loads(path.read_text())
    for key in ('id', 'level', 'minutes', 'lessons', 'topics', 'title', 'build', 'scene', 'steps', 'yours', 'limits'):
        if key not in p: say('file', f'"{key}" is missing')
    if problems: return problems
    if path.stem != p['id']: say('id', f'is {p["id"]}')
    if p['level'] not in (1, 2, 3): say('level', 'must be 1, 2 or 3')
    if not set(p['lessons']) <= LESSONS or not p['lessons']: say('lessons', f'unknown or missing: {sorted(set(p["lessons"]) - LESSONS)}')
    if not set(p['topics']) <= TOPICS or not p['topics']: say('topics', f'unknown or missing: {sorted(set(p["topics"]) - TOPICS)}')
    if not 4 <= len(p['steps']) <= 6: say('steps', 'needs 4 to 6 steps')
    if not 2 <= len(p['yours']) <= 3: say('yours', 'needs 2 or 3 tasks')
    unsafe = [f'{lang}: {what}' for lang in ('en', 'zh') for piece, key in [(s, 'code') for s in p['steps']] + [(t, 'answer') for t in p['yours']]
              for what in forbidden('\n'.join(piece[key][lang]))]
    if unsafe:
        for u in sorted(set(unsafe)): say('code', u)
        return problems
    pieces = [(f'step {i + 1}', s, 'code') for i, s in enumerate(p['steps'])] + [(f'task {i + 1}', t, 'answer') for i, t in enumerate(p['yours'])]
    for lang in ('en', 'zh'):
        steps = [s['code'][lang] for s in p['steps']]
        outs, error = run(steps)
        if error or len(outs) != len(steps):
            say(lang, f'step {len(outs)} fails: {error[-300:]}'); continue
        for i, task in enumerate(p['yours']):
            began = time.time()
            more, error = run(steps + [task['answer'][lang]])
            if error or len(more) != len(steps) + 1: say(f'{lang} task {i + 1}', f'the answer fails: {error[-300:]}'); more = ['']
            if time.time() - began > 6: say(f'{lang} task {i + 1}', 'steps and answer take over 6 seconds; make the work smaller')
            outs.append(more[-1])
        again, _ = run(steps)
        if again != outs[:len(steps)]: say(lang, 'prints something else the second time; use random.Random(1)')
        for (name, piece, key), out in zip(pieces, outs):
            code = '\n'.join(piece[key][lang])
            kept = piece.setdefault('out', {}) if write else piece.get('out', {})
            if write: kept[lang] = out.split('\n') if out else []
            elif draft: shown.append(f'== {lang} {name}\n{out}')
            elif kept.get(lang) != (out.split('\n') if out else []): say(f'{lang} {name}', '"out" is not what the code prints; run with --write')
            if not out: say(f'{lang} {name}', 'prints nothing')
            if out.count('\n') > 24: say(f'{lang} {name}', f'prints {out.count(chr(10)) + 1} lines, limit 25')
            lines = code.split('\n')
            if len(lines) > (34 if name == 'step 1' else 30): say(f'{lang} {name}', f'{len(lines)} lines of code; limit 30 (34 in step 1)')
            for line in lines + out.split('\n'):
                if size_of(line) > WIDTH[lang] + (12 if lang == 'zh' else 0): say(f'{lang} {name}', f'line too wide for a phone: {line[:50]}')
            for node in ast.walk(ast.parse(code)):
                if isinstance(node, (ast.ListComp, ast.DictComp, ast.SetComp, ast.GeneratorExp)) and p['level'] == 1: say(f'{lang} {name}', 'a comprehension in a first project; write a loop')
                if isinstance(node, ast.Lambda): say(f'{lang} {name}', 'uses lambda; write a small function')
            known = set(numbers('\n'.join(outs))) | set(numbers('\n'.join('\n'.join(q[k][lang]) for _, q, k in pieces))) | SMALL
            for field in ('seen',):
                gone = [n for n in numbers(piece[field][lang]) if n not in known and n.rstrip('0').rstrip('.') not in known]
                if gone: say(f'{lang} {name}', f'"seen" names {", ".join(gone)}, which no code or output shows')
    for name, piece, key in pieces:
        try:
            if shape('\n'.join(piece[key]['en'])) != shape('\n'.join(piece[key]['zh'])): say(name, 'the English and the Chinese program differ in more than their words')
        except SyntaxError as e: say(name, f'cannot be read: {e}')
    fields = [('build', p['build'], 'build'), ('scene', p['scene'], 'scene'), ('limits', p['limits'], 'limits')]
    fields += [(f'step {i + 1} {k}', s[k], k) for i, s in enumerate(p['steps']) for k in ('text', 'seen', 'try')]
    fields += [(f'task {i + 1} {k}', t[k], k) for i, t in enumerate(p['yours']) for k in ('ask', 'hint', 'seen')]
    for where, value, key in fields:
        for lang in ('en', 'zh'):
            text = value.get(lang, '').strip()
            if not text: say(f'{lang} {where}', 'is empty'); continue
            words = re.sub(r'`[^`]*`', 'x', text)
            if size(words, lang) > LIMIT[lang][key]: say(f'{lang} {where}', f'{size(words, lang)} long, limit {LIMIT[lang][key]}')
            for sentence in re.split(r'(?<=[.!?。！？；])\s*|\n+', words):
                if size(sentence, lang) > SENTENCE[lang]: say(f'{lang} {where}', f'a sentence of {size(sentence, lang)}, limit {SENTENCE[lang]}: {sentence[:44]}')
            if m := re.search(plain.BANNED[lang], text, re.I): say(f'{lang} {where}', f'uses "{m[0]}"')
            hard = {m[0].lower() for m in re.finditer(HARD[lang], words, re.I)}
            if hard: say(f'{lang} {where}', f'hard words: {", ".join(sorted(hard))}; say what they do')
            if re.search(r'[α-ωΑ-Ω\\$]|\*\*', words): say(f'{lang} {where}', 'has a formula sign or bold text')
            if text.count('`') % 2: say(f'{lang} {where}', 'a ` is missing')
            if lang == 'en' and HAN.search(text): say(f'en {where}', 'has Chinese characters')
            if lang == 'zh' and re.search(r'[\u3400-\u9fff][,;:?!]|[,;:?!][\u3400-\u9fff]', words): say(f'zh {where}', f'half-width punctuation: {text[:40]}')
    if draft: (ROOT / f'editorial/projects/results/{path.stem}.out.txt').write_text('\n'.join(shown) + '\n')
    if write: path.write_text(json.dumps(p, ensure_ascii=False, indent=2) + '\n')
    return problems


def size_of(line):
    return sum(2 if HAN.match(c) or '\u3000' <= c <= '\u303f' or '\uff00' <= c <= '\uffef' else 1 for c in line)


def package(p):
    """One finished program per language and a page that says how to run it."""
    def program(lang):
        parts = [f'# {p["title"][lang]}']
        for i, s in enumerate(p['steps']): parts.append(f'\n# {i + 1}. {s["title"][lang]}\n' + '\n'.join(s['code'][lang]))
        return '\n'.join(parts) + '\n'
    def tasks(lang): return '\n'.join(f'{i + 1}. {t["ask"][lang]}' for i, t in enumerate(p['yours']))
    readme = f"""# {p['title']['en']} / {p['title']['zh']}

{p['build']['en']}
{p['build']['zh']}

## Run it / 运行

You need Python 3.10 or newer, nothing else.
需要 Python 3.10 或更新的版本，不用装别的东西。

    python3 project-en.py
    python3 project-zh.py

## Now you / 轮到你

{tasks('en')}

{tasks('zh')}

The steps, with explanations and answers / 每一步的讲解和答案:
https://ai-wiki.horace-maxwell-dong.workers.dev/en/projects/{p['id']}/
https://ai-wiki.horace-maxwell-dong.workers.dev/zh/projects/{p['id']}/

The data is made up for learning. / 数据是为学习编的。
Code: MIT. Text: CC BY-SA 4.0. / 代码：MIT。文字：CC BY-SA 4.0。
"""
    with ZipFile(ROOT / f'public/projects/{p["id"]}.zip', 'w') as archive:
        for name, text in (('README.md', readme), ('project-en.py', program('en')), ('project-zh.py', program('zh'))):
            info = ZipInfo(name, date_time=(2026, 12, 22, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, text)


if __name__ == '__main__':
    flags = {a for a in sys.argv[1:] if a.startswith('--')}
    files = [pathlib.Path(a) for a in sys.argv[1:] if not a.startswith('--')] or sorted((ROOT / 'src/data/projects').glob('*.json'))
    bad = 0
    for f in files:
        found = check(f, '--write' in flags, '--draft' in flags); bad += len(found)
        for line in found: print(line)
        if '--zip' in flags and not found: package(json.loads(f.read_text()))
    print(f'{len(files)} projects, {bad} problems')
    sys.exit(bool(bad))
