"""Run this repository's authored Python examples and their assertions."""
from pathlib import Path
import re
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
count = 0
for file in sorted((root/'src/content/articles/en').glob('*.mdx')):
    for index, code in enumerate(re.findall(r'```python\n([\s\S]*?)```', file.read_text())):
        result = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, timeout=15)
        if result.returncode:
            raise SystemExit(f'{file.name} example {index}: {result.stderr}')
        count += 1
print(f'{count} authored Python examples executed successfully (paired locale code checked separately).')
