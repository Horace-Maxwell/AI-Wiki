"""Load only actual production MDX, without draft fallback."""
from pathlib import Path
import re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 path=ROOT/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
def compact(result):
 result={k:v for k,v in result.items() if k not in ('episode_returns','bootstrap_draws','raw_scores')}
 if 'dual' in result:result['dual']={k:v for k,v in result['dual'].items() if k!='trace'}
 return result
def figure_default(topic,data):
 row=next(x for x in data['result']['runs'] if x['seed']==0 and (topic!='hierarchical-rl' or x['samples_per_option_start']==32))
 return compact(row)
def article_output(module):return compact(module.experiment())
H,S,E=map(load,('hierarchical-rl','safe-rl','rl-evaluation'))
