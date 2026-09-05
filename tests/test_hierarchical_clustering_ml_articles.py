from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
import contextlib,io,re,copy,random,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'hierarchical-clustering.mdx').read_text()

def fence(lang,kind):return re.search(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[1]
CODE=fence('en','python');N={'__name__':'test'};exec(CODE,N)

def recurrence(x,method):
 # Independent Lance-Williams distances: no rescan of original cluster members.
 n=len(x);size={i:1 for i in range(n)}
 D={(i,j):(F(x[i])-F(x[j]))**2 if method=='ward' else abs(F(x[i])-F(x[j])) for i,j in combinations(range(n),2)}
 def get(a,b):return D[tuple(sorted((a,b)))]
 out=[]
 for t in range(n-1):
  level,a,b=min((get(a,b),a,b) for a,b in combinations(sorted(size),2));na,nb=size[a],size[b];node=n+t
  updates={}
  for c,nc in size.items():
   if c in (a,b):continue
   ac,bc=get(a,c),get(b,c)
   value=(min(ac,bc) if method=='single' else max(ac,bc) if method=='complete' else
          (na*ac+nb*bc)/(na+nb) if method=='average' else
          ((nc+na)*ac+(nc+nb)*bc-nc*level)/(nc+na+nb))
   updates[tuple(sorted((c,node)))]=value
  D={pair:v for pair,v in D.items() if a not in pair and b not in pair};D.update(updates)
  del size[a];del size[b];size[node]=na+nb;out.append((a,b,level,na+nb))
 return {'n':n,'method':method,'level_kind':'height-squared' if method=='ward' else 'height','merges':tuple(out)}

def union_partition(n,edges):
 parent=list(range(n))
 def root(i):
  while parent[i]!=i:i=parent[i]
  return i
 for a,b in edges:parent[root(a)]=root(b)
 return tuple(sorted(tuple(i for i in range(n) if root(i)==r) for r in set(root(i) for i in range(n))))

def cut_reference(model,k):
 # Node representatives become unions of original leaves, not concatenated member lists.
 n=model['n'];rep={i:i for i in range(n)};edges=[]
 for t,(a,b,_,_) in enumerate(model['merges'][:n-k]):
  edges.append((rep[a],rep[b]));rep[n+t]=rep[a]
 return union_partition(n,edges)

class HierarchyTests(unittest.TestCase):
 def test_full_tree_recurrence_reference(self):
  rng=random.Random(891)
  data=[[0],[0,1,2],[0,0,3],[0,1,4,5,9]]+[[F(rng.randrange(-8,9),rng.choice((1,2))) for _ in range(5)] for _ in range(2)]
  for x in data:
   for method in ('single','complete','average','ward'):
    model=N['fit'](x,method);self.assertEqual(model,recurrence(x,method))
    levels=[r[2] for r in model['merges']];self.assertEqual(levels,sorted(levels))
    for k in range(1,len(x)+1):self.assertEqual(N['cut_k'](model,k),cut_reference(model,k))
 def test_visible_differences_and_height_units(self):
  x=[0,1,4,5,9];ward=N['fit'](x,'ward')
  self.assertEqual(ward['merges'],((0,1,F(1),2),(2,3,F(1),2),(4,6,F(27),3),(5,7,F(363,5),5)))
  self.assertEqual(N['cut_k'](ward,2),((0,1),(2,3,4)))
  self.assertEqual(N['cut_height'](ward,5),((0,1),(2,3),(4,)))
  self.assertEqual(N['cut_height'](ward,6),((0,1),(2,3,4)))
  self.assertEqual(N['cut_height'](ward,1),((0,1),(2,3),(4,)))
  for method in ('single','average'):
   self.assertEqual(N['cut_k'](N['fit'](x,method),2),((0,1,2,3),(4,)))
  self.assertEqual(N['fit'](x,'complete')['merges'][2],(4,6,F(5),3))
 def test_single_cut_from_original_threshold_graph(self):
  for x in ([0,1,2],[0,1,4,5,9],[3,0,0,8],[-3,F(1,2),1]):
   model=N['fit'](x,'single')
   for h in (0,F(1,2),1,2,4,10):
    edges=[(i,j) for i,j in combinations(range(len(x)),2) if abs(x[i]-x[j])<=h]
    self.assertEqual(N['cut_height'](model,h),union_partition(len(x),edges))
 def test_ward_sse_telescopes_and_average_weights(self):
  x=[0,1,4,5,9];model=N['fit'](x,'ward');total=F()
  for t,(_,_,level,_) in enumerate(model['merges'],1):
   total+=level/2
   groups=cut_reference(model,len(x)-t)
   # Pairwise variance identity rather than centroid shifts.
   sse=sum((sum((F(x[i])-F(x[j]))**2 for i,j in combinations(g,2))/len(g) for g in groups),F())
   self.assertEqual(total,sse)
  self.assertEqual(N['merge_level'](tuple(map(F,[0,2,10,20])),(0,1,2),(3,),'average'),16)
 def test_ties_degeneracy_and_singleton(self):
  m=N['fit']([0,1,2],'single');self.assertEqual(N['cut_k'](m,2),((0,1),(2,)));self.assertEqual(N['cut_height'](m,1),((0,1,2),))
  for method in ('single','complete','average','ward'):
   m=N['fit']([2,2,2],method);self.assertEqual(N['cut_height'](m,0),((0,1,2),))
   s=N['fit']([2],method);self.assertEqual(s['merges'],());self.assertEqual(N['cut_height'](s,0),((0,),));self.assertEqual(N['tree_text'](s),'0')
 def test_scale_translation_and_preservation(self):
  x=[0,1,4,5,9];before=x[:]
  for method in ('single','complete','average','ward'):
   base=N['fit'](x,method);changed=N['fit']([7-3*v for v in x],method);factor=9 if method=='ward' else 3
   self.assertEqual(changed['merges'],tuple((a,b,factor*q,n) for a,b,q,n in base['merges']))
   snapshot=copy.deepcopy(base);N['cut_k'](base,2);N['cut_height'](base,4);N['tree_text'](base);self.assertEqual(base,snapshot)
   self.assertEqual(N['cut_height'](changed,12),N['cut_height'](base,4))
  self.assertEqual(x,before)
 def test_invalid_and_extreme_inputs(self):
  for x,method in (([],'single'),([True],'ward'),([F(1),0.0],'complete'),('abc','single'),([0],'weighted'),([0],False),([None],'average')):
   with self.assertRaises(ValueError):N['fit'](x,method)
  m=N['fit']([0,1])
  for k in (0,3,True,F(1)):
   with self.assertRaises(ValueError):N['cut_k'](m,k)
  for h in (-1,True,0.0,None):
   with self.assertRaises(ValueError):N['cut_height'](m,h)
  tiny=F(1,10**70);m=N['fit']([0,tiny,3*tiny],'ward');self.assertEqual(m['merges'][0][2],tiny*tiny);self.assertEqual(N['cut_height'](m,tiny),((0,1),(2,)))
 def test_bilingual_code_output_and_structure(self):
  self.assertEqual(CODE,fence('zh','python'));out=io.StringIO()
  with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
  self.assertEqual(out.getvalue().strip(),fence('en','text'));self.assertEqual(fence('en','text'),fence('zh','text'))
  for lang in ('en','zh'):
   s=article_text(lang);self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research']);self.assertEqual(s.count('<details>'),4)
  self.assertEqual(re.findall(r'\$\$(.*?)\$\$',article_text('en'),re.S),re.findall(r'\$\$(.*?)\$\$',article_text('zh'),re.S))

if __name__=='__main__':unittest.main()
