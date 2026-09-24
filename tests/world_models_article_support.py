"""Production MDX only; never fall back to prototypes."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
def compact(result):
 return {**result,'variants':[{k:v for k,v in row.items() if k not in ('real_returns','dream_returns')} for row in result['variants']]}
def article_output(module):return compact(module.experiment())
def figure_default(topic,data):return compact(data['result']['runs'][0])
W=load('world-models')
