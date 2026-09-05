import contextlib
import importlib.util
import io
import os
from pathlib import Path
import re
import sys
import types
import unittest
root=Path(__file__).resolve().parent
os.environ['AIWIKI_EXPECTIMAX_DRAFT_ROOT']=str(root)
def example(topic):
    assert topic=='expectimax'
    text=(root/'en.mdx').read_text()
    namespace={}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(re.search(r'```python\n([\s\S]*?)```',text)[1],namespace)
    return namespace
stub=types.ModuleType('test_sample_articles')
stub.example=example
sys.modules['test_sample_articles']=stub
spec=importlib.util.spec_from_file_location('test_expectimax_search_articles',root/'test_expectimax_search_articles.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(module))
raise SystemExit(not result.wasSuccessful())
