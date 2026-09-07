"""Hand geometry, finite differences, assignment boundaries and complete small-head updates."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
from pathlib import Path
import re

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'ssd.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
globals().update({name:api[name] for name in ['default_grid','iou_matrix','match','encode','decode','prepare','objective','conv3x3','conv_parameter_gradient']})


def separate_priors(count):
    x = np.arange(count,dtype=float)*2
    return np.c_[x,np.zeros(count),x+1,np.ones(count)]


def differences(function, values, epsilon=1e-6):
    gradient = np.empty_like(values)
    for index in np.ndindex(values.shape):
        plus,minus = values.copy(),values.copy()
        plus[index] += epsilon
        minus[index] -= epsilon
        gradient[index] = (function(plus)-function(minus))/(2*epsilon)
    return gradient


class SSDChecks(unittest.TestCase):
    def test_default_centers_scales_aspect_ratios_and_order(self):
        simple = default_grid(2,.2,.8,())
        self.assertEqual(simple.shape,(8,4))
        assert_allclose(simple[:2],[[.15,.15,.35,.35],[.05,.05,.45,.45]])
        assert_allclose((simple[2,:2]+simple[2,2:])/2,[.75,.25])
        expanded = default_grid(1,.2,.8,(2.,3.))
        size = expanded[:,2:]-expanded[:,:2]
        assert_allclose(size[2:4,0]/size[2:4,1],[2,.5])
        assert_allclose(size[4:6,0]/size[4:6,1],[3,1/3])
        assert_allclose(np.prod(size[2:],axis=1),.04)

    def test_fixed_ssd300_configuration_counts_and_steps(self):
        sides = [38,19,10,5,3,1]
        steps = [8,16,32,64,100,300]
        minimum = [30,60,111,162,213,264]
        maximum = [60,111,162,213,264,315]
        ratios = [(2.,),(2.,3.),(2.,3.),(2.,3.),(2.,),(2.,)]
        maps = [default_grid(s,lo/300,hi/300,r,st/300)
                for s,lo,hi,r,st in zip(sides,minimum,maximum,ratios,steps)]
        self.assertEqual([len(a) for a in maps],[5776,2166,600,150,36,4])
        self.assertEqual(sum(map(len,maps)),8732)
        first,last = maps[0][0],maps[0][-4]
        assert_allclose((first[:2]+first[2:])/2,[4/300,4/300])
        assert_allclose((last[:2]+last[2:])/2,[1,1])
        self.assertLess(first[0],0)  # The selected configuration does not clip.
        self.assertGreater(last[2],1)
        self.assertEqual(8732*(21+4),218300)

    def test_box_encoding_literal_and_roundtrip(self):
        d = np.array([[.1,.1,.3,.5]])
        g = np.array([[.1,.4,.5,.6]])
        result = encode(d,g)
        assert_allclose(result,[[5,5,np.log(2)/.2,np.log(.5)/.2]])
        assert_allclose(decode(d,result),g)
        rng = np.random.default_rng(2)
        start = rng.uniform(-2,2,(20,2))
        priors = np.c_[start,start+rng.uniform(.1,2,(20,2))]
        start2 = rng.uniform(-2,2,(20,2))
        truth = np.c_[start2,start2+rng.uniform(.1,2,(20,2))]
        assert_allclose(decode(priors,encode(priors,truth)),truth,atol=1e-14)
        assert_allclose(encode(3*priors+4,3*truth+4),encode(priors,truth),atol=1e-12)

    def test_iou_literal_contact_and_empty_targets(self):
        a = np.array([[0,0,2,1],[0,0,1,1]],float)
        b = np.array([[1,0,3,1]],float)
        assert_allclose(iou_matrix(a,b),[[1/3],[0]])
        self.assertEqual(iou_matrix(a,np.empty((0,4))).shape,(2,0))
        assert_allclose(iou_matrix(a*5+9,b*5+9),iou_matrix(a,b))

    def test_greedy_collision_does_not_guarantee_target_coverage(self):
        d = np.array([[.5,0,2.5,1],[0,0,1,1]],float)
        g = np.array([[0,0,2,1],[1,0,3,1]],float)
        assert_allclose(iou_matrix(d,g),[[.6,.6],[.5,0]])
        assigned,_ = match(d,g)
        self.assertEqual(assigned.tolist(),[0,0])
        # Both GTs can be covered by a different one-to-one assignment.
        self.assertGreater(iou_matrix(d,g)[0,1],0)
        self.assertGreater(iou_matrix(d,g)[1,0],0)

    def test_bipartite_positive_below_threshold_and_zero_exclusion(self):
        d = np.array([[0,0,1,1],[5,5,6,6]],float)
        g = np.array([[0,0,2,2]],float)
        self.assertEqual(match(d,g)[0].tolist(),[0,-1])  # IoU .25 is the best pair.
        self.assertEqual(match(d,np.array([[9,9,10,10.]]))[0].tolist(),[-1,-1])
        tiny = np.array([[0,0,1e-4,1e-4]])
        self.assertEqual(match(d,tiny)[0].tolist(),[-1,-1])  # IoU below sparse cutoff.

    def test_hard_negative_loss_order_and_stable_ties(self):
        d = separate_priors(6)
        background = np.array([.4,.8,.2,.5,.1,.9])
        logits = np.log(np.c_[background,1-background])
        plan = prepare(d,d[[0]],[1],logits)
        self.assertEqual(plan['positive'].tolist(),[0])
        self.assertEqual(plan['negative'].tolist(),[4,2,3])
        tied = prepare(d,d[[0]],[1],np.zeros((6,2)))
        self.assertEqual(tied['negative'].tolist(),[1,2,3])

    def test_negative_budget_counts_matched_priors_not_objects(self):
        d = np.concatenate([separate_priors(1),separate_priors(8)])
        plan = prepare(d,d[[0]],[1],np.zeros((9,2)))
        self.assertEqual(plan['positive'].tolist(),[0,1])
        self.assertEqual(len(plan['negative']),6)

    def test_hand_smooth_l1_cross_entropy_and_gradients(self):
        d = separate_priors(4)
        logits = np.zeros((4,3))
        plan = prepare(d,d[[0]],[1],logits)
        offsets = np.zeros((4,4));offsets[0,0]=.5
        value,parts,dl,dz = objective(offsets,logits,plan)
        self.assertAlmostEqual(parts['classification'],4*np.log(3))
        self.assertAlmostEqual(parts['localization'],.125)
        self.assertAlmostEqual(value,4*np.log(3)+.125)
        assert_allclose(dl[0],[.5,0,0,0])
        assert_allclose(dl[1:],0)
        assert_allclose(dz[0],[1/3,-2/3,1/3])
        assert_allclose(dz[1:],[[-2/3,1/3,1/3]]*3)

    def test_all_output_gradients_with_frozen_negative_selection(self):
        rng = np.random.default_rng(81)
        d = separate_priors(6)
        logits = rng.normal(size=(6,3))
        offsets = rng.uniform(-1.5,1.5,(6,4))
        plan = prepare(d,d[[0]],[2],logits)
        _,_,dl,dz = objective(offsets,logits,plan)
        assert_allclose(dl,differences(lambda x:objective(x,logits,plan)[0],offsets),atol=2e-8)
        assert_allclose(dz,differences(lambda x:objective(offsets,x,plan)[0],logits),atol=2e-8)
        untouched = sorted(set(range(6))-set(plan['positive'])-set(plan['negative']))
        assert_allclose(dz[untouched],0)

    def test_no_positive_zero_loss_and_tiny_localization_term(self):
        d = separate_priors(2);z=np.zeros((2,2));l=np.zeros((2,4))
        plan = prepare(d,np.empty((0,4)),[],z)
        self.assertEqual(len(plan['negative']),0)
        value,_,dl,dz = objective(l,z,plan)
        self.assertEqual(value,0);assert_allclose(dl,0);assert_allclose(dz,0)
        plan = prepare(d,d[[0]],[1],z,neg_ratio=0)
        l[0,0]=1e-20
        self.assertAlmostEqual(objective(l,z,plan)[1]['localization']/5e-41,1)

    def test_convolution_literal_and_parameter_gradients(self):
        x = np.arange(1.,5).reshape(2,2,1)
        assert_allclose(conv3x3(x,np.ones((3,3,1,1)),[0]),10)
        rng=np.random.default_rng(23)
        x=rng.normal(size=(2,3,2));w=rng.normal(size=(3,3,2,3));b=rng.normal(size=3)
        dy=rng.normal(size=(2,3,3))
        dw,db=conv_parameter_gradient(x,dy)
        assert_allclose(dw,differences(lambda value:np.sum(conv3x3(x,value,b)*dy),w),atol=2e-8)
        assert_allclose(db,differences(lambda value:np.sum(conv3x3(x,w,value)*dy),b),atol=2e-8)

    def test_small_convolution_head_training_step(self):
        rng=np.random.default_rng(7)
        x=rng.normal(size=(2,2,1));w=rng.normal(0,.02,(3,3,1,14));b=np.zeros(14)
        d=default_grid(2,.2,.8,())
        def outputs(weight,bias):
            raw=conv3x3(x,weight,bias).reshape(-1,7)
            return raw[:,:4],raw[:,4:]
        l,z=outputs(w,b);plan=prepare(d,d[[0]],[1],z)
        loss,_,dl,dz=objective(l,z,plan)
        dy=np.c_[dl,dz].reshape(2,2,14)
        dw,db=conv_parameter_gradient(x,dy)
        after=objective(*outputs(w-.01*dw,b-.01*db),plan)[0]
        self.assertLess(after,loss)

    def test_invalid_shapes_classes_scales_and_nonfinite_values(self):
        for args in [(0,.2,.8), (True,.2,.8), (2,.8,.2), (2,np.nan,.8)]:
            with self.assertRaises(ValueError): default_grid(*args)
        for ratios in [(1,),(-2,),(2,2),(np.inf,)]:
            with self.assertRaises(ValueError): default_grid(2,.2,.8,ratios)
        d=separate_priors(2);z=np.zeros((2,2))
        for classes in [[0],[2],[1.2],[True],[]]:
            with self.assertRaises(ValueError): prepare(d,d[[0]],classes,z)
        with self.assertRaises(ValueError): prepare(d,d[[0]],[1],z,neg_ratio=True)
        with self.assertRaises(ValueError): encode(d,d,variance=[0,1,1,1])
        with self.assertRaises(ValueError): decode(d,np.full((2,4),np.inf))
        with self.assertRaises(ValueError): conv3x3(np.zeros((2,2,1)),np.zeros((3,3,2,1)),[0])
        with self.assertRaises(ValueError): objective(np.zeros((2,4)),z,prepare(d,d[[0]],[1],z),alpha=-1)


    def test_bilingual_equations_code_citations_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        self.assertEqual(sorted(re.findall(r'https://[^)\s]+',en)),sorted(re.findall(r'https://[^)\s]+',zh)))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),6)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)

if __name__ == '__main__':
    unittest.main()
