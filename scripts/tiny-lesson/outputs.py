"""Capture the trusted starter program's results for the offline reading copy."""
import contextlib
import io
import json
from pathlib import Path
import sys

outputs = {}
for locale in ("en", "zh"):
    scope = {}
    path = Path(sys.argv[1]) / f"tiny-gpt-{locale}.ipynb"
    book = json.loads(path.read_text(encoding="utf-8"))
    for cell in book["cells"]:
        if cell["cell_type"] != "code":
            continue
        with contextlib.redirect_stdout(io.StringIO()) as out:
            exec(compile(cell["source"], cell["id"], "exec"), scope)
        if locale == "zh":
            assert outputs[cell["id"]] == out.getvalue()
        outputs[cell["id"]] = out.getvalue()
print(json.dumps(outputs))
