"""Load only real production MDX; never use prototype or draft fallback."""
from pathlib import Path
import contextlib,io,itertools,json,math,re,types
ROOT=Path(__file__).resolve().parents[1]
def load(topic):
 p=ROOT/f'src/content/articles/en/{topic}.mdx'
 code=re.search(r'```python\n(.*?)\n```',p.read_text(),re.S)[1]+'\n'
 m=types.ModuleType(topic);exec(compile(code,str(p),'exec'),m.__dict__);return m
def article_output(module):
 capture=io.StringIO()
 with contextlib.redirect_stdout(capture):module.main()
 return json.loads(capture.getvalue())
pg,rf,ac,ga,tr,pp=[load(t) for t in ('policy-gradients','reinforce','actor-critic','advantage-estimation','trpo','ppo')]

def close_vector(test, got, want, places=8):
    test.assertEqual(len(got), len(want))
    for x, y in zip(got, want):
        test.assertAlmostEqual(x, y, places=places)

def episodes(theta):
    p = [1/(1+math.exp(-x)) for x in theta]
    for a, b in itertools.product((0, 1), repeat=2):
        branch = a+1
        weight = (p[0] if a else 1-p[0])*(p[branch] if b else 1-p[branch])
        yield weight, [(0, a, -0.1*a), (branch, b, float(b) if a else 0.4*(1-b))]
