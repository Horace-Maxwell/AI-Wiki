"""Production MDX only; no draft or prototype fallback."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 module=types.ModuleType(topic);exec(compile(code,str(path),'exec'),module.__dict__);return module
def article_output(module):return module.experiment()
def figure_default(topic,data):return data['result']
M,D=map(load,('model-based-rl','dyna'))
