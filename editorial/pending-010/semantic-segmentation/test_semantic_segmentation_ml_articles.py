"""Independent spatial, gradient and evaluation checks for the teaching model."""
import unittest
import numpy as np
from numpy.testing import assert_allclose
from pathlib import Path
import re,json

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'semantic-segmentation.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
globals().update({name:api[name] for name in ['initialize', 'forward', 'pixel_loss', 'backward', 'confusion', 'metrics', 'scene']})


class SegmentationChecks(unittest.TestCase):
    def test_dense_forward_matches_individual_patches(self):
        rng=np.random.default_rng(17);image=rng.normal(size=(4,5,2));p=initialize(2,3,2)
        actual,_=forward(image,p);expected=np.empty_like(actual)
        for y in range(4):
            for x in range(5):
                hidden=p['bias'].copy()
                for dy in range(-1,2):
                    for dx in range(-1,2):
                        if 0 <= y+dy < 4 and 0 <= x+dx < 5:
                            for c in range(2):
                                for f in range(3):hidden[f]+=image[y+dy,x+dx,c]*p['kernel'][dy+1,dx+1,c,f]
                for k in range(2):
                    expected[y,x,k]=p['head_bias'][k]+sum(max(v,0)*p['head'][f,k] for f,v in enumerate(hidden))
        assert_allclose(actual,expected,atol=1e-12)

    def test_kernel_orientation_and_receptive_field(self):
        p=initialize(1,1,2);p['kernel'].fill(0);p['kernel'][0,2,0,0]=2;p['bias'].fill(0)
        p['head'][:]=[[1.,-1.]];p['head_bias'].fill(0)
        image=np.zeros((5,5,1));image[1,3,0]=4
        logits,_=forward(image,p)
        expected=np.zeros((5,5,2));expected[2,2]=[8,-8]
        assert_allclose(logits,expected)

    def test_weighted_ce_hand_value_and_common_weight_scaling(self):
        probs=np.array([[[.8,.2],[.4,.6],[.1,.9]]]);labels=np.array([[0,1,255]])
        loss,gradient,count=pixel_loss(np.log(probs),labels,[1,3])
        self.assertAlmostEqual(loss,-(np.log(.8)+3*np.log(.6))/4)
        self.assertEqual(count,2)
        assert_allclose(gradient,[[[-.05,.05],[.3,-.3],[0,0]]],atol=1e-15)
        scaled=pixel_loss(np.log(probs),labels,[7,21])
        assert_allclose(scaled[0],loss);assert_allclose(scaled[1],gradient)

    def test_all_ignored_and_ignored_logit_changes(self):
        p=initialize();image=np.ones((3,4,1));z,cache=forward(image,p)
        loss,dz,count=pixel_loss(z,np.full((3,4),255,dtype=int))
        self.assertEqual((loss,count),(0.,0));assert_allclose(dz,0)
        gradients,dx=backward(cache,p,dz)
        for values in [*gradients.values(),dx]:assert_allclose(values,0)
        labels=np.zeros((3,4),int);labels[0]=255
        original=pixel_loss(z,labels);changed=z.copy();changed[0]=1000
        updated=pixel_loss(changed,labels)
        self.assertEqual(original[0],updated[0]);assert_allclose(original[1],updated[1])

    def test_ignored_input_can_influence_valid_neighbor(self):
        p=initialize(1,1,2);p['kernel'].fill(.1);p['bias'].fill(1);p['head'][:]=[[1,-1]]
        image=np.ones((3,3,1));labels=np.full((3,3),255,dtype=int);labels[1,1]=1
        z,cache=forward(image,p);_,dz,_=pixel_loss(z,labels);_,dx=backward(cache,p,dz)
        assert_allclose(dz[0,0],0)
        self.assertGreater(abs(dx[0,0,0]),.01)
        eps=1e-5;plus=image.copy();minus=image.copy();plus[0,0,0]+=eps;minus[0,0,0]-=eps
        derivative=(pixel_loss(forward(plus,p)[0],labels)[0]-pixel_loss(forward(minus,p)[0],labels)[0])/(2*eps)
        self.assertAlmostEqual(dx[0,0,0],derivative,places=9)

    def test_all_parameters_and_inputs_by_finite_differences(self):
        rng=np.random.default_rng(12);image=rng.normal(0,.1,(2,3,1));p=initialize(1,2,3);p['bias'][:]=1.3
        labels=np.array([[0,1,255],[2,1,0]])
        z,cache=forward(image,p);self.assertGreater(cache[1].min(),.5)
        _,dz,_=pixel_loss(z,labels,[1,2,3]);grads,dx=backward(cache,p,dz)
        def objective():return pixel_loss(forward(image,p)[0],labels,[1,2,3])[0]
        eps=1e-5
        for name in p:
            for index in np.ndindex(p[name].shape):
                original=p[name][index];p[name][index]=original+eps;plus=objective()
                p[name][index]=original-eps;minus=objective();p[name][index]=original
                self.assertAlmostEqual(grads[name][index],(plus-minus)/(2*eps),places=8)
        for index in np.ndindex(image.shape):
            original=image[index];image[index]=original+eps;plus=objective()
            image[index]=original-eps;minus=objective();image[index]=original
            self.assertAlmostEqual(dx[index],(plus-minus)/(2*eps),places=8)

    def test_logit_finite_differences_and_large_logits(self):
        rng=np.random.default_rng(51);z=rng.normal(size=(2,2,3));labels=np.array([[0,255],[2,1]])
        value,gradient,_=pixel_loss(z,labels,[1,2,4]);eps=1e-5
        for index in np.ndindex(z.shape):
            plus=z.copy();minus=z.copy();plus[index]+=eps;minus[index]-=eps
            derivative=(pixel_loss(plus,labels,[1,2,4])[0]-pixel_loss(minus,labels,[1,2,4])[0])/(2*eps)
            self.assertAlmostEqual(gradient[index],derivative,places=8)
        self.assertLess(pixel_loss(z-.1*gradient,labels,[1,2,4])[0],value)
        assert_allclose(gradient.sum(axis=-1),0,atol=1e-15)
        self.assertEqual(pixel_loss(np.array([[[1000.,-1000.]]]),np.array([[1]]))[0],2000)

    def test_complete_weight_step_and_different_image_sizes(self):
        image,labels=scene(11,3,3);p=initialize()
        initial=pixel_loss(forward(image,p)[0],labels,[1,3])[0]
        old={name:value.copy() for name,value in p.items()}
        for _ in range(120):
            z,cache=forward(image,p);_,dz,_=pixel_loss(z,labels,[1,3]);grad,_=backward(cache,p,dz)
            for name in p:p[name]-=.15*grad[name]
        final=pixel_loss(forward(image,p)[0],labels,[1,3])[0]
        self.assertLess(final,initial/3)
        self.assertTrue(all(not np.array_equal(old[k],p[k]) for k in p))
        test_image,test_labels=scene(29,4,2)
        predicted=forward(test_image,p)[0].argmax(-1)
        threshold=(test_image[...,0]>.5).astype(int)
        evidence=json.loads((Path(__file__).resolve().parents[1]/'public/examples/vision/semantic-segmentation/data.json').read_text())
        self.assertEqual(confusion(test_labels,predicted,2).tolist(),evidence['modelConfusion'])
        self.assertEqual(confusion(test_labels,threshold,2).tolist(),evidence['thresholdConfusion'])
        self.assertGreater(metrics(confusion(test_labels,threshold,2))['mean_iou'],metrics(confusion(test_labels,predicted,2))['mean_iou'])
        for shape in [(1,1,1),(3,7,1),(12,4,1)]:
            self.assertEqual(forward(np.zeros(shape),p)[0].shape,(*shape[:2],2))

    def test_confusion_counts_against_loops_and_unsigned_labels(self):
        rng=np.random.default_rng(74);truth=rng.integers(0,4,(6,7));pred=rng.integers(0,4,(6,7));truth[0]=255
        expected=np.zeros((4,4),int)
        for a,b in zip(truth.flat,pred.flat):
            if a != 255:expected[a,b]+=1
        assert_allclose(confusion(truth,pred,4),expected)
        assert_allclose(confusion(truth.astype('uint64'),pred.astype('uint64'),4),expected)
        assert_allclose(confusion(np.full((1,2),255,dtype=int),np.zeros((1,2),int),4),0)

    def test_hand_metrics_and_class_imbalance(self):
        result=metrics([[99,0],[1,0]])
        self.assertEqual(result['accuracy'],.99);self.assertEqual(result['mean_iou'],.495)
        assert_allclose(result['class_iou'],[.99,0])
        result=metrics([[3,1],[2,4]])
        assert_allclose(result['class_iou'],[3/6,4/7]);self.assertAlmostEqual(result['accuracy'],.7)

    def test_dataset_aggregation_is_not_average_image_iou(self):
        a=np.array([[50,0],[0,50]]);b=np.array([[0,0],[2,0]])
        self.assertEqual((metrics(a)['mean_iou']+metrics(b)['mean_iou'])/2,.5)
        self.assertAlmostEqual(metrics(a+b)['mean_iou'],25/26)
        assert_allclose(confusion(np.array([0,1,1]),np.array([0,1,0]),2),np.array([[1,0],[1,1]]))

    def test_absent_classes_false_positives_and_empty_data(self):
        absent=metrics([[2,0,0],[0,2,0],[0,0,0]])
        self.assertEqual(absent['class_iou'],[1.,1.,None]);self.assertEqual(absent['mean_iou'],1)
        false_positive=metrics([[2,0,1],[0,2,0],[0,0,0]])
        self.assertEqual(false_positive['class_iou'][2],0);self.assertAlmostEqual(false_positive['mean_iou'],5/9)
        self.assertEqual(metrics([[0,0],[0,0]]),{'accuracy':None,'class_iou':[None,None],'mean_iou':None})

    def test_rejected_loss_and_model_inputs(self):
        z=np.zeros((2,2,2));labels=np.zeros((2,2),int)
        for y in [labels.astype(float),np.array([[0,2],[0,0]]),np.array([[-1,0],[0,0]]),labels[:1]]:
            with self.assertRaises(ValueError):pixel_loss(z,y)
        for weights in [[1,0],[-1,1],[1,np.inf],[1]]:
            with self.assertRaises(ValueError):pixel_loss(z,labels,weights)
        with self.assertRaises(ValueError):pixel_loss(z,labels,ignore=0)
        with self.assertRaises(ValueError):pixel_loss(z+np.nan,labels)
        for x in [np.zeros((0,2,1)),np.zeros((2,2)),np.full((2,2,1),np.inf)]:
            with self.assertRaises(ValueError):forward(x,initialize())
        p=initialize();p['head']=np.zeros((5,2))
        with self.assertRaises(ValueError):forward(np.zeros((2,2,1)),p)

    def test_rejected_metric_inputs(self):
        for h in [[[1,2,3]],[[1,-1],[0,2]],[[1,.5],[0,2]],[[np.inf]],[]]:
            with self.assertRaises(ValueError):metrics(h)
        for truth,pred in [(np.array([0]),np.array([2])),(np.array([-1]),np.array([0])),
                           (np.array([255]),np.array([999])),(np.array([0.]),np.array([0])),
                           (np.array([0]),np.array([[0]]))]:
            with self.assertRaises(ValueError):confusion(truth,pred,2)


class BilingualChecks(unittest.TestCase):
    def test_equations_code_citations_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$',r'https://[^)\s]+']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),8)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)

if __name__ == '__main__':unittest.main()
