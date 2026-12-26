"""Run the local baseline(s) and find the first output difference.
核对默认程序输出，报告第一处差异。
"""
import difflib
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def check(language):
    program = ROOT / ('project-' + language + '.py')
    wanted = (ROOT / ('expected-' + language + '.txt')).read_text(encoding='utf-8')
    try:
        result = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(program)],
                                capture_output=True, encoding='utf-8', timeout=45)
    except subprocess.TimeoutExpired:
        print(language, 'Time limit exceeded / 运行超时')
        return False
    if result.returncode:
        print(result.stderr)
        return False
    if wanted.rstrip() == result.stdout.rstrip():
        print(language, len(wanted.splitlines()), 'lines match / 行输出与原例一致')
        return True
    print(language, 'Output changed / 输出有变化')
    for line in difflib.unified_diff(wanted.splitlines(), result.stdout.splitlines(),
                                     fromfile='expected', tofile='actual', lineterm=''):
        print(line)
    return False


if __name__ == '__main__':
    langs = sys.argv[1:] or ['en', 'zh']
    if not set(langs) <= {'en', 'zh'}:
        sys.exit('python3 check_output.py [en] [zh]')
    good = [check(lang) for lang in langs]
    sys.exit(0 if all(good) else 1)
