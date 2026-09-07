"""Independent assignment certificates, hand calculations and model invariants."""
import unittest
from itertools import permutations
import numpy as np
from numpy.testing import assert_allclose
from pathlib import Path
import re

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'detr.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
globals().update({name:api[name] for name in ['minimum_assignment', 'softmax', 'sigmoid', 'layer_norm', 'sine_positions', 'attention', 'initialize', 'forward', 'corners', 'generalized_iou', 'matching_cost', 'set_loss']})


def brute_cost(c):
    rows,columns=c.shape
    return min(sum(c[i,j] for i,j in enumerate(p)) for p in permutations(range(columns),rows))


class AssignmentChecks(unittest.TestCase):
    def certificate(self,c):
        assigned,u,v=minimum_assignment(c)
        self.assertEqual(len(assigned),len(c))
        self.assertEqual(len(set(assigned)),len(c))
        self.assertTrue(((assigned >= 0) & (assigned < c.shape[1])).all())
        reduced=c-u[:,None]-v[None,:]
        self.assertTrue((reduced >= -1e-10).all())
        self.assertTrue((v <= 1e-10).all())
        assert_allclose(reduced[np.arange(len(c)),assigned],0,atol=1e-10,rtol=0)
        unused=sorted(set(range(c.shape[1]))-set(assigned))
        assert_allclose(v[unused],0,atol=1e-10,rtol=0)
        primal=c[np.arange(len(c)),assigned].sum()
        assert_allclose(primal,u.sum()+v.sum(),atol=1e-10,rtol=0)
        return float(primal)

    def test_documented_three_by_three_example(self):
        c=np.array([[4,1,3],[2,0,5],[3,2,2]],float)
        self.assertEqual(minimum_assignment(c)[0].tolist(),[1,0,2])
        self.assertEqual(self.certificate(c),5)

    def test_global_assignment_improves_greedy_choice(self):
        c=np.array([[1,2],[2,100]],float)
        self.assertEqual(minimum_assignment(c)[0].tolist(),[1,0])
        self.assertEqual(self.certificate(c),4)

    def test_probability_and_log_probability_choose_different_pairs(self):
        p=np.array([[.6,.35,.05],[.25,.05,.7]])
        assert_allclose(p.sum(axis=1),1)
        raw,log=-p[:,:2].T,-np.log(p[:,:2]).T
        self.assertEqual(minimum_assignment(raw)[0].tolist(),[0,1])
        self.assertEqual(minimum_assignment(log)[0].tolist(),[1,0])
        self.assertAlmostEqual(self.certificate(raw),-.65)
        self.assertAlmostEqual(self.certificate(log),-np.log(.25*.35))

    def test_small_rectangles_against_all_assignments(self):
        rng=np.random.default_rng(49)
        for rows in range(5):
            for columns in range(max(rows,1),7):
                for _ in range(3):
                    c=rng.integers(-9,10,size=(rows,columns)).astype(float)
                    self.assertEqual(self.certificate(c),brute_cost(c))

    def test_row_shifts_and_query_permutations_preserve_optimal_value(self):
        c=np.array([[3.,-1,6,8],[-4,2,1,5],[2,7,-3,0]])
        value=self.certificate(c)
        shifts=np.array([5,-8,2.])
        self.assertEqual(self.certificate(c+shifts[:,None]),value+shifts.sum())
        self.assertEqual(self.certificate(c[:,[2,0,3,1]]),value)

    def test_ties_empty_targets_and_rejected_inputs(self):
        self.assertEqual(minimum_assignment(np.zeros((3,5)))[0].tolist(),[0,1,2])
        self.assertEqual(self.certificate(np.zeros((3,5))),0)
        self.assertEqual(self.certificate(np.zeros((0,0))),0)
        self.assertEqual(self.certificate(np.zeros((0,4))),0)
        for c in [np.zeros((3,2)),[1,2],[[np.nan]],[[np.inf]]]:
            with self.assertRaises(ValueError):minimum_assignment(c)

    def test_larger_float_rectangle_has_matching_dual_certificate(self):
        c=np.random.default_rng(4).normal(size=(31,44))
        self.certificate(c)


