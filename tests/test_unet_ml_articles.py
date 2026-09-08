import unittest
import numpy as np
from numpy.testing import assert_allclose
from pathlib import Path
import re,json

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'unet.mdx').read_text()

api={'__name__':'article_example'}
exec(re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1],api)
globals().update({name:api[name] for name in ['conv_valid', 'pool2', 'upconv2', 'crop_to', 'make_parameters', 'forward', 'pool_forward', 'pool_backward', 'upconv_backward', 'backward', 'parameter_items', 'boundary_weights', 'weighted_ce']})


class ArchitectureChecks(unittest.TestCase):
    def test_upconv_literal_phases(self):
        x=np.array([[[5.]]]);k=np.array([[1.,2.],[3.,4.]])[...,None,None]
        assert_allclose(upconv2(x,k)[...,0],[[5,10],[15,20]])
        assert_allclose(upconv2(np.array([[[1.],[2.]]]),np.ones((2,2,1,1)))[...,0],[[1,1,2,2],[1,1,2,2]])

    def test_transposed_operator_against_explicit_matrix(self):
        rng=np.random.default_rng(31);k=rng.normal(size=(2,2,2,3));shape=(4,6,3)
        columns=[]
        for n in range(np.prod(shape)):
            basis=np.zeros(shape);basis.flat[n]=1
            columns.append(conv_valid(basis,k.swapaxes(2,3),stride=2).ravel())
        matrix=np.array(columns).T;x=rng.normal(size=(2,3,2));z=rng.normal(size=shape)
        assert_allclose(upconv2(x,k).ravel(),matrix.T @ x.ravel(),atol=1e-12)
        self.assertAlmostEqual(np.sum(upconv2(x,k)*z),np.sum(x*conv_valid(z,k.swapaxes(2,3),stride=2)),places=11)

    def test_pool_and_crop_literal(self):
        x=np.arange(16).reshape(4,4,1)
        assert_allclose(pool2(x)[...,0],[[5,7],[13,15]])
        assert_allclose(crop_to(x,[2,2])[...,0],[[5,6],[9,10]])
        assert_allclose(crop_to(x,[4,4]),x)
        for size in [[3,2],[6,2],[0,2]]:
            with self.assertRaises(ValueError):crop_to(x,size)
        with self.assertRaises(ValueError):pool2(np.zeros((3,4,1)))

    def test_complete_reduced_forward_shapes(self):
        p=make_parameters();logits,trace,_=forward(np.zeros((64,64,1)),p)
        self.assertEqual(sum(v.size for v in parameter_items(p).values()),1886)
        self.assertEqual(sum(v.ndim==4 for v in parameter_items(p).values()),13)
        evidence=json.loads((Path(__file__).resolve().parents[1]/'public/examples/vision/unet/data.json').read_text())
        self.assertEqual(evidence['trace'],json.loads(json.dumps(trace)))
        self.assertEqual(evidence['parameters'],1886)
        self.assertEqual(evidence['cropPerSideDeepToShallow'],[4,16])
        self.assertEqual(evidence['targetCropPerSide'],20)
        self.assertEqual(logits.shape,(24,24,2));self.assertTrue(np.isfinite(logits).all())
        self.assertEqual([s[:2] for name,s in trace if name=='skip'],[[60,60],[26,26]])
        self.assertEqual([s for name,s in trace if name=='bottleneck'],[[9,9,8]])
        self.assertEqual([s[:2] for name,s in trace if name=='upsampled'],[[18,18],[28,28]])
        self.assertEqual([s[:2] for name,s in trace if name=='decoded'],[[14,14],[24,24]])
        self.assertEqual(forward(np.zeros((44,44,1)),p)[0].shape,(4,4,2))

    def test_full_original_geometry_with_small_channels(self):
        # Four down/up levels and valid spatial geometry; channels reduced, not original model weights.
        p=make_parameters(base=1,levels=4)
        self.assertEqual(sum(v.ndim==4 for v in parameter_items(p).values()),23)
        output,trace,_=forward(np.zeros((572,572,1)),p)
        self.assertEqual(output.shape,(388,388,2))
        self.assertEqual([s[0] for name,s in trace if name=='skip'],[568,280,136,64])
        self.assertEqual([s[0] for name,s in trace if name=='bottleneck'],[28])
        self.assertEqual([s[0] for name,s in trace if name=='decoded'],[52,100,196,388])

    def test_invalid_operator_inputs(self):
        for x in [np.zeros((0,2,1)),np.zeros((2,2)),np.full((2,2,1),np.nan)]:
            with self.assertRaises(ValueError):upconv2(x,np.ones((2,2,1,1)))
        with self.assertRaises(ValueError):conv_valid(np.zeros((2,2,1)),np.zeros((3,3,1,1)))
        with self.assertRaises(ValueError):upconv2(np.zeros((2,2,1)),np.zeros((3,3,1,1)))
        with self.assertRaises(ValueError):forward(np.zeros((32,32,1)),make_parameters())



