"""012f figure semantics and exact actual-MDX numeric geometry."""
from pathlib import Path
import importlib.util,unittest
import numpy as np
from computed_figure_checks import ComputedFigureChecks,NS
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('multimodal_figures',ROOT/'scripts/render-multimodal-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class MultimodalFigureChecks(ComputedFigureChecks,unittest.TestCase):
 renderer=f
 def test_clip_loss_curve_and_duplicate_floor(self):
  d=self.data['clip'];line=d['plots']['training'];np.testing.assert_allclose(10**np.array(line['series'][0]['values']),d['result']['training_loss']);self.assertAlmostEqual(d['numbers']['duplicates'],np.log(2));self.assertEqual(d['numbers']['heldout'],1)
 def test_clip_candidate_probabilities_independent_softmax(self):
  d=self.data['clip'];r=d['plots']['candidates'];np.testing.assert_array_equal(r['x'],[1,2,3])
  for line,scale in zip(r['series'],[2,20]):
   a=np.exp(scale*(np.array([1,.8,0])-1));np.testing.assert_allclose(line['values'],a/a.sum());self.assertEqual(np.argmax(line['values']),0)
 def test_fusion_interaction_and_covariance_counterexamples(self):
  d=self.data['multimodal-fusion'];np.testing.assert_allclose(d['bars']['interaction']['values'],[1,0,1,4],atol=1e-15);v=d['bars']['covariance']['values'];np.testing.assert_allclose(v,[1,.8**2+.2**2*4+2*.8*.2*.8,(4-.8**2)/(5-1.6)]);self.assertGreater(v[1],v[0]);self.assertLess(v[2],v[0])
 def test_visual_binding_and_information_bound(self):
  d=self.data['vision-language-models'];r=d['plots']['attention'];a=1/(1+np.exp(-4));np.testing.assert_allclose(r['series'][0]['values'],[a,1-a]);np.testing.assert_allclose(r['series'][1]['values'],[1-a,a]);np.testing.assert_allclose(d['bars']['grounding']['values'],[1,.5,.5+.5*.5]);self.assertAlmostEqual(d['numbers']['blind_loss'],np.log(2))
 def test_all_image_pixels_and_mobile_desktop_geometry(self):
  d=self.data['text-to-image'];images=np.array(d['grids']['images']['values']);self.assertEqual(images.shape,(8,4,4));self.assertEqual(len(np.unique(images.reshape(8,16),axis=0)),8)
  for k in range(8):
   expected=np.zeros((4,4));expected[k%4,:]=1
   if k>=4:expected=expected.T
   np.testing.assert_array_equal(images[k],expected)
  for (topic,lang,mobile),svg in self.trees.items():
   if topic!='text-to-image':continue
   cells=svg.findall('.//s:rect[@data-image]',NS);self.assertEqual(len(cells),128);seen=set();cols=2 if mobile else 4;gap=((360 if mobile else 640)-40-cols*72)/(cols-1)
   origins={}
   for cell in cells:
    a=cell.attrib;k,i,j=[int(a[x]) for x in ['data-image','data-row','data-column']];seen.add((k,i,j));value=int(a['data-value']);self.assertEqual(value,images[k,i,j]);self.assertEqual(a['fill'],f.BLUE if value else '#ffffff');self.assertEqual(float(a['width']),18);self.assertEqual(float(a['height']),18)
    self.assertAlmostEqual(float(a['x']),20+(k%cols)*(72+gap)+18*j);origins.setdefault(k,float(a['y'])-18*i)
    self.assertAlmostEqual(float(a['y'])-18*i,origins[k]);self.assertLessEqual(float(a['x'])+18,float(svg.attrib['viewBox'].split()[2]))
   self.assertEqual(len(seen),128)
   for k in range(8):self.assertAlmostEqual(origins[k]-origins[0],(k//cols)*112)
 def test_pixel_independence_and_selection_budget(self):
  d=self.data['text-to-image'];np.testing.assert_allclose(d['bars']['validity']['values'],[1,4*.25**4*.75**12]);r=d['plots']['budget'];np.testing.assert_allclose(r['series'][0]['values'],1-2.**(-np.array(r['x'])));self.assertAlmostEqual(d['numbers']['unconditional_nll']-d['numbers']['conditional_nll'],np.log(2))
 def test_editing_moments_axes_and_solver_error(self):
  d=self.data['image-editing-models'];r=d['plots']['guide'];s=10**np.array(r['x'])-1;np.testing.assert_allclose(s,[0,.01,.1,1,10],atol=1e-14);np.testing.assert_allclose(r['series'][0]['values'],.5+.25/(.25+s));self.assertAlmostEqual(d['numbers']['change'],.88)
  p=d['plots']['solver'];np.testing.assert_allclose(2**np.array(p['x']),[1,8,64,512]);np.testing.assert_allclose(10**np.array(p['series'][0]['values']),[d['result']['em_errors'][str(k)] for k in [1,8,64,512]]);self.assertTrue(d['result']['noise_variances']['0']['kl_infinite']);self.assertIsNone(d['result']['noise_variances']['0']['kl_to_prior'])
 def test_control_gradient_gates_and_cancellation(self):
  d=self.data['controlnet'];v=d['bars']['initial-gradient']['values'];self.assertEqual(v[:2],[0,0]);self.assertGreater(v[2],.1);self.assertGreater(d['numbers']['next_condition'],.001);self.assertAlmostEqual(d['numbers']['cancel_loss'],.18);self.assertLess(d['numbers']['cancel_gradient'],1e-15);self.assertGreater(d['numbers']['zero_hint_change'],.6)
  p=d['plots']['training'];np.testing.assert_allclose(10**np.array(p['series'][0]['values']),d['result']['training_half_mse']);self.assertTrue(np.all(np.diff(p['series'][0]['values'])<0))
if __name__=='__main__':unittest.main(verbosity=2)