class DetectorChecks(unittest.TestCase):
    def setUp(self):
        self.features=np.array([[1.,0,.2],[.3,.8,.1],[.1,.1,1.],[0,0,0]])
        self.mask=np.array([False,False,False,True])
        self.positions=sine_positions(self.mask.reshape(2,2))
        self.parameters=initialize()
        self.result=forward(self.features,self.positions,self.parameters,padding=self.mask)
        self.truth=np.array([[.25,.3,.2,.2],[.7,.65,.3,.25]])
        self.labels=np.array([0,1])

    def test_positions_axis_order_and_normalization(self):
        p=sine_positions(np.zeros((2,3),dtype=bool),4).reshape(2,3,4)
        y=2*np.pi/(2+1e-6);x=2*np.pi/(3+1e-6)
        assert_allclose(p[0,0],[np.sin(y),np.cos(y),np.sin(x),np.cos(x)])
        assert_allclose(p[0,0,:2],p[0,2,:2])
        assert_allclose(p[0,0,2:],p[1,0,2:])
        # A padded last pixel must not count towards the valid coordinate extent.
        last_y=2*np.pi/(1+1e-6)
        assert_allclose(self.positions[1,:2],[np.sin(last_y),np.cos(last_y)])
        for mask,width in [(np.zeros((2,2)),4),(np.zeros((0,2),bool),4),(np.zeros((2,2),bool),6)]:
            with self.assertRaises(ValueError):sine_positions(mask,width)

    def test_identity_attention_hand_average_and_mask(self):
        identity=[np.eye(2)]*4
        q=np.array([[1.,0]])
        k=np.array([[1.,0],[0,1]])
        v=np.array([[2.,3],[8,9]])
        out,p=attention(q,k,v,identity,heads=1)
        first=np.exp(1/np.sqrt(2))/(np.exp(1/np.sqrt(2))+1)
        assert_allclose(out,[[first*2+(1-first)*8,first*3+(1-first)*9]])
        assert_allclose(p,[[[first,1-first]]])
        out,p=attention(q,k,v,identity,heads=1,padding=np.array([False,True]))
        assert_allclose(out,[[2.,3]])
        assert_allclose(p,[[[1.,0]]])

    def test_multihead_attention_against_scalar_loops(self):
        rng=np.random.default_rng(81)
        q,k,v=[rng.normal(size=shape) for shape in [(3,4),(5,4),(5,4)]]
        matrices=[rng.normal(size=(4,4)) for _ in range(4)]
        out,_=attention(q,k,v,matrices,heads=2)
        projected=[a @ w for a,w in zip([q,k,v],matrices)]
        expected=np.zeros((3,4))
        for i in range(3):
            for h in range(2):
                indices=range(2*h,2*h+2)
                scores=[sum(projected[0][i,d]*projected[1][j,d] for d in indices)/np.sqrt(2) for j in range(5)]
                weights=np.exp(np.array(scores)-max(scores));weights/=sum(weights)
                for d in indices:expected[i,d]=sum(weights[j]*projected[2][j,d] for j in range(5))
        assert_allclose(out,expected @ matrices[3],atol=1e-12)

    def test_layer_norm_and_stable_sigmoid(self):
        assert_allclose(layer_norm([[1.,3.]]),[[-1/np.sqrt(1+1e-5),1/np.sqrt(1+1e-5)]])
        assert_allclose(layer_norm([[7.,7.]]),[[0.,0.]])
        with np.errstate(over='raise',invalid='raise'):
            assert_allclose(sigmoid([-1000,0,1000]),[0,.5,1])

    def test_forward_shapes_masks_and_query_equivariance(self):
        out=self.result
        self.assertEqual(out['logits'].shape,(4,3));self.assertEqual(out['boxes'].shape,(4,4))
        self.assertTrue(((out['boxes'] > 0)&(out['boxes'] < 1)).all())
        for key in ['encoder_attention','cross_attention']:
            assert_allclose(out[key].sum(axis=-1),1)
            assert_allclose(out[key][...,3],0)
        permutation=[2,0,3,1]
        permuted=forward(self.features,self.positions,self.parameters,padding=self.mask,
                         query_positions=self.parameters['queries'][permutation])
        for key in ['boxes','logits','hidden']:
            assert_allclose(permuted[key],out[key][permutation],atol=1e-12)

    def test_memory_permutation_and_masked_content_invariance(self):
        permutation=[3,1,0,2]
        permuted=forward(self.features[permutation],self.positions[permutation],self.parameters,padding=self.mask[permutation])
        changed_features=self.features.copy();changed_features[3]=[50,-20,100]
        changed_positions=self.positions.copy();changed_positions[3]=np.arange(8)*13
        changed=forward(changed_features,changed_positions,self.parameters,padding=self.mask)
        for key in ['boxes','logits']:
            assert_allclose(permuted[key],self.result[key],atol=1e-12)
            assert_allclose(changed[key],self.result[key],atol=1e-12)

    def test_zero_content_and_identical_queries_do_not_enforce_distinct_boxes(self):
        zero=[np.eye(8)]*4
        decoded,_=attention(self.parameters['queries'],self.parameters['queries'],np.zeros((4,8)),zero)
        assert_allclose(decoded,0)
        result=forward(self.features,self.positions,self.parameters,padding=self.mask,
                       query_positions=np.tile(self.parameters['queries'][0],(4,1)))
        assert_allclose(result['boxes'],np.tile(result['boxes'][0],(4,1)))

    def test_geometry_literal_giou_and_disjoint_slope(self):
        assert_allclose(corners([[.5,.5,.4,.2]]),[[.3,.4,.7,.6]])
        a=np.array([[0.,0,1,1]])
        b=np.array([[2.,0,3,1]])
        assert_allclose(generalized_iou(a,a),[[1.]])
        assert_allclose(generalized_iou(a,b),[[-1/3]])
        assert_allclose(generalized_iou(7*a+3,7*b+3),[[-1/3]])
        assert_allclose(generalized_iou(b,a),generalized_iou(a,b).T)
        def loss(t):return 1-generalized_iou(a,[[t,0,t+1,1]])[0,0]
        eps=1e-5
        self.assertAlmostEqual((loss(2+eps)-loss(2-eps))/(2*eps),2/9,places=9)
        self.assertEqual(generalized_iou(np.empty((0,4)),a).shape,(0,1))

    def test_matching_cost_uses_probability_and_actual_geometry(self):
        p=np.array([[.6,.35,.05],[.25,.05,.7]])
        boxes=np.tile([.5,.5,.2,.2],(2,1))
        costs=matching_cost(np.log(p),boxes,boxes,[0,1])
        assert_allclose(costs,-p[:,:2].T-2)
        self.assertEqual(minimum_assignment(costs)[0].tolist(),[0,1])
        # Disjoint equal-size squares: L1 center distance .4 and GIoU -1/3.
        costs=matching_cost(np.zeros((1,2)),[[.7,.5,.2,.2]],[[.3,.5,.2,.2]],[0])
        assert_allclose(costs,[[-.5+5*.4+2/3]])

    def test_weighted_ce_denominator_and_empty_targets(self):
        p=np.array([[.8,.2],[.4,.6],[.3,.7]])
        boxes=np.tile([.5,.5,.2,.2],(3,1))
        value,parts,_,_=set_loss(np.log(p),boxes,boxes[:1],[0],assignment=np.array([0]))
        expected=-(np.log(.8)+.1*np.log(.6)+.1*np.log(.7))/1.2
        self.assertAlmostEqual(value,expected)
        assert_allclose([parts['L1'],parts['GIoU']],[0,0])
        for eos in [.01,.1,1,4]:
            value,parts,selected,gradient=set_loss(np.zeros((3,2)),boxes,np.empty((0,4)),[],eos=eos)
            self.assertAlmostEqual(value,np.log(2))
            self.assertEqual(len(selected),0)
            assert_allclose([parts['L1'],parts['GIoU']],[0,0])
            assert_allclose(gradient,np.tile([1/6,-1/6],(3,1)))

    def test_class_logit_gradient_finite_differences_and_step(self):
        z=self.result['logits'];boxes=self.result['boxes']
        value,_,selected,gradient=set_loss(z,boxes,self.truth,self.labels)
        eps=1e-5
        for index in np.ndindex(z.shape):
            plus=z.copy();minus=z.copy();plus[index]+=eps;minus[index]-=eps
            a=set_loss(plus,boxes,self.truth,self.labels,assignment=selected)[0]
            b=set_loss(minus,boxes,self.truth,self.labels,assignment=selected)[0]
            self.assertAlmostEqual(gradient[index],(a-b)/(2*eps),places=8)
        updated=set_loss(z-.2*gradient,boxes,self.truth,self.labels,assignment=selected)[0]
        self.assertLess(updated,value)
        assert_allclose(gradient.sum(axis=1),0,atol=1e-15)
        huge=set_loss(np.array([[1000.,-1000]]),[[.5,.5,.2,.2]],np.empty((0,4)),[])[0]
        self.assertEqual(huge,2000)

    def test_set_loss_permutation_invariance(self):
        z=self.result['logits'];boxes=self.result['boxes']
        value=set_loss(z,boxes,self.truth,self.labels)[0]
        permutation=[2,3,0,1]
        self.assertAlmostEqual(set_loss(z[permutation],boxes[permutation],self.truth,self.labels)[0],value)
        self.assertAlmostEqual(set_loss(z,boxes,self.truth[::-1],self.labels[::-1])[0],value)

    def test_invalid_geometry_targets_and_assignments(self):
        for b in [[[0,0,0,1]],[[0,0,1,0]],[[0,0,np.inf,1]]]:
            with self.assertRaises(ValueError):generalized_iou(b,[[0,0,1,1]])
        z=self.result['logits'];boxes=self.result['boxes']
        for labels in [[0,2],[0,-1],[0.,1.],[0]]:
            with self.assertRaises(ValueError):set_loss(z,boxes,self.truth,labels)
        for assignment in [[1,1],[-1,0],[4,0],[0.,1.]]:
            with self.assertRaises(ValueError):set_loss(z,boxes,self.truth,self.labels,assignment=assignment)
        for weights in [(0,0,0),(-1,5,2),(1,2),(1,np.inf,2)]:
            with self.assertRaises(ValueError):set_loss(z,boxes,self.truth,self.labels,weights=weights)
        with self.assertRaises(ValueError):set_loss(z[:1],boxes[:1],self.truth,self.labels)
        with self.assertRaises(ValueError):set_loss(z,boxes,self.truth,self.labels,eos=0)
        with self.assertRaises(ValueError):set_loss(z,boxes*3,self.truth,self.labels)

    def test_reject_invalid_attention_shapes_masks_and_heads(self):
        q=np.ones((2,4));matrices=[np.eye(4)]*4
        for mask in [np.ones(2,bool),np.array([0,1]),np.zeros(3,bool)]:
            with self.assertRaises(ValueError):attention(q,q,q,matrices,padding=mask)
        with self.assertRaises(ValueError):attention(q,q,q,matrices,heads=3)
        with self.assertRaises(ValueError):attention(q,q[:0],q[:0],matrices)
        with self.assertRaises(ValueError):forward(self.features,self.positions,self.parameters,padding=np.ones(4,bool))


class BilingualChecks(unittest.TestCase):
    def test_equations_code_citations_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$',r'https://[^)\s]+']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),9)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)

if __name__ == '__main__':
    unittest.main()
