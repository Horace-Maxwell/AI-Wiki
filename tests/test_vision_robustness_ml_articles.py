"""Formal checks execute the production vision-robustness article, not preflight imports."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='vision-robustness';FORMULAS=13;CODE_LINES=216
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
def difference(f,x,eps=1e-6):
    answer=np.empty_like(x)
    for index in np.ndindex(x.shape):
        old=x[index].copy()
        try:
            x[index]=old+eps;hi=f();x[index]=old-eps;lo=f();answer[index]=(hi-lo)/(2*eps)
        finally:x[index]=old
    return answer

import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal



class RobustnessChecks(unittest.TestCase):
    def test_full_330_parameter_classifier_and_mean_loss_input_gradients(self):
        x=np.random.default_rng(9).uniform(.2,.8,(2,8,8,1));y=np.array([0,1]);p=m.initialize()
        z,cache=m.forward(x,p);value,dz=m.cross_entropy(z,y);grad,dx=m.backward(dz,cache)
        self.assertEqual(sum(v.size for v in p.values()),330);self.assertGreater(np.min(np.abs(cache[0])),1e-6)
        objective=lambda:m.cross_entropy(m.forward(x,p)[0],y)[0]
        for key in p:assert_allclose(grad[key],difference(objective,p[key]),atol=2e-9,rtol=2e-5,err_msg=key)
        assert_allclose(dx,difference(objective,x),atol=2e-9,rtol=2e-5)
        losses,input_gradient,pred=m.per_image_loss_and_gradient(x,y,p);self.assertAlmostEqual(losses.mean(),value);assert_allclose(input_gradient,dx,atol=0,rtol=0)

    def test_synthetic_corruptions_replay_and_reflect_blur_preserves_constants(self):
        x,_=m.dataset(4,3)
        a=m.corruption(x,'noise',2,np.random.default_rng(8));b=m.corruption(x,'noise',2,np.random.default_rng(8));assert_array_equal(a,b)
        self.assertGreaterEqual(a.min(),0);self.assertLessEqual(a.max(),1)
        for level in [1,2,3]:assert_allclose(m.corruption(np.full_like(x,.7),'blur',level,np.random.default_rng(1)),.7,atol=1e-15)
        assert_allclose(m.corruption(x,'contrast',2,np.random.default_rng(1)),.5+(x-.5)/3,atol=1e-15)

    def test_blur_matches_an_independent_reflect_padded_sum(self):
        x=np.arange(64,dtype=float).reshape(1,8,8,1)/64;padded=np.pad(x,((0,0),(1,1),(1,1),(0,0)),mode='reflect');expected=np.empty_like(x)
        for i in range(8):
            for j in range(8):expected[0,i,j,0]=sum(padded[0,i+a,j+b,0] for a in range(3) for b in range(3))/9
        assert_allclose(m.corruption(x,'blur',3,np.random.default_rng(1)),expected,atol=1e-15)

    def test_ce_is_ratio_of_severity_sums_not_mean_of_ratios(self):
        errors=np.array([[.1,.2],[.4,.6]]);reference=np.array([[.2,.8],[.1,.2]])
        r=m.corruption_errors(errors,reference);assert_allclose(r['per_type_ce'],[.3,10/3]);self.assertAlmostEqual(r['mean_ce'],(.3+10/3)/2);self.assertAlmostEqual(r['raw_mean_error'],.325)
        self.assertGreater(abs(r['per_type_ce'][0]-np.mean(errors[0]/reference[0])),.07)
        assert_allclose(m.corruption_errors(reference,reference)['per_type_ce'],1)

    def test_literal_relative_convention_is_not_zero_at_no_degradation(self):
        r=m.corruption_errors(np.full((1,5),.2),np.full((1,5),.4),.2,.4)
        assert_allclose(r['paper_relative_ce'],[.5]);self.assertNotEqual(r['paper_relative_mean_ce'],0)
        r=m.corruption_errors(np.zeros((1,5)),np.full((1,5),.4),.2,.4);self.assertLess(r['paper_relative_mean_ce'],0)

    def test_ce_rejects_unidentified_reference_normalizers(self):
        for args in [(np.zeros((2,3)),np.zeros((2,3))),([[1.1]],[[.2]]),([[.2]],[[.3]],None,.2),([[.1]],[[.1]],.1,.2)]:
            with self.assertRaises(ValueError):m.corruption_errors(*args)

    def test_temporal_and_noise_reference_flip_probabilities_differ(self):
        predictions=np.array([[0,1,0,1],[1,1,1,1]])
        self.assertEqual(m.flip_probability(predictions),.5);self.assertAlmostEqual(m.flip_probability(predictions,'clean-reference'),1/3)
        wrong=np.ones((4,5),int);self.assertEqual(m.flip_probability(wrong),0);self.assertEqual(np.mean(wrong==0),0)

    def test_translation_sequences_keep_a_visible_bar(self):
        source,labels=m.dataset(80,47)
        for dx in [-2,-1,0,1,2]:
            frames=m.translate(source,0,dx)
            self.assertTrue(np.all((frames>.5).sum(axis=(1,2,3))>=3))
        self.assertEqual(source.shape,(80,8,8,1))

    def test_calibration_perfect_wrong_and_bin_edge_one(self):
        r=m.calibration([[1000.,-1000.]],np.array([1]),5)
        self.assertEqual(r['accuracy'],0);self.assertEqual(r['nll'],2000);self.assertEqual(r['brier_sum_over_classes'],2);self.assertEqual(r['ece'],1)
        self.assertEqual(r['nonempty_bins'][0]['bin'],4)
        good=m.calibration([[1000.,-1000.]],np.array([0]),5);self.assertEqual(good['ece'],0);self.assertEqual(good['brier_sum_over_classes'],0)

    def test_calibration_empty_bins_count_and_brier_definition(self):
        r=m.calibration(np.zeros((2,2)),np.array([0,1]),10)
        self.assertAlmostEqual(r['nll'],np.log(2));self.assertEqual(r['brier_sum_over_classes'],.5);self.assertEqual(r['ece'],0)
        self.assertEqual(sum(row['count'] for row in r['nonempty_bins']),2);self.assertEqual(len(r['nonempty_bins']),1)
        self.assertEqual(r['nonempty_bins'][0]['bin'],5)

    def test_projection_respects_original_budget_and_pixel_box(self):
        x=np.array([0.,.2,.8,1.]);candidate=np.array([-10.,3.,-2.,5.]);out=m.project(candidate,x,.1)
        assert_allclose(out,[0,.3,.7,1]);self.assertLessEqual(np.max(np.abs(out-x)),.1+1e-14);assert_array_equal(m.project(candidate,x,0),x)
        with self.assertRaises(ValueError):m.project(candidate,x,-.1)
        with self.assertRaises(ValueError):m.project(candidate,np.array([-1.,.2,.8,1.]),.1)
        with self.assertRaises(ValueError):m.project(candidate[:-1],x,.1)

    def test_fgsm_is_the_box_maximizer_of_a_linearized_loss(self):
        x=np.array([.4,.6,.5]);g=np.array([2.,-3.,.5]);epsilon=.1;fgsm=m.project(x+epsilon*np.sign(g),x,epsilon)
        import itertools
        scores=[float(g@(np.array(signs)*epsilon)) for signs in itertools.product([-1,1],repeat=3)]
        self.assertAlmostEqual(float(g@(fgsm-x)),max(scores))

    def test_attack_zero_budget_and_random_replay(self):
        x,y=m.dataset(4,2);p=m.initialize()
        out,r=m.attack_pool(x,y,p,epsilon=0,steps=2,restarts=2);assert_array_equal(out,x)
        self.assertEqual(r['candidate_pool_robust_accuracy'],m.evaluate(x,y,p)['accuracy']);self.assertEqual(r['max_linf'],0)
        a,ra=m.attack_pool(x,y,p,steps=2,restarts=2,seed=8);b,rb=m.attack_pool(x,y,p,steps=2,restarts=2,seed=8)
        assert_array_equal(a,b);self.assertEqual(ra,rb)

    def test_attack_retains_clean_and_fgsm_failures_and_best_loss(self):
        x,y=m.dataset(8,2,spread=2);p,_=m.train(steps=20);before={k:v.copy() for k,v in p.items()}
        out,r=m.attack_pool(x,y,p,steps=4,restarts=2)
        self.assertLessEqual(r['candidate_pool_robust_accuracy'],m.evaluate(x,y,p)['accuracy'])
        self.assertLessEqual(r['candidate_pool_robust_accuracy'],r['fgsm_accuracy']);self.assertLessEqual(r['max_linf'],.2+1e-14)
        self.assertTrue(np.all((out>=0)&(out<=1)));self.assertTrue(np.all(np.diff(r['best_loss_trace'])>=-1e-14))
        self.assertEqual(r['candidates_per_image'],2+2*5)
        for key in p:assert_array_equal(p[key],before[key])

    def test_complete_run_distinguishes_augmentation_and_threat_robustness(self):
        r=m.demo();base=r['results']['center_trained'];aug=r['results']['shift_trained']
        self.assertEqual(aug['clean_shifted_distribution']['accuracy'],1);self.assertLess(base['clean_shifted_distribution']['accuracy'],.6)
        self.assertLess(aug['reference_normalized']['mean_ce'],base['reference_normalized']['mean_ce'])
        self.assertGreater(aug['attack']['fgsm_accuracy'],aug['attack']['candidate_pool_robust_accuracy'])
        self.assertEqual(aug['attack']['candidate_pool_robust_accuracy'],0)
        self.assertEqual(r['sequence_source_seed'],47);self.assertTrue(r['sequence_sources_are_centered'])

    def test_invalid_evaluation_configuration(self):
        x,y=m.dataset(2,1)
        for level in [0,4]:
            with self.assertRaises(ValueError):m.corruption(x,'noise',level,np.random.default_rng(1))
        with self.assertRaises(ValueError):m.corruption(x,'unknown',1,np.random.default_rng(1))
        with self.assertRaises(ValueError):m.flip_probability([[0]])
        with self.assertRaises(ValueError):m.flip_probability([[0,1]],'unknown')
        with self.assertRaises(ValueError):m.calibration([[1,2]],np.array([0]),0)
        with self.assertRaises(ValueError):m.attack_pool(x,y,m.initialize(),step_size=0)
        with self.assertRaises(ValueError):m.attack_pool(x,y,m.initialize(),restarts=0)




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

    def test_robustness_figure_uses_actual_attack_calibration_and_valid_sequence(self):
        import numpy as np
        from numpy.testing import assert_allclose
        m=globals()['m'];data=json.loads((ROOT/'public/examples/vision/vision-robustness/data.json').read_text())
        p,_=m.train(shift=True);x,y=m.dataset(80,29,spread=2);noise=m.corruption(x,'noise',3,np.random.default_rng(43));attack,result=m.attack_pool(x,y,p)
        for actual,wanted in zip(data['images'],[x,noise,attack]):assert_allclose(actual,wanted[0,:,:,0],rtol=1e-12,atol=1e-12)
        self.assertEqual(data['target'],int(y[0]));self.assertEqual(data['predictions'],[int(m.forward(v,p)[0][0].argmax()) for v in [x,noise,attack]])
        assert_allclose(data['best_loss_trace'],result['best_loss_trace'],rtol=1e-12,atol=1e-12);self.assertEqual(data['candidate_count'],41)
        source,_=m.dataset(80,47)
        for actual,dx in zip(data['sequence_images'],[-2,-1,0,1,2]):assert_allclose(actual,m.translate(source,0,dx)[0,:,:,0],rtol=0,atol=0)
        self.assertTrue(np.all((np.array(data['sequence_images'])>.5).sum(axis=(1,2))>=3))
        bins=m.calibration(m.forward(noise,p)[0],y)['nonempty_bins'];equivalent(self,data['calibration_bins'],bins);self.assertEqual(sum(row['count'] for row in bins),80)
        equivalent(self,data['results'],m.demo()['results'])

if __name__=='__main__':unittest.main()
