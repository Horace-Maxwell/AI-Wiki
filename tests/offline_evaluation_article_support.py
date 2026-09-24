"""Only actual production MDX; no draft/prototype fallback."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx';code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__);return m
def compact(result):
 if 'estimates' not in result:return result
 return {**result,'estimates':{k:v for k,v in result['estimates'].items() if k!='rows'}}
def figure_default(topic,data):
 row=next(r for r in data['result']['runs'] if r['seed']==0 and (topic!='offline-rl' or r['rare_probability']==.05))
 return compact(row)
def article_output(module):return compact(module.experiment())
F,O=map(load,('offline-rl','off-policy-evaluation'))
