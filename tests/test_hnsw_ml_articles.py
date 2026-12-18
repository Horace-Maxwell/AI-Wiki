"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='hnsw';FORMULAS=6;CODE_LINES=99;name='hnsw';KIND='concept'
FOLDER=ROOT/'editorial/pending-014'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S)[1])
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S)[1]+'\n'
m=types.ModuleType(TOPIC)
exec(compile(program(read('en')),TOPIC+'-production-mdx','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-11),(a,b))
    else:case.assertEqual(a,b)
import numpy as np
docs={lang:(front(read(lang)),read(lang),program(read(lang))) for lang in ["en","zh"]}

import copy,itertools

from fractions import Fraction


article_module=m

class HNSW(unittest.TestCase):
 def test_empty_and_single(self):
  idx=article_module.HNSW(2);self.assertEqual(idx.search([0,0])['ids'],[]);idx.add([1,1],level=0);self.assertEqual(idx.search([0,0])['ids'],[0])
 def test_invariants(self):
  x,_=article_module.fixture();idx=article_module.HNSW(4)
  for row in x:idx.add(row)
  self.assertEqual(idx.levels[idx.entry],idx.top)
  for level,graph in enumerate(idx.graph):
   self.assertEqual(set(graph),{i for i,l in enumerate(idx.levels) if l>=level})
   for i,neighbors in graph.items():self.assertNotIn(i,neighbors);self.assertTrue(neighbors<=graph.keys());self.assertLessEqual(len(neighbors),8 if level==0 else 4)
 def test_complete_graph_reference(self):
  x=np.array([[0.,0.],[1,0],[-1,0],[0,1],[0,-1],[2,2]])
  idx=article_module.HNSW(2,m=8,ef_construction=12)
  for row in x:idx.add(row,level=0)
  for q in [[0,0],[.2,.3],[3,4]]:
   expected=sorted(range(len(x)),key=lambda i:(sum((float(a)-float(b))**2 for a,b in zip(q,x[i])),i))[:3]
   self.assertEqual(idx.search(q,3,6)['ids'],expected)
 def test_neighbor_diversity(self):
  idx=article_module.HNSW(2);idx.vectors=[np.array(x,dtype=float) for x in [[1,0],[1.1,0],[0,2]]]
  self.assertEqual(idx.select(np.zeros(2),[0,1,2],2),[0,2]);idx.heuristic=False;self.assertEqual(idx.select(np.zeros(2),[0,1,2],2),[0,1])
 def test_seed_and_upper_entry(self):
  x,_=article_module.fixture();a=article_module.HNSW(4);b=article_module.HNSW(4)
  for row in x[:25]:a.add(row);b.add(row)
  self.assertEqual(a.levels,b.levels);self.assertEqual(a.graph,b.graph)
  i=a.add([0,0,0,0],level=12);self.assertEqual(a.entry,i);self.assertEqual(a.top,12)
 def test_search_quality_and_cost(self):
  r=article_module.demo();np.testing.assert_allclose([x['recall_at5'] for x in r['rows']],[.94,.99,1,1]);self.assertGreater(r['rows'][-1]['mean_distance_calls'],120);self.assertGreater(r['build_distance_calls'],0)
 def test_invalid_and_duplicate(self):
  idx=article_module.HNSW(2)
  with self.assertRaises(ValueError):idx.search([0,0],5,4)
  with self.assertRaises(ValueError):idx.add([np.inf,0])
  with self.assertRaises(ValueError):idx.add([0,0],level=-1)
  for _ in range(5):idx.add([1,1],level=0)
  self.assertEqual(idx.search([1,1],3,5)['ids'],[0,1,2])

class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in (en,zh)]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)
    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ('en','zh'):
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale)
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],KIND)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<strong>Answer:</strong>' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)
    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources);self.assertEqual(guide['level'],front(read('en'))['level'])
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})
    def test_recorded_output_is_reproduced(self):
        equivalent(self,json.loads(json.dumps(m.demo(),allow_nan=False)),json.loads((FOLDER/'example.stdout.txt').read_text()))
    def test_frozen_files_and_final_review_bindings(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/generative'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],json.loads(json.dumps(m.demo(),allow_nan=False)))
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
