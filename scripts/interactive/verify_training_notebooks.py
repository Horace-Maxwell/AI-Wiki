"""Run both teaching notebooks with a fresh Python kernel, nbclient and nbformat.
Run on our generated copies only. Never execute notebooks downloaded from a third party.
"""
from pathlib import Path
import math
import sys
import tempfile

from nbclient import NotebookClient
import nbformat

root = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
summaries = []
for locale in ("en", "zh"):
    path = root / locale / "examples" / "tiny-gpt.ipynb"
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    originals = [c for c in notebook.cells if c.cell_type == "code"]
    assert len(originals) == 9
    assert all(c.execution_count is None and not c.outputs for c in originals)
    with tempfile.TemporaryDirectory() as tmp:
        client = NotebookClient(notebook, kernel_name="python3", timeout=30, resources={"metadata": {"path": tmp}})
        client.execute()
    nbformat.validate(notebook)
    assert [c.execution_count for c in originals] == list(range(1, 10))
    assert all(o.output_type != "error" for c in originals for o in c.outputs)
    out = "".join(o.get("text", "") for c in originals for o in c.outputs)
    summaries.append(out)
    assert "parameters 744" in out and "predictions 30" in out
    assert "train 0.381434   held-out 0.962581" in out
    assert "greedy red ball rolls away" in out
    assert "top words away back" in out
    score = float(out.split("after distance ", 1)[1].split()[0])
    assert math.isclose(score, .9655131462758322, abs_tol=1e-9)
    assert "mean change 0.214242" in out
    print(locale, len(originals), "cells executed in Jupyter, TV distance", score)
assert summaries[0] == summaries[1]
print("The two executions printed identical numbers.")
