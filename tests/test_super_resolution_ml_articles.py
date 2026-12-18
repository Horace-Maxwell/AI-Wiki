"""Formal checks execute the production super-resolution article, not preflight imports."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='super-resolution';FORMULAS=13;CODE_LINES=160
FOLDER=ROOT/'editorial/pending-010'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S).group(1))
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)+'\n'
m=types.ModuleType(TOPIC)
exec(compile(program(read('en')),TOPIC+'-production-mdx','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

def equivalent_sr_run(case,actual,recorded):
    """Keep strict output checks; compare one reported trained dB metric in dB.

    The publication prints mean-image PSNR to four decimal places. Allow 1e-8
    dB here (5000 times smaller than half the last displayed unit), while MSE,
    all other outputs and independent metric/gradient tests retain their
    original precision. This is an absolute, field-specific reporting bound.
    """
    a=actual['learned']['mean_image_psnr'];b=recorded['learned']['mean_image_psnr']
    case.assertTrue(math.isfinite(a) and math.isfinite(b))
    case.assertTrue(math.isclose(a,b,rel_tol=0.,abs_tol=1e-8),(a,b))
    def remaining(run):
        return {**run,'learned':{k:v for k,v in run['learned'].items() if k!='mean_image_psnr'}}
    equivalent(case,remaining(actual),remaining(recorded))

import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal


def difference(f,a,eps=1e-6):
    result=np.empty_like(a)
    for index in np.ndindex(a.shape):
        old=a[index].copy()
        try:
            a[index]=old+eps;hi=f();a[index]=old-eps;lo=f();result[index]=(hi-lo)/(2*eps)
        finally:a[index]=old
    return result


class SuperResolutionChecks(unittest.TestCase):
    def test_block_average_by_hand_and_adjoint_identity(self):
        x=np.arange(16,dtype=float).reshape(1,4,4,1);actual=m.downsample(x)
        assert_allclose(actual.ravel(),[2.5,4.5,10.5,12.5])
        y=np.array([1.,-2.,.5,3.]).reshape(1,2,2,1)
        self.assertAlmostEqual(float(np.sum(actual*y)),float(np.sum(x*m.downsample_adjoint(y))))

    def test_checkerboard_nullspace_is_a_real_ambiguity(self):
        checker=(-1.)**np.indices((12,12)).sum(axis=0)
        pair=np.stack([.5+.1*checker,.5-.1*checker])[:,:,:,None]
        self.assertGreater(np.max(np.abs(pair[0]-pair[1])),.19)
        assert_array_equal(m.downsample(pair)[0],m.downsample(pair)[1])
        self.assertAlmostEqual(float(np.mean((pair-.5)**2)),.01)

    def test_interpolation_preserves_constants_and_scale_one(self):
        x=np.random.default_rng(1).uniform(size=(2,3,4,2))
        for kind in ['nearest','linear','cubic']:
            assert_allclose(m.resize(np.full_like(x,.7),2,kind)[0],.7,atol=1e-14)
            assert_allclose(m.resize(x,1,kind)[0],x,atol=1e-14)
            assert_allclose(m.resize_matrix(3,2,kind).sum(axis=1),1,atol=1e-14)

    def test_half_pixel_phase_and_repeated_boundary_weights(self):
        linear=m.resize_matrix(2,2,'linear');assert_allclose(linear,[[1,0],[.75,.25],[.25,.75],[0,1]])
        cubic=m.resize_matrix(2,2,'cubic');assert_allclose(cubic,[[1.0703125,-.0703125],[.796875,.203125],[.203125,.796875],[-.0703125,1.0703125]])
        nearest=m.resize_matrix(2,2,'nearest');assert_array_equal(nearest,[[1,0],[1,0],[0,1],[0,1]])

    def test_cubic_overshoot_not_silently_clipped(self):
        image=np.array([0.,1.]).reshape(1,1,2,1);up,_=m.resize(image)
        self.assertLess(up.min(),0);self.assertGreater(up.max(),1)
        assert_allclose(m.cubic_kernel(np.array([0.,1.,2.,3.])),[1,0,0,0])

    def test_resize_vjp_all_twelve_inputs_and_linear_adjoint(self):
        x=np.random.default_rng(2).uniform(size=(1,3,4,1))
        for kind in ['linear','cubic']:
            y,cache=m.resize(x,2,kind);u=np.random.default_rng(4).normal(size=y.shape);g=m.resize_vjp(u,cache)
            self.assertAlmostEqual(float(np.sum(y*u)),float(np.sum(x*g)),places=12)
            assert_allclose(g,difference(lambda:float(np.sum(m.resize(x,2,kind)[0]*u)),x),atol=2e-9,rtol=1e-6)

    def test_convolution_matches_independent_loops(self):
        rng=np.random.default_rng(7);x=rng.normal(size=(2,4,5,2));w=rng.normal(size=(2,3,2,3));b=rng.normal(size=3)
        out,_=m.convolve(x,w,b);expected=np.zeros_like(out)
        for n in range(2):
            for i in range(3):
                for j in range(3):
                    for c in range(3):expected[n,i,j,c]=np.sum(x[n,i:i+2,j:j+3]*w[:,:,:,c])+b[c]
        assert_allclose(out,expected,atol=2e-14)

    def test_convolution_vjp_every_input_weight_and_bias(self):
        rng=np.random.default_rng(9);x=rng.normal(size=(1,3,4,2));w=rng.normal(size=(2,2,2,2));b=rng.normal(size=2)
        out,cache=m.convolve(x,w,b);u=rng.normal(size=out.shape);dx,dw,db=m.convolve_vjp(u,cache)
        f=lambda:float(np.sum(m.convolve(x,w,b)[0]*u))
        for array,gradient in [(x,dx),(w,dw),(b,db)]:assert_allclose(gradient,difference(f,array),atol=2e-8,rtol=1e-6)

    def test_full_157_parameter_loss_gradient_and_input(self):
        rng=np.random.default_rng(13);x=rng.uniform(.2,.8,(1,6,6,1));p=m.initialize();target=rng.uniform(.2,.8,(1,2,2,1))
        value,grad,dx=m.loss(x,target,p);self.assertEqual(sum(v.size for v in p.values()),157)
        _,cache=m.forward(x,p)
        for preactivation in cache[:2]:self.assertGreater(np.min(np.abs(preactivation)),1e-5)
        for key in p:assert_allclose(grad[key],difference(lambda:m.loss(x,target,p)[0],p[key]),atol=2e-9,rtol=5e-5,err_msg=key)
        assert_allclose(dx,difference(lambda:m.loss(x,target,p)[0],x),atol=2e-9,rtol=5e-5)

    def test_valid_crop_aligns_prediction_target_and_baselines(self):
        hr=m.dataset(2,8);up=m.resize(m.downsample(hr))[0];out,_=m.forward(up,m.initialize())
        self.assertEqual(out.shape,(2,8,8,1));self.assertEqual(out.shape,m.center_crop(hr).shape)
        assert_array_equal(m.center_crop(hr),hr[:,2:10,2:10]);assert_array_equal(m.center_crop(hr,0),hr)

    def test_receptive_field_is_five_by_five(self):
        p=m.initialize();x=np.full((1,8,8,1),.5);out,cache=m.forward(x,p);u=np.zeros_like(out);u[0,1,1]=1;_,dx=m.backward(u,cache)
        mask=np.zeros((8,8),bool);mask[1:6,1:6]=True
        assert_array_equal(dx[0,:,:,0][~mask],0);self.assertGreater(np.linalg.norm(dx[0,:,:,0][mask]),0)

    def test_zero_relu_uses_declared_zero_derivative(self):
        p=m.initialize();p['w1'][:]=0;p['b1'][:]=0;x=np.ones((1,6,6,1));out,cache=m.forward(x,p);grad,dx=m.backward(np.ones_like(out),cache)
        assert_array_equal(grad['w1'],0);assert_array_equal(grad['b1'],0);assert_array_equal(dx,0)

    def test_global_and_mean_image_psnr_are_different_aggregations(self):
        target=np.zeros((2,1,1,1));pred=np.array([.1,.2]).reshape(target.shape);score=m.metrics(pred,target)
        self.assertAlmostEqual(score['mse'],.025);self.assertAlmostEqual(score['psnr_from_global_mse'],-10*np.log10(.025))
        self.assertAlmostEqual(score['mean_image_psnr'],(-10*np.log10(.01)-10*np.log10(.04))/2)
        self.assertGreater(score['mean_image_psnr'],score['psnr_from_global_mse'])
        self.assertTrue(np.isinf(m.metrics(target,target)['psnr_from_global_mse']))

    def test_metrics_keep_raw_prediction_and_reject_broadcasting(self):
        x=np.full((1,2,2,1),1.2);target=np.ones_like(x);self.assertAlmostEqual(m.metrics(x,target)['mse'],.04)
        with self.assertRaises(ValueError):m.metrics(x,np.ones((1,1,1,1)))

    def test_training_and_baselines_are_reported_honestly(self):
        result=m.demo();self.assertEqual(result['parameters'],157);self.assertEqual(result['evaluated_size'],8)
        self.assertLess(result['final_train_mse'],result['initial_train_mse']/50)
        self.assertLess(result['learned']['mse'],result['nearest']['mse'])
        # The bicubic baseline wins on this particular synthetic split; preserve that result.
        self.assertGreater(result['learned']['mse'],result['cubic']['mse'])
        train=m.dataset(24,10);test=m.dataset(8,29);self.assertFalse(any(np.array_equal(a,b) for a in train for b in test))
        p,_,_=m.train();initial=m.initialize()
        for key in p:self.assertGreater(np.linalg.norm(p[key]-initial[key]),1e-6,key)

    def test_invalid_shapes_counts_and_ranges(self):
        x=np.zeros((1,6,6,1))
        for scale in [0,True,1.5]:
            with self.assertRaises(ValueError):m.downsample(x,scale)
        with self.assertRaises(ValueError):m.downsample(np.zeros((1,5,6,1)))
        with self.assertRaises(ValueError):m.resize(x,kind='invented')
        with self.assertRaises(ValueError):m.center_crop(x,3)
        with self.assertRaises(ValueError):m.convolve(x,np.zeros((7,7,1,2)),np.zeros(2))
        with self.assertRaises(ValueError):m.dataset(2,1,size=7)
        with self.assertRaises(ValueError):m.train(steps=0)
        with self.assertRaises(ValueError):m.train(rate=float('nan'))
        with self.assertRaises(ValueError):m.forward(x,{})
        with self.assertRaises(ValueError):m.metrics(x,x+np.nan)




class PublicationChecks(unittest.TestCase):
    def test_complete_bilingual_program_equations_anchors_and_answers(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in [en,zh]]
        self.assertEqual(equations[0],equations[1]);self.assertEqual(len(equations[0]),FORMULAS)
        for locale,text in [('en',en),('zh',zh)]:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            label='答案：' if locale=='zh' else 'Answer:';self.assertEqual(text.count(f'<strong>{label}</strong>'),4)
            self.assertEqual(front(text)['review'],'checked');self.assertEqual(front(text)['locale'],locale)

    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        source_ids=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],source_ids)
        for locale in ['en','zh']:
            text=read(locale);self.assertEqual(front(text)['sources'],source_ids)
            body=re.sub(r'```.*?```','',text,flags=re.S)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})

    def test_recorded_output_is_reproduced_with_float_tolerance(self):
        equivalent_sr_run(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))

    def test_frozen_six_files_and_review_dependencies(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        # The frozen test stays immutable; its explicitly recorded successor
        # is reviewed through the correction diff rather than overwriting it.
        import difflib
        correction=ROOT/'editorial/corrections/010z-vision-numerics'
        before=(correction/(Path(__file__).name+'.before.txt')).read_text()
        self.assertEqual((FOLDER/Path(__file__).name).read_text(),before)
        delta=''.join(difflib.unified_diff(before.splitlines(keepends=True),later_animation.frozen_form(__file__).splitlines(keepends=True),fromfile='frozen',tofile='current'))
        self.assertEqual(delta,(correction/'super-resolution-test.diff').read_text())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC];self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for lang in ['en','zh']:
            self.assertEqual((FOLDER/f'{lang}.mdx').read_text(),read(lang))
            self.assertEqual(review['files'][lang],hashlib.sha256(full(lang).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    def test_responsive_figure_and_code_identity(self):
        import xml.etree.ElementTree as ET
        d=ROOT/'public/examples/vision'/TOPIC;data=json.loads((d/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        for lang in ['en','zh']:
            text=read(lang);self.assertEqual(text.count('<figure>'),1)
            for suffix in ['','-mobile']:
                name=f'/examples/vision/{TOPIC}/{lang}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ['title','desc']:self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

    def test_super_resolution_figure_uses_actual_crops_and_full_loss_trace(self):
        import numpy as np
        from numpy.testing import assert_allclose
        m=globals()['m'];p,_,trace=m.train();test=m.dataset(8,29);low=m.downsample(test);up=m.resize(low)[0]
        expected=[low[0,:,:,0],m.center_crop(up)[0,:,:,0],m.forward(up,p)[0][0,:,:,0],m.center_crop(test)[0,:,:,0]]
        data=json.loads((ROOT/'public/examples/vision/super-resolution/data.json').read_text())
        for actual,wanted in zip(data['images'],expected):assert_allclose(actual,wanted,rtol=1e-12,atol=1e-12)
        assert_allclose(data['training_loss'],trace,rtol=1e-12,atol=1e-12)
        pair=np.array(data['ambiguity'][:2])[:,:,:,None]
        observed=m.downsample(pair)
        assert_allclose(observed[0,:,:,0],data['ambiguity'][2],rtol=0,atol=0)
        assert_allclose(observed[0],observed[1],rtol=0,atol=0)


if __name__=='__main__':unittest.main()
