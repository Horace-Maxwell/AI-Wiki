"""Verify exact 011o MDX snapshots, plotted coordinates and synthesis counterexamples."""
from pathlib import Path
import importlib.util,json,unittest,xml.etree.ElementTree as ET
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('speech_figures',ROOT/'scripts/render-generative-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
NS={'s':'http://www.w3.org/2000/svg'}
class GenerativeFigureChecks(unittest.TestCase):
 production=False
 @classmethod
 def setUpClass(cls):
  cls.computed={t:f.compute(t,cls.production) for t in f.TOPICS}
  cls.data={t:json.loads((ROOT/f'public/examples/generative/{t}/data.json').read_text()) for t in f.TOPICS}
  cls.trees={(t,l,m):ET.parse(ROOT/f'public/examples/generative/{t}/{l}{"-mobile" if m else ""}.svg').getroot() for t in f.TOPICS for l in ('en','zh') for m in (False,True)}
 def test_exact_current_program_data_and_renderer(self):
  for t,d in self.data.items():self.assertTrue(f.audio.drawing.drawing.equivalent(self.computed[t],d))
  for (t,l,m),svg in self.trees.items():self.assertEqual((ROOT/f'public/examples/generative/{t}/{l}{"-mobile" if m else ""}.svg').read_text(),f.render(t,self.data[t],l=='zh',m))
 def test_accessible_svg_and_mode_has_no_fallback(self):
  for (t,l,m),svg in self.trees.items():
   self.assertEqual(svg.attrib['role'],'img');self.assertEqual(svg.attrib['aria-labelledby'],'title desc');self.assertEqual(float(svg.attrib['viewBox'].split()[2]),360 if m else 640)
   for tag in ('title','desc'):self.assertTrue(svg.find('s:'+tag,NS).text)
  from unittest.mock import patch
  with patch.object(Path,'read_text',side_effect=FileNotFoundError('requested input absent')):
   with self.assertRaises(FileNotFoundError):f.compute('generative-models',production=True)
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
 def test_generative_joint_and_validity(self):
  d=self.data['generative-models'];g=np.array(d['grids']['joint']['values']);np.testing.assert_allclose(g.sum(axis=1),1);np.testing.assert_allclose(g[1],1/8);self.assertEqual(g[3,0],1);np.testing.assert_allclose(d['bars']['valid']['values'],[1,.25,.8575,1]);self.assertEqual(d['numbers']['independent_tv'],.75)
 def test_generative_em_and_dimensional_bound(self):
  d=self.data['generative-models'];p=d['plots']['em'];self.assertEqual(p['x'],list(range(41)));self.assertTrue(np.all(np.diff(p['series'][0]['values'])<=1e-12));self.assertAlmostEqual(p['series'][0]['values'][-1],.8468812805019874)
  self.assertEqual(d['plots']['dimension']['x'],[3,8,32,128]);self.assertAlmostEqual(d['numbers']['valid128'],.01);self.assertAlmostEqual(d['numbers']['gap128'],np.log(100)/128)
  for row in d['dimension_cases']:self.assertLessEqual(row['excess_nll_per_dimension'],row['bound_per_dimension']+1e-12)
 def test_infinite_nll_has_no_zero_bar(self):
  d=self.data['generative-models'];self.assertIsNone(d['undefined']['memorizer_nll']['value']);self.assertTrue(d['undefined']['memorizer_nll']['support_failure']);self.assertEqual(len(d['bars']['nll']['values']),3)
  for (t,l,m),svg in self.trees.items():
   if t=='generative-models':self.assertIn('Memorizer NLL: +infinity.' if l=='en' else '记忆器NLL：正无穷。',''.join(svg.itertext()));self.assertEqual(len(svg.findall('.//s:rect[@data-bar="nll"]',NS)),3)
 def test_autoregressive_masks_and_counts(self):
  d=self.data['autoregressive-models'];g=d['grids'];w=np.array(g['w']['values']);v=np.array(g['v']['values']);a=np.array(g['a']['values']);self.assertEqual((w.sum(),v.sum(),a.sum()),(12,12,6));np.testing.assert_array_equal(np.tril(w@v+a),np.zeros((4,4)));self.assertEqual((d['numbers']['stored'],d['numbers']['effective'],d['numbers']['masked']),(74,40,34));self.assertEqual(d['numbers']['causal'],0)
 def test_autoregressive_training_order_and_leakage(self):
  d=self.data['autoregressive-models'];self.assertAlmostEqual(d['numbers']['first'],2.7721572985761216);self.assertAlmostEqual(d['numbers']['last'],1.6702760782392034);self.assertEqual(d['plots']['loss']['x'],list(range(0,501,10)))
  for s in d['plots']['joint']['series']+d['plots']['order']['series']:self.assertAlmostEqual(sum(s['values']),1)
  b=d['bars']['mass']['values'];self.assertAlmostEqual(b[0],1);self.assertAlmostEqual(b[1],(2/(1+np.exp(-4)))**4);self.assertLess(d['numbers']['copy_loss'],.08);self.assertGreater(np.max(abs(np.array(d['plots']['order']['series'][0]['values'])-d['plots']['order']['series'][1]['values'])),.01)
if __name__=='__main__':unittest.main()
