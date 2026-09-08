"""Check the two 010w drafts and run numerical tests against MDX-extracted code.

Original preflight source is compared byte-for-byte; it is not the executed module.
This is draft evidence, not a production review or browser acceptance.
"""
from pathlib import Path
import hashlib, importlib, json, math, re, sys, time, types, unittest

ROOT=Path(__file__).resolve().parents[1]
PENDING=ROOT/'editorial/pending-010'
PREFLIGHT=PENDING/'preflight-010w'
TOPICS={'super-resolution':('super_resolution','sr-output.json'),
        'image-restoration':('image_restoration','restoration-output.json')}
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
                self.assertEqual(front['review'],'written');self.assertEqual(front['sources'],source_ids)
                body=re.sub(r'```.*?```','',text,flags=re.S)
                definitions=dict(re.findall(r'^\[([^\]]+)\]: (\S+)$',body,re.M))
                citations=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
                self.assertEqual(citations,set(definitions));self.assertEqual(set(definitions.values()),urls)
                for lang,target in re.findall(r'\]\(/(en|zh)/wiki/([^/]+)/\)',body):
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

    def test_hand_calculated_exercise_answers(self):
        self.assertAlmostEqual(-10*math.log10((.01+.0001)/2),22.967086218813386)
        self.assertAlmostEqual((.2+3*.6)/4,.5)

if __name__=='__main__':
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks)])
    for name in ['test_super_resolution','test_image_restoration']:
        suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module(name)))
    started=time.perf_counter();result=unittest.TextTestRunner(verbosity=1).run(suite)
    if '--report' in sys.argv:
        paths=[Path(__file__),PREFLIGHT/'test_super_resolution.py',PREFLIGHT/'test_image_restoration.py']
        for topic in TOPICS:paths.extend([PENDING/topic/'en.mdx',PENDING/topic/'zh.mdx',PENDING/topic/'metadata.json'])
        report={'status':'passed' if result.wasSuccessful() else 'failed','tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'seconds':time.perf_counter()-started,'execution':'MDX-extracted English modules; both locales byte-equal; existing 31 numerical tests bound to extracted modules','limits':'Draft checks only; no browser, publication, independent human review, or complete-paper review','files':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}
        (PENDING/'draft-validation-010w.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    sys.exit(0 if result.wasSuccessful() else 1)
