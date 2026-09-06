"""Run authored Python examples as real files, including spawn-safe __main__."""
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[1]
count = 0
with TemporaryDirectory(prefix='aiwiki-article-programs-') as temporary:
    for file in sorted((root/'src/content/articles/en').glob('*.mdx')):
        for index, code in enumerate(re.findall(r'```python\n([\s\S]*?)```', file.read_text())):
            program = Path(temporary)/f'{file.stem}-{index}.py'
            program.write_text(code)
            result = subprocess.run([sys.executable, str(program)], cwd=root,
                                    capture_output=True, text=True, timeout=15)
            if result.returncode:
                raise SystemExit(f'{file.name} example {index}: {result.stderr}')
            count += 1
print(f'{count} authored Python examples executed successfully (paired locale code checked separately).')
