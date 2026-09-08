"""Check the two 010x drafts and run numerical tests against MDX-extracted code.

Original preflight source is compared byte-for-byte; it is not the executed module.
This is draft evidence, not a production review or browser acceptance.
"""
from pathlib import Path
import hashlib, importlib, json, math, re, sys, time, types, unittest

ROOT=Path(__file__).resolve().parents[1]
PENDING=ROOT/'editorial/pending-010'
PREFLIGHT=PENDING/'preflight-010x'
TOPICS={'visual-data-augmentation':('visual_augmentation','augmentation-output.json'),
        'vision-robustness':('vision_robustness','robustness-output.json')}
ANCHORS=['intuition','theory','implementation','limitations','exercises','research']
DOCS={};MODULES={}
for topic,(module_name,_) in TOPICS.items():
    DOCS[topic]={}
    for locale in ['en','zh']:
        path=PENDING/topic/f'{locale}.mdx';text=path.read_text()
        front=re.match(r'^---\n(.*?)\n---\n',text,re.S)
        if not front:raise ValueError(f'Missing frontmatter: {path}')
        code=re.findall(r'```python\n(.*?)\n```',text,re.S)
        if len(code)!=1:raise ValueError(f'Expected one complete program: {path}')
        DOCS[topic][locale]=(json.loads(front[1]),text,code[0]+'\n')
    module=types.ModuleType(module_name)
    module.__file__=str(PENDING/topic/'en.mdx')
    exec(compile(DOCS[topic]['en'][2],module.__file__,'exec'),module.__dict__)
    MODULES[topic]=module
    sys.modules[module_name]=module
sys.path.insert(0,str(PREFLIGHT))

def nested_equal(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key,value in a.items():nested_equal(case,value,b[key])
    elif isinstance(a,list):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):nested_equal(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)


