"""Load only actual production MDX, without draft fallback."""
from pathlib import Path
import re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 path=ROOT/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
def compact(result):
 return {k:v for k,v in result.items() if k not in ('initial_trace','traces','initial_counts')}
def figure_default(topic,data):return compact(data['result']['runs'][0])
def article_output(module):return compact(module.experiment())
I,R=map(load,('imitation-learning','inverse-rl'))
