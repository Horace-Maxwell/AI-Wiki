"""Verify exact 011n MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-music-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class MusicFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.computed={t:f.compute(t,cls.production) for t in f.TOPICS}
  cls.data={t:json.loads((ROOT/f'public/examples/audio/{t}/data.json').read_text()) for t in f.TOPICS}
  cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ('en','zh') for m in (False,True)}
 def test_exact_current_program_data_and_renderer(self):
  for t,d in self.data.items():self.assertTrue(f.audio.drawing.drawing.equivalent(self.computed[t],d))
  for (t,l,m),svg in self.trees.items():self.assertEqual((ROOT/f'public/examples/audio/{t}/{l}{"-mobile" if m else ""}.svg').read_text(),f.render(t,self.data[t],l=='zh',m))
 def test_accessible_svg_and_mode_has_no_fallback(self):
  for (t,l,m),svg in self.trees.items():
   self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ('title','desc'):self.assertTrue(svg.find('s:'+tag,NS).text)
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('requested input absent')):
   with self.assertRaises(FileNotFoundError):f.compute('music-information-retrieval',production=True)
 def test_signed_bars_geometry_and_labels(self):
  for (t,l,m),svg in self.trees.items():
   seen=set()
   for node in svg.findall('.//s:rect[@data-bar]',NS):
    a=node.attrib;k=a['data-bar'];i=int(a['data-index']);seen.add((k,i));r=self.data[t]['bars'][k];v=r['values'][i];lo,hi=r['domain'];left=float(a['data-left']);width=float(a['data-width']);zero=left-lo/(hi-lo)*width;end=left+(v-lo)/(hi-lo)*width
    self.assertEqual(float(a['data-value']),v);self.assertEqual(a['fill'],r['colors'][i]);self.assertAlmostEqual(float(a['x']),min(zero,end),places=7);self.assertAlmostEqual(float(a['width']),abs(end-zero),places=7)
    labels=svg.findall(f'.//s:text[@data-bar-label="{k}:{i}"]',NS);self.assertTrue(' '.join(n.text or '' for n in labels).endswith(f'{v:.6g}'))
   self.assertEqual(seen,{(k,i) for k,r in self.data[t]['bars'].items() for i in range(len(r['values']))})
 def test_signed_small_numbers_visible_without_fake_zero(self):
  for (t,l,m),svg in self.trees.items():
   nodes=svg.findall('.//s:text[@data-number]',NS);self.assertEqual({n.attrib['data-number'] for n in nodes},set(self.data[t]['numbers']))
   for k,v in self.data[t]['numbers'].items():
    s=' '.join(n.text or '' for n in nodes if n.attrib['data-number']==k);self.assertTrue(s.endswith(f'{v:.8g}'),(t,k,s))
 def test_every_curve_uses_real_coordinates_and_signed_range(self):
  for (t,l,m),svg in self.trees.items():
   d=self.data[t];lines=svg.findall('.//s:polyline[@data-plot]',NS);seen=set()
   for node in lines:
    a=node.attrib;k=a['data-plot'];record=d['plots'][k];line=next(s for s in record['series'] if s['key']==a['data-series']);seen.add((k,line['key']))
    points=np.array([[float(v) for v in p.split(',')] for p in a['points'].split()]);x,y,w,h=[float(a['data-'+n]) for n in ('x','y','width','height')];xmin,xmax,ymin,ymax=record['domain']
    expected=np.column_stack([x+(np.array(record['x'])-xmin)/(xmax-xmin)*w,y+h-(np.array(line['values'])-ymin)/(ymax-ymin)*h]);np.testing.assert_allclose(points,expected,rtol=0,atol=6e-9)
    self.assertEqual(node.attrib['stroke'],line['color']);self.assertTrue((points[:,0]>=x-1e-8).all() and (points[:,0]<=x+w+1e-8).all());self.assertTrue((points[:,1]>=y-1e-8).all() and (points[:,1]<=y+h+1e-8).all())
    circles=svg.findall(f'.//s:circle[@data-point="{k}:{line["key"]}"]',NS)
    self.assertEqual(len(circles),len(points) if len(points)<=65 else 0)
    for i,circle in enumerate(circles):np.testing.assert_allclose([float(circle.attrib['cx']),float(circle.attrib['cy'])],expected[i],rtol=0,atol=6e-9)
   self.assertEqual(seen,{(k,s['key']) for k,r in d['plots'].items() for s in r['series']})
 def test_grids_encode_row_column_value_and_sign(self):
  for (t,l,m),svg in self.trees.items():
   d=self.data[t];seen=set()
   for node in svg.findall('.//s:rect[@data-grid]',NS):
    a=node.attrib;k=a['data-grid'];i=int(a['data-row']);j=int(a['data-column']);seen.add((k,i,j));r=d['grids'][k];matrix=np.array(r['values']);nr,nc=matrix.shape;v=matrix[i,j];maximum=np.max(abs(matrix)) or 1
    self.assertEqual(float(a['data-value']),v);self.assertEqual(a['fill'],f.ORANGE if v<0 else f.BLUE);self.assertAlmostEqual(float(a['fill-opacity']),abs(v)/maximum,places=11)
    x,y,w,h=[float(a['data-'+n]) for n in ('left','top','total-width','total-height')];np.testing.assert_allclose([float(a[n]) for n in ('x','y','width','height')],[x+j*w/nc,y+(nr-1-i if r['flip'] else i)*h/nr,w/nc,h/nr],rtol=0,atol=6e-9)
    if nr<=4 and nc<=4:self.assertEqual(svg.find(f'.//s:text[@data-cell-label="{k}:{i}:{j}"]',NS).text,f'{v:.3f}')
   self.assertEqual(seen,{(k,i,j) for k,r in d['grids'].items() for i in range(len(r['rows'])) for j in range(len(r['columns']))})
 def test_mir_actual_path_and_rank_costs(self):
  d=self.data['music-information-retrieval'];r=d['result'];p=d['plots']['path']
  np.testing.assert_array_equal(np.column_stack([p['series'][0]['values'],p['x']]),r['aligned']['path'])
  self.assertEqual((d['numbers']['shift'],d['numbers']['start'],d['numbers']['end']),(10,3,8))
  values=d['bars']['cost']['values'];self.assertGreater(values[0],0);self.assertAlmostEqual(values[0],7.373568405855124e-8,places=12)
  self.assertTrue(values[0]<values[1]<values[2]<values[3]);np.testing.assert_allclose(d['grids']['chroma']['values'],r['query_chroma'])
 def test_mir_octave_periodicity_and_relevance(self):
  d=self.data['music-information-retrieval'];r=d['result'];p=d['plots']['tempo']
  self.assertEqual(p['x'],list(range(1,33)));self.assertEqual(p['series'][0]['values'][7],.125);self.assertEqual(p['series'][0]['values'][15],.125)
  self.assertEqual((d['numbers']['bpm8'],d['numbers']['bpm16']),(120,60));self.assertAlmostEqual(d['numbers']['octave_distance'],.0010573602637704807)
  self.assertEqual(r['exact_octave_pooling'][0],r['exact_octave_pooling'][1]);np.testing.assert_allclose(d['plots']['precision']['series'][0]['values'],[1,.5,2/3,.5]);self.assertAlmostEqual(d['numbers']['ap'],5/6)
 def test_generation_causal_loss_and_conditions(self):
  d=self.data['music-generation'];a=np.array(d['grids']['attention']['values']);np.testing.assert_array_equal(np.triu(a,1),np.zeros((8,8)));np.testing.assert_allclose(a.sum(axis=1),1)
  self.assertEqual(d['numbers']['parameters'],143);self.assertEqual(d['numbers']['causal_error'],0);self.assertEqual(d['plots']['loss']['x'],list(range(0,301,10)))
  self.assertAlmostEqual(d['numbers']['first'],2.157082199278487);self.assertAlmostEqual(d['numbers']['last'],.9719227476165504)
  for s in d['plots']['condition']['series']:self.assertAlmostEqual(sum(s['values']),1)
  self.assertGreater(d['plots']['condition']['series'][0]['values'][3],d['plots']['condition']['series'][1]['values'][3]);self.assertEqual(d['result']['samples']['0'][:8],[0,3,0,8,0,3,3,3]);self.assertEqual(d['result']['samples']['1'][:8],[0,2,0,8,0,2,4,4])
 def test_condition_prefix_matches_actual_shifted_input(self):
  import re,types
  p=ROOT/('src/content/articles/en/music-generation.mdx' if self.production else 'editorial/pending-011/drafts-011n/music-generation/en.mdx')
  code=re.findall(r'```python\n(.*?)\n```',p.read_text(),re.S)[0];m=types.ModuleType('actual_generation');exec(compile(code,str(p),'exec'),m.__dict__)
  parameters={k:np.asarray(v) for k,v in self.data['music-generation']['result']['parameters'].items()}
  for c in (0,1):np.testing.assert_allclose(m.objective([0,0],parameters,c)['probabilities'][-1],self.data['music-generation']['result']['condition_probabilities'][str(c)],atol=1e-12)
  for (t,l,mobile),svg in self.trees.items():
   if t=='music-generation':self.assertIn('Same prefix [0]' if l=='en' else '相同前缀[0]', ''.join(svg.itertext()))
 def test_generation_delay_and_independence(self):
  d=self.data['music-generation'];a=np.array(d['grids']['delay']['values']);self.assertEqual(a.shape,(6,3));codes=np.array(d['result']['codes'])
  for t in range(4):
   for k in range(3):self.assertEqual(a[t+k,k],codes[t,k])
  for row in range(6):
   for k in range(3):
    if not 0<=row-k<4:self.assertEqual(a[row,k],-1)
  p=np.array(d['grids']['joint']['values']);q=np.array(d['grids']['independent']['values']);np.testing.assert_allclose(np.outer(p.sum(axis=1),p.sum(axis=0)),q);self.assertEqual(q[p==0].sum(),.5);self.assertEqual(d['numbers']['impossible'],.5)
if __name__=='__main__':unittest.main()
