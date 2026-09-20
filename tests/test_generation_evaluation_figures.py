"""Independent semantics and actual coordinates for the six012g figure sets."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('generation_evaluation_figures',ROOT/'scripts/render-generation-evaluation-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class GenerationEvaluationFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_video_closed_counts_and_units(self):
  d=self.data['video-generation'];np.testing.assert_allclose(d['bars']['coherence']['values'],[10/625,10/40,1]);np.testing.assert_allclose(d['bars']['nll']['values'],[4*np.log(5),np.log(40),np.log(10)]);self.assertEqual(d['numbers']['reversal'],0)
 def test_each_filmstrip_cell_matches_actual_clips(self):
  rows=[[0,4,3,2],[0,1,2,3]];self.assertEqual(self.data['video-generation']['grids']['clips']['values'],rows)
  for (t,l,m),svg in self.trees.items():
   if t!='video-generation':continue
   width=360 if m else 640;gap=(width-40-240)/3;nodes=svg.findall('.//s:rect[@data-clip]',NS);self.assertEqual(len(nodes),40)
   for node in nodes:
    a=node.attrib;k,i,j=[int(a[n]) for n in ['data-clip','data-frame','data-cell']];value=int(j==rows[k][i]);self.assertEqual(int(a['data-value']),value);self.assertEqual(a['fill'],f.BLUE if value else '#ffffff');self.assertAlmostEqual(float(a['x']),20+i*(60+gap)+12*j);self.assertEqual(float(a['width']),12);self.assertEqual(float(a['height']),18)
   for k in range(2):
    for i in range(4):self.assertEqual(sum(int(n.attrib['data-value']) for n in nodes if int(n.attrib['data-clip'])==k and int(n.attrib['data-frame'])==i),1)
 def test_alignment_scatter_keeps_equal_units(self):
  record=self.data['multimodal-alignment']['grids']['coordinates']
  for key in ['anchor','observed','aligned']:np.testing.assert_allclose(np.linalg.norm(record[key],axis=1),1,atol=1e-13)
  for (t,l,m),svg in self.trees.items():
   if t!='multimodal-alignment':continue
   nodes=svg.findall('.//s:circle[@data-scatter]',NS);self.assertEqual(len(nodes),16)
   for node in nodes:
    a=node.attrib;value=record[a['data-scatter']][int(a['data-index'])];left,top,size=[float(a['data-'+k]) for k in ['left','top','size']];expected=[left+(value[0]+1.25)*size/2.5,top+size-(value[1]+1.25)*size/2.5];np.testing.assert_allclose([float(a['cx']),float(a['cy'])],expected,rtol=0,atol=6e-9)
   links=svg.findall('.//s:line[@data-correspondence]',NS);self.assertEqual(len(links),8)
   for link in links:
    a=link.attrib;i=int(a['data-correspondence']);size=min(260,(360 if m else 640)-100);left=((360 if m else 640)-size)/2
    anchor=svg.findall(f'.//s:circle[@data-scatter="anchor"][@data-index="{i}"]',NS)[0];observed=svg.findall(f'.//s:circle[@data-scatter="observed"][@data-index="{i}"]',NS)[0]
    for suffix,node in [('1',anchor),('2',observed)]:np.testing.assert_allclose([float(a['x'+suffix]),float(a['y'+suffix])],[float(node.attrib['cx']),float(node.attrib['cy'])],atol=1e-8,rtol=0)
    self.assertEqual(anchor.attrib['fill'],'#ffffff');self.assertEqual(observed.attrib['fill'],f.ORANGE)
 def test_unseen_direction_is_not_training_error(self):
  d=self.data['multimodal-alignment'];np.testing.assert_array_equal(d['bars']['retrieval']['values'],[0,1,1,0]);np.testing.assert_array_equal(d['bars']['unseen']['values'],[1,0]);self.assertEqual(d['numbers']['identity_loss'],0);self.assertEqual(d['numbers']['reflection_loss'],0)
 def test_prd_hand_values_at_supplied_slopes(self):
  d=self.data['generative-evaluation']['grids']['prd'];self.assertEqual(d['slopes'],[.25,.5,1,2,4]);expected={'correct':[.25,.5,1,1,1],'drop':[.125,.25,.5,1,1],'noise':[.25,.5,.5,.5,.5],'reweight':[.225,.35,.6,1,1]}
  for line in d['curves']:
   np.testing.assert_allclose(line['precision'],expected[line['key']]);np.testing.assert_allclose(line['recall'],np.array(expected[line['key']])/d['slopes'])
 def test_prd_horizontal_recall_vertical_precision(self):
  curves={c['key']:c for c in self.data['generative-evaluation']['grids']['prd']['curves']}
  for (t,l,m),svg in self.trees.items():
   if t!='generative-evaluation':continue
   lines=svg.findall('.//s:polyline[@data-prd]',NS);self.assertEqual(len(lines),4)
   for node in lines:
    a=node.attrib;d=curves[a['data-prd']];left,top,size=[float(a['data-'+k]) for k in ['left','top','size']];points=np.array([[float(v) for v in pair.split(',')] for pair in a['points'].split()]);expected=np.column_stack([left+np.array(d['recall'])*size,top+(1-np.array(d['precision']))*size]);np.testing.assert_allclose(points,expected,rtol=0,atol=6e-9);self.assertEqual(a['stroke'],d['color'])
    markers=svg.findall(f'.//s:circle[@data-prd-point="{d["key"]}"]',NS);self.assertEqual(len(markers),5)
    for n,point in zip(markers,expected):np.testing.assert_allclose([float(n.attrib['cx']),float(n.attrib['cy'])],point,rtol=0,atol=6e-9)
 def test_moment_collision_and_separate_maxima(self):
  d=self.data['generative-evaluation'];np.testing.assert_allclose(d['bars']['maxima']['values'],[1,.5,.5,1,1,1]);self.assertEqual(d['numbers'],dict(moment_distance=0,tv=1,fourth_gap=3))
 def test_synthetic_accuracy_retains_actual_seed_result(self):
  d=self.data['synthetic-data-generation'];np.testing.assert_allclose(d['bars']['utility']['values'],[.9,.74,.9,.9,.5]);self.assertAlmostEqual(d['bars']['shift']['values'][2],.3);self.assertEqual(d['numbers']['match_rate'],1);self.assertEqual(d['numbers']['synthetic_rows'],4096);self.assertEqual(d['numbers']['heldout_rows'],10000)
 def test_memorization_rank_is_not_probability(self):
  d=self.data['generative-memorization'];self.assertEqual(d['plots']['exposure']['x'],[0,16,63,64,256]);n=d['numbers'];self.assertEqual((n['rank63'],n['rank64']),(2,1));self.assertAlmostEqual(n['prob64'],65/2144);self.assertAlmostEqual(n['hit100'],1-(1-65/2144)**100);self.assertEqual((n['greedy'],n['mode']),(0,3));self.assertEqual(d['plots']['exposure']['series'][0]['values'][-2:],[6,6]);self.assertGreater(d['plots']['probability']['series'][0]['values'][-1],.1)
 def test_multihead_units_and_teacher_probability(self):
  d=self.data['multihead-attention'];alpha=1/(1+np.exp(-8/np.sqrt(2)));np.testing.assert_allclose(d['bars']['heads']['values'],[alpha,1-alpha,1-alpha,alpha]);np.testing.assert_allclose(10**np.array(d['plots']['learning']['series'][0]['values']),d['result']['training_half_mse']);self.assertAlmostEqual(d['bars']['errors']['values'][0],2*(alpha-.5)**2);self.assertAlmostEqual(d['bars']['errors']['values'][1],2*d['result']['training_half_mse'][-1]);self.assertEqual(d['numbers']['parameters'],64)
if __name__=='__main__':unittest.main(verbosity=2)
