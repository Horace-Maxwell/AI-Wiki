"""Run every Python cell in the lessons, the way a reader would, and print what it shows.

A cell must run unless it is marked `breaks`, and a `breaks` cell must fail.
Both languages must show the same numbers. Use --show to read the output.
"""
import pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1] / 'src/content/lessons'
CELL = re.compile(r'<PythonCell\b([^`]*)code=\{`((?:[^`\\]|\\.)*)`\}', re.S)
bad, total, numbers = [], 0, {}
for path in sorted(ROOT.glob('*/*.mdx')):
    text = path.read_text()
    cells = CELL.findall(text)
    if len(cells) != text.count('<PythonCell'):
        bad.append(f'{path.relative_to(ROOT)}: a cell could not be read')
    for i, (props, code) in enumerate(cells, 1):
        total += 1
        name = f'{path.relative_to(ROOT)} cell {i}'
        code = re.sub(r'\\(.)', r'\1', code) if '\\`' in code or '\\\\' in code or '\\$' in code else code
        run = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=60)
        if bool(run.returncode) != ('breaks' in props):
            bad.append(f'{name}: {"should fail but ran" if "breaks" in props else run.stderr.strip()[-300:]}')
        shown = re.findall(r'-?\d+(?:\.\d+)?', run.stdout)
        other = numbers.setdefault((path.name, i), (name, shown))
        if other[1] != shown:
            bad.append(f'{name} and {other[0]} show different numbers')
        if '--show' in sys.argv and (len(sys.argv) < 3 or path.stem in sys.argv):
            print(f'== {name}\n{run.stdout or run.stderr[-200:]}', end='')
print('\n'.join(bad) or f'{total} lesson cells checked')
sys.exit(bool(bad))