class LossAndGradientChecks(unittest.TestCase):
    def positive_parameters(self,levels):
        p=make_parameters(base=1,levels=levels);rng=np.random.default_rng(68)
        for value in parameter_items(p).values():
            if value.ndim==1:value.fill(.4)
            else:value[:]=rng.uniform(.03,.08,value.shape)
        return p

    def test_pool_gradient_routes_first_max_only(self):
        x=np.ones((4,4,1));value,cache=pool_forward(x);g=np.arange(1,5).reshape(2,2,1)
        actual=pool_backward(g,cache);expected=np.zeros_like(x);expected[::2,::2]=g
        assert_allclose(actual,expected)
        self.assertEqual(actual.sum(),g.sum())

    def test_upconv_parameter_and_input_gradients(self):
        rng=np.random.default_rng(99);x=rng.normal(size=(2,3,2));k=rng.normal(size=(2,2,2,3));probe=rng.normal(size=(4,6,3))
        dx,(dk,db)=upconv_backward(x,k,probe);eps=1e-5
        for array,gradient in [(x,dx),(k,dk)]:
            for index in np.ndindex(array.shape):
                old=array[index];array[index]=old+eps;a=np.sum(upconv2(x,k)*probe)
                array[index]=old-eps;b=np.sum(upconv2(x,k)*probe);array[index]=old
                self.assertAlmostEqual(gradient[index],(a-b)/(2*eps),places=8)
        assert_allclose(db,probe.sum(axis=(0,1)))

    def test_complete_model_every_parameter_and_input(self):
        p=self.positive_parameters(1);rng=np.random.default_rng(42);x=rng.uniform(.1,.9,(20,20,1))
        z,_,cache=forward(x,p);probe=rng.normal(size=z.shape);grads,dx=backward(p,cache,probe)
        items=parameter_items(p);gradient_items=parameter_items(grads);self.assertEqual(set(items),set(gradient_items))
        eps=1e-5
        for name,array in items.items():
            for index in np.ndindex(array.shape):
                old=array[index];array[index]=old+eps;a=np.sum(forward(x,p)[0]*probe)
                array[index]=old-eps;b=np.sum(forward(x,p)[0]*probe);array[index]=old
                self.assertAlmostEqual(gradient_items[name][index],(a-b)/(2*eps),places=7)
        for index in np.ndindex(x.shape):
            old=x[index];x[index]=old+eps;a=np.sum(forward(x,p)[0]*probe)
            x[index]=old-eps;b=np.sum(forward(x,p)[0]*probe);x[index]=old
            self.assertAlmostEqual(dx[index],(a-b)/(2*eps),places=7)
        self.assertGreater(np.linalg.norm(dx),0)

    def test_two_level_full_directional_derivative(self):
        p=self.positive_parameters(2);rng=np.random.default_rng(83);x=rng.uniform(.1,.9,(44,44,1))
        z,_,cache=forward(x,p);probe=rng.normal(size=z.shape);grads,dx=backward(p,cache,probe)
        arrays=parameter_items(p);gradient_items=parameter_items(grads)
        directions={name:rng.normal(0,.03,value.shape) for name,value in arrays.items()};input_direction=rng.normal(0,.03,x.shape)
        expected=sum(np.sum(gradient_items[name]*directions[name]) for name in arrays)+np.sum(dx*input_direction)
        old={name:value.copy() for name,value in arrays.items()};original_x=x.copy();values=[];eps=1e-5
        for sign in [1,-1]:
            for name,value in arrays.items():value[:]=old[name]+sign*eps*directions[name]
            x[:]=original_x+sign*eps*input_direction;values.append(np.sum(forward(x,p)[0]*probe))
        self.assertAlmostEqual(expected,(values[0]-values[1])/(2*eps),places=7)

    def test_distances_to_distinct_instances_and_literal_weight(self):
        ids=np.zeros((7,9),int);ids[1:6,1:3]=4;ids[1:6,6:8]=9
        w,d1,d2=boundary_weights(ids)
        self.assertEqual((d1[3,4],d2[3,4]),(2,2))
        self.assertEqual((d1[3,2],d2[3,2]),(0,4))
        self.assertAlmostEqual(w[3,4],1+10*np.exp(-16/50))
        renamed=np.where(ids==4,137,np.where(ids==9,2,0))
        assert_allclose(boundary_weights(renamed)[0],w)
        assert_allclose(boundary_weights(ids[:,::-1])[0],w[:,::-1])
        assert_allclose(boundary_weights(ids,w0=0)[0],1)

    def test_distances_against_all_boundary_points(self):
        ids=np.zeros((8,9),int);ids[1:4,1:4]=1;ids[4:7,5:8]=2;ids[1,7]=3
        _,first,second=boundary_weights(ids)
        borders=[]
        for label in [1,2,3]:
            points=[]
            for y in range(8):
                for x in range(9):
                    if ids[y,x]!=label:continue
                    if any(not(0<=y+dy<8 and 0<=x+dx<9) or ids[y+dy,x+dx]!=label for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]):points.append((y,x))
            borders.append(points)
        for y in range(8):
            for x in range(9):
                expected=sorted(min(((y-a)**2+(x-b)**2)**.5 for a,b in points) for points in borders)
                assert_allclose([first[y,x],second[y,x]],expected[:2])

    def test_fewer_than_two_instances_and_output_alignment(self):
        ids=np.zeros((64,64),int);ids[24:38,21:30]=1
        base=np.full(ids.shape,2.)
        for labels in [ids,np.zeros_like(ids)]:
            w,_,second=boundary_weights(labels,base);assert_allclose(w,base);self.assertTrue(np.isinf(second).all())
        ids[24:38,32:41]=2;full_weights,_,_=boundary_weights(ids)
        target=crop_to((ids>0)[...,None],[24,24])[...,0]
        assert_allclose(target,(ids[20:44,20:44]>0));self.assertEqual(target.sum(),252)
        assert_allclose(crop_to(full_weights[...,None],[24,24])[...,0],full_weights[20:44,20:44])
        self.assertAlmostEqual(full_weights[30,30],1+10*np.exp(-9/50))

    def test_weighted_sum_mean_and_printed_sign(self):
        p=np.array([[[.8,.2],[.4,.6]]]);labels=np.array([[0,1]]);w=np.array([[1.,3.]])
        summed,g=weighted_ce(np.log(p),labels,w);mean,gm=weighted_ce(np.log(p),labels,w,'mean')
        self.assertAlmostEqual(summed,-np.log(.8)-3*np.log(.6));self.assertAlmostEqual(mean,summed/4)
        assert_allclose(g,[[[-.2,.2],[1.2,-1.2]]],atol=1e-15);assert_allclose(gm,g/4)
        self.assertLess(np.log(.2),np.log(.8));self.assertLess(-np.log(.8),-np.log(.2))
        self.assertAlmostEqual(weighted_ce(np.log(p),labels,7*w)[0],7*summed)
        self.assertAlmostEqual(weighted_ce(np.log(p),labels,7*w,'mean')[0],mean)

    def test_weighted_logit_gradient_and_full_network_step(self):
        rng=np.random.default_rng(50);z=rng.normal(size=(2,3,2));labels=rng.integers(0,2,(2,3));w=rng.uniform(.5,5,(2,3));eps=1e-5
        for reduction in ['sum','mean']:
            _,g=weighted_ce(z,labels,w,reduction)
            for index in np.ndindex(z.shape):
                plus=z.copy();minus=z.copy();plus[index]+=eps;minus[index]-=eps
                finite=(weighted_ce(plus,labels,w,reduction)[0]-weighted_ce(minus,labels,w,reduction)[0])/(2*eps)
                self.assertAlmostEqual(g[index],finite,places=8)
        ids=np.zeros((64,64),int);ids[24:38,21:30]=1;ids[24:38,32:41]=2
        x=(.1+.8*(ids>0)+np.random.default_rng(3).normal(0,.05,ids.shape))[...,None];p=make_parameters()
        z,_,cache=forward(x,p);target=crop_to((ids>0)[...,None],[24,24])[...,0].astype(int)
        weights=crop_to(boundary_weights(ids)[0][...,None],[24,24])[...,0]
        before,g=weighted_ce(z,target,weights,'mean');grads,_=backward(p,cache,g);gradient_items=parameter_items(grads)
        for name,value in parameter_items(p).items():value-=.02*gradient_items[name]
        self.assertLess(weighted_ce(forward(x,p)[0],target,weights,'mean')[0],before)

    def test_invalid_labels_weights_and_geometry(self):
        for labels in [np.zeros((2,2)),np.array([[0,-1],[0,1]]),np.zeros((0,2),int)]:
            with self.assertRaises(ValueError):boundary_weights(labels)
        with self.assertRaises(ValueError):boundary_weights(np.zeros((2,2),int),sigma=0)
        with self.assertRaises(ValueError):boundary_weights(np.zeros((2,2),int),base=np.zeros((2,2)))
        z=np.zeros((2,2,2));labels=np.zeros((2,2),int);w=np.ones((2,2))
        for bad in [labels.astype(float),np.full((2,2),2),labels[:1]]:
            with self.assertRaises(ValueError):weighted_ce(z,bad,w)
        for bad in [np.zeros((2,2)),np.full((2,2),np.inf),np.ones((1,2))]:
            with self.assertRaises(ValueError):weighted_ce(z,labels,bad)
        with self.assertRaises(ValueError):weighted_ce(z,labels,w,'median')


class BilingualChecks(unittest.TestCase):
    def test_equations_code_citations_and_exercises(self):
        en,zh=(article_text(lang) for lang in ['en','zh'])
        for pattern in [r'```python\n(.*?)\n```',r'\$\$(.*?)\$\$',r'https://[^)\s]+']:
            self.assertEqual(re.findall(pattern,en,re.S),re.findall(pattern,zh,re.S))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),7)
            section=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',section,re.M)),4)
            self.assertEqual(section.count('<strong>'),4)


if __name__=='__main__':unittest.main()
