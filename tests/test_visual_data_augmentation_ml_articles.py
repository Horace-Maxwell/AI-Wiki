"""Formal checks execute the production visual-data-augmentation article, not preflight imports."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='visual-data-augmentation';FORMULAS=14;CODE_LINES=189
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
import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal


def difference(f,x,eps=1e-6):
    answer=np.empty_like(x)
    for index in np.ndindex(x.shape):
        old=x[index].copy()
        try:
            x[index]=old+eps;hi=f();x[index]=old-eps;lo=f();answer[index]=(hi-lo)/(2*eps)
        finally:x[index]=old
    return answer


class AugmentationChecks(unittest.TestCase):
    def test_dataset_shape_reproducibility_and_orientation(self):
        x,y=m.dataset(8,1);assert_array_equal(x,m.dataset(8,1)[0]);self.assertEqual(x.shape,(8,8,8,1))
        self.assertTrue(np.all((x>=0)&(x<=1)));self.assertFalse(np.array_equal(x,m.dataset(8,2)[0]))
        for image,label in zip(x,y):
            rows=image[:,:,0].sum(axis=1).max();cols=image[:,:,0].sum(axis=0).max()
            self.assertEqual(int(rows>cols),label)

    def test_zero_fill_translation_and_adjoint_not_wrapping(self):
        x=np.arange(12,dtype=float).reshape(1,3,4,1)
        expected=np.zeros_like(x);expected[:,1:,:3]=x[:,:2,1:];assert_array_equal(m.translate(x,1,-1),expected)
        self.assertFalse(m.translate(x,3,0).any());self.assertFalse(m.translate(x,0,-4).any())
        v=np.random.default_rng(1).normal(size=x.shape)
        self.assertAlmostEqual(float(np.sum(m.translate(x,-1,2)*v)),float(np.sum(x*m.translate(v,1,-2))))
        self.assertFalse(np.array_equal(m.translate(m.translate(x,0,1),0,-1),x))

    def test_half_open_boxes_masks_and_flip_involution(self):
        image=np.arange(24,dtype=float).reshape(3,4,2);mask=np.array([[0,0,2,2],[1,1,2,2],[0,3,3,0]]);boxes=np.array([[0,0,1,3],[1,1,4,2]],float)
        out,seg,b=m.flip_annotations(image,mask,boxes)
        assert_array_equal(b,[[3,0,4,3],[0,1,3,2]]);assert_array_equal(seg,mask[:,::-1]);assert_array_equal(out,image[:,::-1])
        back=m.flip_annotations(out,seg,b)
        for a,w in zip(back,[image,mask,boxes]):assert_array_equal(a,w)
        self.assertEqual(set(seg.ravel()),set(mask.ravel()))

    def test_annotation_rejects_invalid_masks_and_boxes(self):
        x=np.ones((3,4,1));mask=np.zeros((3,4),int)
        for boxes in [[[0,0,5,1]],[[2,0,1,1]],[[0,-1,1,1]]]:
            with self.assertRaises(ValueError):m.flip_annotations(x,mask,boxes)
        with self.assertRaises(ValueError):m.flip_annotations(x,mask.astype(float),np.zeros((0,4)))

    def test_rotation_updates_labels_only_when_requested(self):
        x,y=m.dataset(10,2);wrong,wy=m.augment(x,y,np.random.default_rng(4),'wrong90');right,ry=m.augment(x,y,np.random.default_rng(4),'right90')
        assert_array_equal(wrong,right);assert_array_equal(wy,y);self.assertTrue(np.any(ry!=y))
        for i in range(len(x)):
            if not np.array_equal(right[i],x[i]):self.assertEqual(ry[i],1-y[i]);assert_array_equal(right[i],np.rot90(x[i],axes=(0,1)))
        assert_array_equal(x,m.dataset(10,2)[0])

    def test_random_shifts_replay_without_mutating_source(self):
        x,y=m.dataset(5,2);a,ay=m.augment(x,y,np.random.default_rng(3));b,by=m.augment(x,y,np.random.default_rng(3))
        assert_array_equal(a,b);assert_array_equal(ay,y);assert_array_equal(by,y);assert_array_equal(x,m.dataset(5,2)[0])
        assert_array_equal(m.augment(x,y,np.random.default_rng(3),'shift',0)[0],x)

    def test_mixed_chains_are_convex_reproducible_and_nontrivial(self):
        x,_=m.dataset(4,3);a=m.mixed_views(x,np.random.default_rng(7));b=m.mixed_views(x,np.random.default_rng(7))
        assert_array_equal(a,b);self.assertGreater(np.linalg.norm(a-x),.1);self.assertGreaterEqual(a.min(),0);self.assertLessEqual(a.max(),x.max()+1e-14)
        self.assertFalse(np.array_equal(a,m.mixed_views(x,np.random.default_rng(8))))

    def test_cross_entropy_gradient_and_extreme_logits(self):
        z=np.array([[.3,-.2],[2.,-1.]]);labels=np.array([0,1]);value,g=m.cross_entropy(z,labels)
        assert_allclose(g,difference(lambda:m.cross_entropy(z,labels)[0],z),atol=1e-9)
        value,g=m.cross_entropy(np.array([[1000.,-1000.]]),np.array([1]));self.assertEqual(value,2000);assert_array_equal(g,[[1.,-1.]])

    def test_full_330_parameter_ce_gradient_and_inputs(self):
        x=np.random.default_rng(9).uniform(.2,.8,(2,8,8,1));y=np.array([0,1]);p=m.initialize()
        self.assertEqual(sum(v.size for v in p.values()),330)
        _,cache=m.forward(x,p);self.assertGreater(np.min(np.abs(cache[0])),1e-6)
        value,g,dx=m.loss([x],y,p)
        for key in p:assert_allclose(g[key],difference(lambda:m.loss([x],y,p)[0],p[key]),atol=2e-9,rtol=2e-5,err_msg=key)
        assert_allclose(dx[0],difference(lambda:m.loss([x],y,p)[0],x),atol=2e-9,rtol=2e-5)

    def test_js_all_logits_gradient_and_probability_shift_invariance(self):
        z=np.random.default_rng(1).normal(size=(3,2,3));value,g=m.js_loss(z)
        assert_allclose(g,difference(lambda:m.js_loss(z)[0],z),atol=2e-9,rtol=2e-5)
        assert_allclose(g.sum(axis=-1),0,atol=1e-15);self.assertAlmostEqual(value,m.js_loss(z+7)[0])
        self.assertGreaterEqual(value,0);self.assertLessEqual(value,np.log(3))

    def test_js_identical_views_extremes_and_sharp_bound(self):
        z=np.array([[[2.,-1.]],[[2.,-1.]],[[2.,-1.]]]);v,g=m.js_loss(z);assert_allclose(v,0,atol=1e-15);assert_allclose(g,0,atol=1e-15)
        z=np.array([[[1000.,-1000.]],[[-1000.,1000.]],[[1000.,-1000.]]]);v,g=m.js_loss(z)
        self.assertTrue(np.isfinite(g).all());self.assertLessEqual(v,np.log(2));self.assertGreater(v,0)
        v,g=m.js_loss(z[:1]);assert_allclose(v,0,atol=1e-15);assert_allclose(g,0,atol=1e-15)

    def test_full_three_view_objective_all_parameters_and_one_input_view(self):
        rng=np.random.default_rng(2);views=[rng.uniform(.2,.8,(2,8,8,1)) for _ in range(3)];labels=np.array([0,1]);p=m.initialize()
        for view in views:self.assertGreater(np.min(np.abs(m.forward(view,p)[1][0])),1e-6)
        value,g,inputs=m.loss(views,labels,p,2.)
        for key in p:assert_allclose(g[key],difference(lambda:m.loss(views,labels,p,2.)[0],p[key]),atol=3e-9,rtol=4e-5,err_msg=key)
        assert_allclose(inputs[2],difference(lambda:m.loss(views,labels,p,2.)[0],views[2]),atol=3e-9,rtol=4e-5)

    def test_three_view_ce_applies_only_to_clean_branch(self):
        x,y=m.dataset(2,1);views=[x,x*.9,x*.8];p=m.initialize();a,ga,_=m.loss(views,y,p,0);b,gb,_=m.loss([x],y,p,0)
        self.assertEqual(a,b)
        for k in p:assert_array_equal(ga[k],gb[k])

    def test_training_updates_every_parameter_family(self):
        initial=m.initialize();p,trace=m.train('shift',steps=5)
        for key in p:self.assertGreater(np.linalg.norm(p[key]-initial[key]),1e-9)
        self.assertEqual(len(trace),5);self.assertTrue(np.isfinite(trace).all())

    def test_fixed_experiment_preserves_success_and_failed_augmentations(self):
        r=m.demo()['results'];self.assertEqual(r['shift']['shifted']['accuracy'],1.)
        self.assertLess(r['none']['shifted']['accuracy'],.6);self.assertEqual(r['wrong90']['clean']['accuracy'],1.)
        self.assertEqual(r['wrong90']['rotated_with_correct_labels']['accuracy'],0.)
        self.assertEqual(r['right90']['rotated_with_correct_labels']['accuracy'],1.)
        self.assertLess(r['mixed']['shifted']['accuracy'],r['none']['shifted']['accuracy'])

    def test_invalid_inputs_and_nonfinite_values(self):
        x,y=m.dataset(2,1)
        with self.assertRaises(ValueError):m.dataset(2,1,3)
        with self.assertRaises(ValueError):m.translate(x,.2,0)
        with self.assertRaises(ValueError):m.augment(x,y,np.random.default_rng(1),'unknown')
        with self.assertRaises(ValueError):m.cross_entropy([[1,2]],np.array([.5]))
        with self.assertRaises(ValueError):m.js_loss(np.zeros((2,3)))
        with self.assertRaises(ValueError):m.forward(x,{})
        with self.assertRaises(ValueError):m.loss([x],y,m.initialize(),-1)
        with self.assertRaises(ValueError):m.mixed_views(x,np.random.default_rng(1),width=0)
        with self.assertRaises(ValueError):m.log_probabilities([[np.inf,1.]])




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
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))

    def test_frozen_six_files_and_review_dependencies(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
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

    def test_augmentation_figure_uses_actual_images_and_half_open_annotations(self):
        import numpy as np
        from numpy.testing import assert_allclose,assert_array_equal
        m=globals()['m'];data=json.loads((ROOT/'public/examples/vision/visual-data-augmentation/data.json').read_text())
        original,labels=m.dataset(40,11);x=original[0]
        expected=[x,m.translate(original[:1],1,1)[0],np.rot90(x,axes=(0,1)),m.mixed_views(original[:1],np.random.default_rng(67))[0]]
        for actual,wanted in zip(data['images'],expected):assert_allclose(actual,wanted[:,:,0],rtol=1e-12,atol=1e-12)
        self.assertEqual(data['view_labels'],[0,0,1,0])
        annotation=data['annotation'];mask=(x[:,:,0]>.5).astype(int);assert_array_equal(annotation['mask'],mask)
        assert_array_equal(annotation['box'],[3,1,4,6]);assert_array_equal(annotation['flipped_box'],[4,1,5,6])
        assert_array_equal(annotation['flipped_mask'],mask[:,::-1]);assert_allclose(annotation['flipped'],x[:,::-1,0],rtol=0,atol=0)
        equivalent(self,data['results'],m.demo()['results'])

if __name__=='__main__':unittest.main()
