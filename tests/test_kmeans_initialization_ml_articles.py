from pathlib import Path
from fractions import Fraction as F
from itertools import permutations,product,combinations
import contextlib,io,re,copy,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'kmeans-initialization.mdx').read_text()

def fence(lang,kind):return re.search(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[1]
CODE=fence('en','python');N={'__name__':'test'};exec(CODE,N)

def distances(points):
 # Gram polarization, independent of the example's coordinate-difference helper.
 gram=[[sum((F(a)*F(b) for a,b in zip(x,y)),F()) for y in points] for x in points]
 return [[gram[i][i]+gram[j][j]-2*gram[i][j] for j in range(len(points))] for i in range(len(points))]

def reference(points,k):
 n=len(points);D=distances(points);out=[]
 for size in range(1,k+1):
  for path in permutations(range(n),size):
   chance=F(1,n);valid=True
   for t in range(1,size):
    weights=[min(D[i][j] for j in path[:t]) for i in range(n)]
    if not sum(weights):valid=False;break
    chance*=weights[path[t]]/sum(weights)
   cost=sum((min(D[i][j] for j in path) for i in range(n)),F())
   if valid and chance and (size==k or cost==0):out.append((path,chance,cost,'complete' if size==k else 'zero-potential'))
 return tuple(sorted(out))

def optimum_two(points):
 # All unordered two-partitions, with a nonempty group containing record zero.
 n=len(points);best=None
 for rest in product((0,1),repeat=n-1):
  labels=(0,)+rest
  if 1 not in labels:continue
  groups=[[points[i] for i,c in enumerate(labels) if c==j] for j in (0,1)]
  cost=F()
  for group in groups:
   center=tuple(sum((F(x[d]) for x in group),F())/len(group) for d in range(2))
   cost+=sum((sum(((F(a)-b)**2 for a,b in zip(x,center)),F()) for x in group),F())
  best=cost if best is None else min(best,cost)
 return best

class InitializationTests(unittest.TestCase):
 def test_full_laws_and_every_path_replay(self):
  data=[[(0,0)],[(0,0),(0,0),(2,0)],[(0,0),(1,1),(-1,1)], [(-2,0),(-1,1),(0,0),(8,0),(9,1)]]
  for points in data:
   for k in range(1,min(3,len(points))+1):
    ref=reference(points,k);got=N['seeding_law'](points,k)
    self.assertEqual(tuple(sorted(got['outcomes'])),ref)
    self.assertEqual(got['mass'],1)
    self.assertEqual(got['expected_potential'],sum((p*c for _,p,c,_ in ref),F()))
    D=distances(points)
    for path,prob,cost,status in ref:
     draws=[];trace=[]
     for t,j in enumerate(path):
      w=[F(1)]*len(points) if t==0 else [min(D[i][q] for q in path[:t]) for i in range(len(points))]
      p=tuple(x/sum(w) for x in w);u=sum(p[:j])+p[j]/2;draws.append(u)
      post=sum((min(D[i][q] for q in path[:t+1]) for i in range(len(points))),F())
      trace.append((p,u,j,post))
     report=N['seed'](points,k,draws+[0]*(k-len(draws)))
     self.assertEqual(report,{'indices':path,'centers':tuple(tuple(map(F,points[j])) for j in path),'potential':cost,'trace':tuple(trace),'status':status})
 def test_known_costs_and_global_center_distinction(self):
  points=[(-2,0),(-1,1),(0,0),(8,0),(9,1)];law=N['seeding_law'](points,2)
  self.assertEqual(law['expected_potential'],F(1595888,150195));self.assertEqual(len(law['outcomes']),20)
  self.assertEqual(optimum_two(points),F(11,3));D=distances(points)
  costs=[sum(min(D[i][a],D[i][b]) for i in range(5)) for a,b in combinations(range(5),2)]
  self.assertEqual(min(costs),6);self.assertEqual(sum(costs)/len(costs),77)
  bad=N['seed'](points,2,[0,0]);self.assertEqual(bad['potential'],184)
  self.assertIn(((0,1),F(1,570),F(184),'complete'),law['outcomes'])
 def test_cumulative_boundaries_and_zero_weights(self):
  p=[(0,0),(1,0),(2,0)]
  self.assertEqual(N['seed'](p,2,[F(1,3),0])['indices'],(1,0))
  self.assertEqual(N['seed'](p,2,[0,F(1,5)])['indices'],(0,2))
  self.assertEqual(N['seed'](p,2,[0,F(1,10)])['indices'],(0,1))
 def test_repeats_and_zero_potential_status(self):
  p=[(0,0),(0,0),(3,0)]
  self.assertEqual(N['seed'](p,3,[0,0,0])['status'],'zero-potential')
  self.assertEqual(N['seed'](p,2,[0,0])['status'],'complete')
  self.assertEqual(N['seed']([(1,1)]*4,4,[0]*4)['indices'],(0,))
  self.assertEqual(N['seeding_law']([(1,1)]*4,4)['expected_potential'],0)
  law=N['seeding_law'](p,1)
  self.assertEqual(sum(prob for path,prob,_,_ in law['outcomes'] if path[0]<2),F(2,3))
 def test_uniform_one_center_identity_and_isometries(self):
  p=[(-2,0),(-1,1),(0,0),(8,0),(9,1)];mu=tuple(sum(F(x[d]) for x in p)/len(p) for d in range(2))
  opt=sum((sum((F(a)-b)**2 for a,b in zip(x,mu)) for x in p),F())
  self.assertEqual(N['seeding_law'](p,1)['expected_potential'],2*opt)
  base=N['seed'](p,3,[F(1,4),F(2,3),F(1,7)])
  transformed=[(7-3*y,-4+3*x) for x,y in p]
  got=N['seed'](transformed,3,[F(1,4),F(2,3),F(1,7)])
  self.assertEqual(got['indices'],base['indices']);self.assertEqual(got['potential'],9*base['potential'])
  self.assertEqual([t[0] for t in got['trace']],[t[0] for t in base['trace']])
 def test_invalid_inputs_and_unused_tail(self):
  for p,k,u in [([],1,[0]),([(0,)],1,[0]),([(0,False)],1,[0]),([(0.,0)],1,[0]),([(0,0)],True,[0]),([(0,0)],0,[]),([(0,0)],2,[0,0]),([(0,0)],1,[1]),([(0,0)],1,[-1]),([(0,0)],1,[False]),([(0,0)],1,[]),([(0,0),(0,0)],2,[0,1]),([(0,0)],1,[0.0])]:
   with self.assertRaises(ValueError):N['seed'](p,k,u)
  p=[[0,0],[1,0]];u=[0,0];before=copy.deepcopy((p,u));N['seed'](p,2,u);N['seeding_law'](p,2);self.assertEqual((p,u),before)
 def test_extreme_rational_scale(self):
  tiny=F(1,10**60);p=[(0,0),(tiny,0),(3*tiny,0)]
  got=N['seed'](p,2,[0,F(1,10)])
  self.assertEqual(got['indices'],(0,2));self.assertEqual(got['potential'],tiny*tiny)
 def test_bilingual_example(self):
  self.assertEqual(CODE,fence('zh','python'));out=io.StringIO()
  with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
  self.assertEqual(out.getvalue().strip(),fence('en','text'));self.assertEqual(fence('en','text'),fence('zh','text'))
  for lang in ('en','zh'):
   s=article_text(lang);self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research']);self.assertEqual(s.count('<details>'),4)
  self.assertEqual(re.findall(r'\$\$(.*?)\$\$',article_text('en'),re.S),re.findall(r'\$\$(.*?)\$\$',article_text('zh'),re.S))

if __name__=='__main__':unittest.main()
