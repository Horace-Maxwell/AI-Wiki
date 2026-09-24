"""Only actual production MDX; never fall back to prototypes."""
from pathlib import Path
import re,types
R=Path(__file__).resolve().parents[1]
def load(topic):
 path=R/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\n(.*?)\n```',path.read_text(),re.S)[1]+'\n'
 module=types.ModuleType(topic);exec(compile(code,str(path),'exec'),module.__dict__);return module
def article_output(module):return module.experiment() if hasattr(module,'experiment') else module.train(0)
def figure_default(topic,data):return data['result'] if topic=='mcts' else data['result']['runs'][0]
C,A,M=map(load,('mcts','alphazero','muzero'))
