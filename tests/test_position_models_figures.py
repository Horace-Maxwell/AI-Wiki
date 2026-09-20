"""Independent semantics and geometry for six original012h figure sets."""
from pathlib import Path
import importlib.util,itertools,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('position_models_figures',ROOT/'scripts/render-position-models-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class PositionModelsFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_mask_absolute_rows_and_probability_scope(self):
  d=self.data['causal-masking'];self.assertEqual(d['grids']['correct']['values'],[[1,1,1,1,0],[1,1,1,1,1]]);self.assertEqual(d['grids']['wrong']['values'],[[1,0,0,0,0],[1,1,0,0,0]])
  self.assertEqual(d['grids']['correct']['rows'],[3,4]);self.assertEqual(d['numbers'],dict(cache=0,unshifted=1,shifted=0));self.assertEqual(d['bars']['future']['values'][0],0);self.assertGreater(d['bars']['future']['values'][1],1)
 def test_every_matrix_cell_geometry_label_and_sign(self):
  for (topic,lang,mobile),svg in self.trees.items():
   expected={(k,i,j) for k,g in self.data[topic]['grids'].items() if 'values' in g for i,row in enumerate(g['values']) for j in range(len(row))};seen=set()
   for node in svg.findall('.//s:rect[@data-matrix]',NS):
    a=node.attrib;k=a['data-matrix'];i,j=int(a['data-row']),int(a['data-column']);seen.add((k,i,j));record=self.data[topic]['grids'][k];value=record['values'][i][j];cw=((360 if mobile else 640)-90)/len(record['columns']);top=float(a['data-top'])
    self.assertEqual(float(a['data-value']),value);self.assertAlmostEqual(float(a['x']),64+j*cw,places=7);self.assertAlmostEqual(float(a['y']),top+i*40,places=7);self.assertAlmostEqual(float(a['width']),cw,places=7);self.assertEqual(float(a['height']),40)
    self.assertEqual(a['fill'],'#ffffff' if value==0 else f.ORANGE if value<0 else f.BLUE);self.assertAlmostEqual(float(a['fill-opacity']),1 if value==0 else abs(value)/record['maximum'],places=11)
    label=svg.find(f'.//s:text[@data-matrix-label="{k}:{i}:{j}"]',NS);self.assertIsNotNone(label);self.assertEqual(label.text,f'{value:.3g}');self.assertAlmostEqual(float(label.attrib['x']),64+(j+.5)*cw,delta=5e-5)
   self.assertEqual(seen,expected)
 def test_sinusoidal_extrapolation_and_mse(self):
  d=self.data['positional-encoding'];p=d['plots']['extrapolate'];self.assertEqual(p['x'],list(range(4,12)));self.assertEqual(p['series'][0]['values'],p['x']);pred=np.array(p['series'][1]['values']);self.assertAlmostEqual(d['numbers']['future_mse'],np.mean((pred-p['x'])**2));self.assertGreater(d['numbers']['future_mse'],.5);self.assertLess(d['numbers']['train_mse'],1e-20);self.assertEqual(d['numbers']['norm'],2);self.assertGreater(d['numbers']['content_dot'],3)
 def test_rope_curve_is_unscaled_and_nonmonotonic(self):
  d=self.data['rotary-embeddings'];p=d['plots']['cosine'];np.testing.assert_allclose(p['series'][0]['values'],np.cos(np.arange(17)),atol=1e-15);self.assertEqual(p['domain'],[0,16,-1,1]);self.assertGreater(p['series'][0]['values'][6],p['series'][0]['values'][3]);self.assertGreater(d['bars']['positions']['values'][2],1)
 def test_rotation_vectors_use_equal_coordinate_scales(self):
  d=self.data['rotary-embeddings']['grids']['rotation'];np.testing.assert_allclose(d['vectors'],np.column_stack([np.cos([0,3,6]),np.sin([0,3,6])]),atol=1e-15)
  for (t,l,m),svg in self.trees.items():
   if t!='rotary-embeddings':continue
   nodes=svg.findall('.//s:line[@data-rotation]',NS);self.assertEqual(len(nodes),3)
   for node in nodes:
    a=node.attrib;i=int(a['data-rotation']);left,top,size=[float(a['data-'+k]) for k in ['left','top','size']];v=d['vectors'][i];np.testing.assert_allclose([float(a['x1']),float(a['y1'])],[left+size/2,top+size/2],atol=6e-9,rtol=0);np.testing.assert_allclose([float(a['x2']),float(a['y2'])],[left+(v[0]+1.25)*size/2.5,top+(1.25-v[1])*size/2.5],atol=6e-9,rtol=0)
 def test_relative_offset_grid_has_signed_key_minus_query(self):
  g=self.data['relative-position']['grids']['offsets'];np.testing.assert_array_equal(g['values'],np.clip(np.arange(5)[None,:]-np.arange(5)[:,None],-2,2));self.assertEqual(g['maximum'],2)
 def test_relative_key_value_effects_are_distinct(self):
  d=self.data['relative-position'];self.assertEqual(d['numbers']['translation'],0);self.assertEqual(d['numbers']['weight_gap'],0);self.assertGreater(d['numbers']['output_gap'],.6);np.testing.assert_allclose(d['bars']['queries']['values'],[np.sqrt(2),-np.sqrt(2)]);p=d['plots']['clipping'];self.assertEqual(p['x'],[1,2,8,50]);np.testing.assert_allclose(p['series'][0]['values'][1:],[p['series'][0]['values'][1]]*3)
 def test_encoder_visibility_entropy_and_separate_joint(self):
  d=self.data['encoder-only-models'];a=np.array(d['grids']['visibility']['values']);np.testing.assert_allclose(a.sum(axis=1),1);self.assertGreater(a[0,1],0);self.assertEqual(a[1,2],0)
  expected=-.9*np.log(.9)-.1*np.log(.1);self.assertAlmostEqual(d['numbers']['entropy'],expected);self.assertAlmostEqual(d['numbers']['left_loss'],np.log(2));self.assertAlmostEqual(d['numbers']['excess'],d['numbers']['bi_loss']-expected);self.assertGreater(d['numbers']['excess'],0);np.testing.assert_allclose(d['bars']['mass']['values'],[1,2*(.9**2+.1**2)])
 def test_decoder_joint_grid_order_and_actual_nonzero_training_gap(self):
  d=self.data['decoder-only-models'];g=d['grids']['joint'];bits=list(itertools.product([0,1],repeat=4));values=np.array(g['values']).ravel();self.assertEqual(g['rows'],['00','01','10','11']);self.assertEqual(g['columns'],g['rows']);self.assertAlmostEqual(float(values.sum()),1)
  for i,sequence in enumerate(bits):self.assertEqual(g['rows'][i//4]+g['columns'][i%4],''.join(map(str,sequence)))
  expected=(np.log(2)+3*(-.8*np.log(.8)-.2*np.log(.2)))/4;self.assertAlmostEqual(d['numbers']['floor'],expected);excess=np.array(d['result']['curve'])[:,1]-expected;self.assertTrue((excess>0).all());np.testing.assert_allclose(10**np.array(d['plots']['training']['series'][0]['values']),excess,atol=1e-15);self.assertGreater(d['numbers']['prob_error'],.002)
 def test_decoder_cache_size_and_parameter_count(self):
  n=self.data['decoder-only-models']['numbers'];self.assertEqual(n['scalars'],2*16*4*2);self.assertEqual(n['parameters'],4*2*2+2+1);self.assertEqual(n['cache'],0);self.assertEqual(n['mass'],1);self.assertGreater(n['loss'],n['floor'])
if __name__=='__main__':unittest.main(verbosity=2)
