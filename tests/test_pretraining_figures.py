"""Computed semantics and geometry of seven012i teaching figure sets."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('pretraining_figures',ROOT/'scripts/render-pretraining-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class PretrainingFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_every_matrix_cell_geometry_label_and_sign(self):
  for (topic,lang,mobile),svg in self.trees.items():
   expected={(k,i,j) for k,g in self.data[topic]['grids'].items() if 'values' in g for i,row in enumerate(g['values']) for j in range(len(row))};seen=set()
   for node in svg.findall('.//s:rect[@data-matrix]',NS):
    a=node.attrib;k=a['data-matrix'];i,j=int(a['data-row']),int(a['data-column']);seen.add((k,i,j));record=self.data[topic]['grids'][k];value=record['values'][i][j];cw=((360 if mobile else 640)-90)/len(record['columns']);top=float(a['data-top'])
    self.assertEqual(float(a['data-value']),value);self.assertAlmostEqual(float(a['x']),64+j*cw,places=7);self.assertAlmostEqual(float(a['y']),top+i*40,places=7);self.assertAlmostEqual(float(a['width']),cw,places=7);self.assertEqual(float(a['height']),40)
    self.assertEqual(a['fill'],'#ffffff' if value==0 else f.ORANGE if value<0 else f.BLUE);self.assertAlmostEqual(float(a['fill-opacity']),1 if value==0 else abs(value)/record['maximum'],places=11)
    label=svg.find(f'.//s:text[@data-matrix-label="{k}:{i}:{j}"]',NS);self.assertIsNotNone(label);self.assertEqual(label.text,f'{value:.3g}');self.assertAlmostEqual(float(label.attrib['x']),64+(j+.5)*cw,delta=5e-5)
   self.assertEqual(seen,expected)
 def test_encoder_floor_and_three_scalar_model(self):
  d=self.data['encoder-decoder-llm'];a=np.array(d['grids']['attention']['values']);np.testing.assert_allclose(a.sum(axis=1),1);self.assertGreater(a[0,1],.95);np.testing.assert_allclose(a[0],a[1,::-1])
  n=d['numbers'];h=-.9*np.log(.9)-.1*np.log(.1);self.assertAlmostEqual(n['floor'],h);self.assertGreater(n['loss'],h);self.assertLess(n['loss'],.326);self.assertEqual(len(d['result']['parameters']),3)
  np.testing.assert_allclose(10**np.array(d['plots']['fit']['series'][0]['values']),np.array(d['result']['trace'])[:,1]-h)
 def test_bert_outcome_counts_and_different_denominators(self):
  d=self.data['bert'];r=d['result'];self.assertEqual(sum(d['bars']['outcomes']['values']),r['selected'])
  np.testing.assert_allclose(d['bars']['rates']['values'],[.15,.15*.8,.1+.1/10]);np.testing.assert_allclose(d['grids']['nsp']['values'],[[2/3,0],[0,2/3]])
  self.assertEqual(d['numbers']['nsp_accuracy'],.75);self.assertAlmostEqual(d['numbers']['nsp_loss'],-.5*np.log(2/3)-.25*np.log(1/3))
 def test_gpt_weight_traces_and_exact_conditioning(self):
  d=self.data['gpt'];p=d['plots']['weights'];self.assertEqual(p['x'],list(range(0,301,50)));self.assertAlmostEqual(p['series'][0]['values'][-1],np.log(9),places=5);self.assertAlmostEqual(p['series'][1]['values'][-1],-np.log(9),places=5)
  np.testing.assert_allclose(d['plots']['context']['series'][0]['values'],[.5,.82,.1+.8*81/82]);self.assertAlmostEqual(d['numbers']['posterior'],81/82)
 def test_t5_actual_sentinels_and_length_arithmetic(self):
  d=self.data['t5'];self.assertEqual(d['tokens']['source'],['a','<extra_id_0>','carries','two','<extra_id_1>','home']);self.assertEqual(d['tokens']['target'],['<extra_id_0>','small','robot','<extra_id_1>','blue','boxes','<extra_id_2>']);self.assertEqual(d['tokens']['original'],d['tokens']['recovered'])
  self.assertEqual(d['bars']['lengths']['values'],[8,6,7]);self.assertEqual(d['numbers'],dict(source500=450,target500=101,total500=551))
 def test_token_geometry_order_and_nonoverlap(self):
  for (topic,lang,mobile),svg in self.trees.items():
   if topic!='t5':continue
   width=360 if mobile else 640
   for key in ['original','source','target']:
    labels=svg.findall(f'.//s:text',NS);labels=[n for n in labels if n.attrib.get('data-token','').startswith(key+':')]
    self.assertEqual([n.text for n in labels],self.data['t5']['tokens'][key]);boxes=[]
    for i,label in enumerate(labels):
     box=svg.find(f'.//s:rect[@data-token-box="{key}:{i}"]',NS);self.assertIsNotNone(box);x,y,w,h=[float(box.attrib[k]) for k in ['x','y','width','height']];self.assertGreaterEqual(x,20);self.assertLessEqual(x+w,width-20);self.assertAlmostEqual(float(label.attrib['x']),x+w/2);self.assertAlmostEqual(float(label.attrib['y']),y+18)
     for bx,by,bw,bh in boxes:self.assertTrue(x>=bx+bw or bx>=x+w or y>=by+bh or by>=y+h)
     boxes.append((x,y,w,h))
 def test_objectives_conditional_entropy_and_shared_scales(self):
  d=self.data['pretraining-objectives'];h=-.1*np.log(.1)-.9*np.log(.9)
  np.testing.assert_allclose(d['bars']['ar']['values'],[np.log(2),np.log(2),h]);np.testing.assert_allclose(d['bars']['single']['values'],[h]*3);self.assertEqual(d['bars']['ar']['domain'],d['bars']['single']['domain'])
  np.testing.assert_allclose(d['bars']['pair']['values'],[2*np.log(2),np.log(2)+h]);self.assertAlmostEqual(d['numbers']['gap'],np.log(2)-h)
 def test_packed_mask_blocks_eight_cross_document_edges(self):
  d=self.data['next-token-prediction'];a=np.array(d['grids']['mask']['values']);segments=np.array([0,0,1,1,1,1]);expected=np.tril(np.ones((6,6)))*(segments[:,None]==segments[None,:]);np.testing.assert_array_equal(a,expected);self.assertEqual(d['numbers']['edges'],8)
 def test_next_token_weighting_and_termination(self):
  d=self.data['next-token-prediction'];r=d['result'];a,b=r['evaluation']['per_document'];self.assertAlmostEqual(d['bars']['averages']['values'][0],(2*a+4*b)/6);self.assertAlmostEqual(d['bars']['averages']['values'][1],(a+b)/2);self.assertAlmostEqual(d['numbers']['ppl'],np.exp((2*a+4*b)/6))
  values=d['plots']['mass']['series'][0]['values'];self.assertAlmostEqual(values[0],1/7);self.assertTrue(np.all(np.diff(values)>0));self.assertLess(values[-1],1);self.assertGreater(values[-1],.97)
 def test_mlm_reweighting_changes_joint_and_units(self):
  d=self.data['masked-language-modeling'];p=np.array([[.45,.05],[.1,.4]]);scores=p*p/(p.sum(axis=1)[:,None]*p.sum(axis=0)[None,:]);np.testing.assert_allclose(d['grids']['joint']['values'],p);np.testing.assert_allclose(d['grids']['normalized']['values'],scores/scores.sum());self.assertAlmostEqual(d['numbers']['mass'],148/99)
  values=d['bars']['ppl']['values'];self.assertAlmostEqual(values[1],values[0]**2);self.assertGreater(values[2],values[0]);self.assertEqual([d['numbers']['before'],d['numbers']['after']],[1,0]);self.assertEqual(d['grids']['joint']['maximum'],d['grids']['normalized']['maximum'])
if __name__=='__main__':unittest.main(verbosity=2)
