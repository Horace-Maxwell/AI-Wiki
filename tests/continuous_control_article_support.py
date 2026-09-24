"""Load only production MDX; no prototype/draft fallback."""
from pathlib import Path
import json,re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 path=ROOT/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 module=types.ModuleType(topic);exec(compile(code,str(path),'exec'),module.__dict__);return module
def article_output(module):
 return [module.solve(a) for a in (0.01,0.1,0.5,1.0)] if module.__name__=='maximum-entropy-rl' else module.train()
def figure_default(topic,data):
 return data['result']['runs'][0]['td3'] if topic=='td3' else data['result']['runs'][0] if topic=='sac' else data['result']
D,T,M,S=[load(t) for t in ('ddpg','td3','maximum-entropy-rl','sac')]