class DraftChecks(unittest.TestCase):
    def test_programs_are_complete_identical_and_match_verified_preflight(self):
        for topic,(name,_) in TOPICS.items():
            self.assertEqual(DOCS[topic]['en'][2],DOCS[topic]['zh'][2])
            self.assertEqual(DOCS[topic]['en'][2],(PREFLIGHT/f'{name}.py').read_text())
            self.assertIn("if __name__=='__main__':",DOCS[topic]['en'][2])

    def test_shared_equations_and_six_anchors(self):
        for topic,docs in DOCS.items():
            equations=[]
            for locale,(_,text,_) in docs.items():
                self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),ANCHORS)
                eq=re.findall(r'^\$\$\n(.*?)\n\$\$$',text,re.S|re.M)
                self.assertGreaterEqual(len(eq),12);equations.append(eq)
            self.assertEqual(*equations)

    def test_references_metadata_and_internal_targets(self):
        ids={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        for topic,docs in DOCS.items():
            meta=json.loads((PENDING/topic/'metadata.json').read_text())[topic]
            for key in ['prerequisites','related']:
                self.assertTrue(set(meta[key])<=ids)
            source_ids=[s['id'] for s in meta['sources']]
            urls={s['url'] for s in meta['sources']}
            for locale,(front,text,_) in docs.items():
                self.assertEqual(front['topic'],topic);self.assertEqual(front['locale'],locale)
                self.assertEqual(front['review'],'checked' if (PENDING/topic/'sha256.json').exists() else 'written');self.assertEqual(front['sources'],source_ids)
                body=re.sub(r'```.*?```','',text,flags=re.S)
                definitions=dict(re.findall(r'^\[([^\]]+)\]: (\S+)$',body,re.M))
                citations=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
                self.assertEqual(citations,set(definitions));self.assertEqual(set(definitions.values()),urls)
                for lang,target in re.findall(r'\]\(/(en|zh)/wiki/([^/]+)/\)',body):
                    self.assertEqual(lang,locale);self.assertIn(target,ids)
                    self.assertTrue((ROOT/f'src/content/articles/{lang}/{target}.mdx').exists() or target in TOPICS)
                for lang,target in re.findall(r'\]\(/(en|zh)/catalogue/\?q=([^\)]+)\)',body):
                    self.assertEqual(lang,locale);self.assertIn(target,ids)

    def test_four_explained_exercises_and_no_unexpanded_template(self):
        for docs in DOCS.values():
            for locale,(_,text,_) in docs.items():
                exercises=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
                self.assertEqual(re.findall(r'^([1-4])\. ',exercises,re.M),['1','2','3','4'])
                self.assertEqual(exercises.count('<strong>Answer:</strong>' if locale=='en' else '<strong>答案：</strong>'),4)
                self.assertNotIn('@@PROGRAM@@',text)
                if locale=='zh':self.assertNotIn('**',re.sub(r'```.*?```','',text,flags=re.S))

    def test_recorded_outputs_from_mdx_programs_with_float_tolerance(self):
        def compare(actual,expected,path=''):
            if isinstance(expected,dict):
                self.assertEqual(set(actual),set(expected),path)
                for key,value in expected.items():compare(actual[key],value,path+'.'+key)
            elif isinstance(expected,list):
                self.assertEqual(len(actual),len(expected),path)
                for i,value in enumerate(expected):compare(actual[i],value,path+f'[{i}]')
            elif isinstance(expected,float):self.assertTrue(math.isclose(actual,expected,rel_tol=1e-12,abs_tol=1e-12),(path,actual,expected))
            else:self.assertEqual(actual,expected,path)
        for topic,(_,output) in TOPICS.items():
            compare(MODULES[topic].demo(),json.loads((PREFLIGHT/output).read_text()),topic)




    def test_augmentation_figure_uses_actual_images_and_half_open_annotations(self):
        import numpy as np
        from numpy.testing import assert_allclose,assert_array_equal
        m=MODULES['visual-data-augmentation'];data=json.loads((ROOT/'public/examples/vision/visual-data-augmentation/data.json').read_text())
        original,labels=m.dataset(40,11);x=original[0]
        expected=[x,m.translate(original[:1],1,1)[0],np.rot90(x,axes=(0,1)),m.mixed_views(original[:1],np.random.default_rng(67))[0]]
        for actual,wanted in zip(data['images'],expected):assert_allclose(actual,wanted[:,:,0],rtol=1e-12,atol=1e-12)
        self.assertEqual(data['view_labels'],[0,0,1,0])
        annotation=data['annotation'];mask=(x[:,:,0]>.5).astype(int);assert_array_equal(annotation['mask'],mask)
        assert_array_equal(annotation['box'],[3,1,4,6]);assert_array_equal(annotation['flipped_box'],[4,1,5,6])
        assert_array_equal(annotation['flipped_mask'],mask[:,::-1]);assert_allclose(annotation['flipped'],x[:,::-1,0],rtol=0,atol=0)
        nested_equal(self,data['results'],m.demo()['results'])

    def test_robustness_figure_uses_actual_attack_calibration_and_valid_sequence(self):
        import numpy as np
        from numpy.testing import assert_allclose
        m=MODULES['vision-robustness'];data=json.loads((ROOT/'public/examples/vision/vision-robustness/data.json').read_text())
        p,_=m.train(shift=True);x,y=m.dataset(80,29,spread=2);noise=m.corruption(x,'noise',3,np.random.default_rng(43));attack,result=m.attack_pool(x,y,p)
        for actual,wanted in zip(data['images'],[x,noise,attack]):assert_allclose(actual,wanted[0,:,:,0],rtol=1e-12,atol=1e-12)
        self.assertEqual(data['target'],int(y[0]));self.assertEqual(data['predictions'],[int(m.forward(v,p)[0][0].argmax()) for v in [x,noise,attack]])
        assert_allclose(data['best_loss_trace'],result['best_loss_trace'],rtol=1e-12,atol=1e-12);self.assertEqual(data['candidate_count'],41)
        source,_=m.dataset(80,47)
        for actual,dx in zip(data['sequence_images'],[-2,-1,0,1,2]):assert_allclose(actual,m.translate(source,0,dx)[0,:,:,0],rtol=0,atol=0)
        self.assertTrue(np.all((np.array(data['sequence_images'])>.5).sum(axis=(1,2))>=3))
        bins=m.calibration(m.forward(noise,p)[0],y)['nonempty_bins'];nested_equal(self,data['calibration_bins'],bins);self.assertEqual(sum(row['count'] for row in bins),80)
        nested_equal(self,data['results'],m.demo()['results'])

    def test_responsive_figures_bind_code_and_accessible_labels(self):
        import xml.etree.ElementTree as ET
        for topic,docs in DOCS.items():
            folder=ROOT/'public/examples/vision'/topic;data=json.loads((folder/'data.json').read_text())
            self.assertEqual(data['programSHA256'],hashlib.sha256(docs['en'][2].encode()).hexdigest())
            for locale,(_,text,_) in docs.items():
                self.assertEqual(text.count('<figure>'),1)
                self.assertIn(f'srcSet="/examples/vision/{topic}/{locale}-mobile.svg"',text)
                self.assertIn(f'src="/examples/vision/{topic}/{locale}.svg"',text)
                for suffix in ['', '-mobile']:
                    svg=ET.parse(folder/f'{locale}{suffix}.svg').getroot();self.assertEqual(svg.attrib['role'],'img')
                    self.assertEqual(svg.attrib['aria-labelledby'],'title desc')
                    for tag in ['title','desc']:self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)
                    visible=' '.join(node.text or '' for node in svg.findall('{http://www.w3.org/2000/svg}text'))
                    if topic=='vision-robustness':
                        self.assertNotIn('MSE',visible);self.assertIn('逐图最高损失的均值' if locale=='zh' else 'Mean of per-image maxima',visible)

    def test_hand_calculated_exercise_answers(self):
        self.assertAlmostEqual(-math.log(.01),4.605170185988091)
        model=MODULES['vision-robustness']
        self.assertAlmostEqual(model.corruption_errors([[.1,.2],[.4,.6]],[[.2,.8],[.1,.2]])['mean_ce'],(.3+10/3)/2)
        result=model.calibration([[0.,0.],[0.,0.]],model.np.array([0,1]))
        self.assertEqual(result['ece'],0);self.assertEqual(result['accuracy'],.5);self.assertEqual(result['brier_sum_over_classes'],.5)

if __name__=='__main__':
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks)])
    for name in ['test_visual_augmentation','test_vision_robustness']:
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module(name)))
    started=time.perf_counter();result=unittest.TextTestRunner(verbosity=1).run(suite)
    if '--report' in sys.argv:
        paths=[Path(__file__),PREFLIGHT/'test_visual_augmentation.py',PREFLIGHT/'test_vision_robustness.py']
        for topic in TOPICS:
            paths.extend([PENDING/topic/'en.mdx',PENDING/topic/'zh.mdx',PENDING/topic/'metadata.json'])
            paths.extend(sorted((ROOT/'public/examples/vision'/topic).glob('*')))
        paths.extend([ROOT/'scripts/render-vision-examples.py',ROOT/'scripts/check-vision-figures.mjs'])
        report={'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'seconds':time.perf_counter()-started,'execution':'MDX-extracted English modules; both locales byte-equal; existing 32 numerical tests bound to extracted modules','limits':'Draft checks only; no browser, publication, independent human review, or complete-paper review','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
        (PENDING/'draft-validation-010x.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    sys.exit(0 if result.wasSuccessful() else 1)
