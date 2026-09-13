"""Run 011n checks against the actual MDX program, never a prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011n';A=P/'preflight-011n'
MODULES={'music-information-retrieval':'mir','music-generation':'generation'};FORMULAS={'mir':8,'generation':10}
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('topic',choices=MODULES);parser.add_argument('--report',required=True,type=Path);args=parser.parse_args();assert not args.report.exists()
name=MODULES[args.topic];folder=D/args.topic;docs={}
for lang in ['en','zh']:
    raw=(folder/(lang+'.mdx')).read_text();front=re.match(r'^---\n(.*?)\n---\n',raw,re.S);assert front
    code=re.findall(r'```python\n(.*?)\n```',raw,re.S);assert len(code)==1
    docs[lang]=(json.loads(front[1]),raw,code[0]+'\n')
meta=json.loads((folder/'metadata.json').read_text())[args.topic]
m=types.ModuleType(name);m.__file__=str(folder/'en.mdx');exec(compile(docs['en'][2],m.__file__,'exec'),m.__dict__)
spec=importlib.util.spec_from_file_location('prototype_checks',A/'test_prototypes.py');tests=importlib.util.module_from_spec(spec);spec.loader.exec_module(tests)
setattr(tests,name,m) # Every selected prototype test resolves the actual extracted MDX module.
cs=importlib.util.spec_from_file_location('comparison',R/'scripts/validate-tts-vocoders-prototypes.py');comparison=importlib.util.module_from_spec(cs);cs.loader.exec_module(comparison)
class DraftChecks(unittest.TestCase):
    def test_bilingual_program_exact(self):
        self.assertEqual(docs['en'][2],docs['zh'][2]);self.assertEqual(docs['en'][2],(A/(name+'.py')).read_text())
    def test_identity_links_sources_and_exercises(self):
        ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(meta['prerequisites']+meta['related'])<=ids)
        for lang,(front,raw,_) in docs.items():
            self.assertEqual(front['topic'],args.topic);self.assertEqual(front['locale'],lang);self.assertEqual(front['review'],'written')
            self.assertEqual(front['sources'],[s['id'] for s in meta['sources']]);self.assertGreaterEqual(len(front['sources']),2)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',raw),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(raw.count('**Answer:**' if lang=='en' else '<strong>答案：</strong>'),4)
            self.assertFalse(re.search('[\u200b\u200c\u200d\ufeff]',raw),'Invisible character in article')
            for target in re.findall(r'\]\(/'+lang+r'/wiki/([^/]+)/\)',raw):self.assertTrue((R/f'src/content/articles/{lang}/{target}.mdx').exists(),target)
    def test_equations_and_citations(self):
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[l][1],re.M|re.S) for l in ['en','zh']]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS[name]);references=[]
        for lang in ['en','zh']:
            text=re.sub(r'```.*?```','',docs[lang][1],flags=re.S);refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M))
            self.assertEqual(set(refs),set(re.findall(r'\]\[([^\]]+)\]',text)));self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']});references.append(refs)
        self.assertEqual(*references)
    def test_output_snapshot(self):comparison.compare(m.demo(),json.loads((A/(name+'.stdout.json')).read_text()))
class ArticleExamples(unittest.TestCase):
    def test_displayed_numbers(self):
        d=m.demo()
        if name=='mir':
            self.assertEqual(d['aligned']['shift'],10);self.assertEqual((d['aligned']['start'],d['aligned']['end']),(3,8));self.assertAlmostEqual(d['aligned']['cost'],2.9494273623420497e-7,places=11)
            self.assertAlmostEqual(d['aligned']['cost_per_query_frame'],7.373568405855124e-8,places=11);self.assertAlmostEqual(d['octave_chroma_distance'],.0010573602637704807,places=10)
            self.assertEqual(d['evaluation']['ap'],1);self.assertEqual(d['ranking'][0],'transposed_stretched')
        else:
            self.assertEqual(d['parameter_count'],143);self.assertAlmostEqual(d['training']['first'],2.157082199278487);self.assertAlmostEqual(d['training']['last'],.9719227476165504)
            self.assertEqual(d['samples']['0'][:8],[0,3,0,8,0,3,3,3]);self.assertEqual(d['samples']['1'][:8],[0,2,0,8,0,2,4,4]);self.assertEqual(len(d['delay_layout']),6)
    def test_exercise_answers(self):
        if name=='mir':
            np.testing.assert_array_equal(m.pool_power([[1,0],[0,1]],[440,880])[:,9],[1,1])
            r=m.subsequence(np.zeros((3,4)));self.assertEqual(r['path'],[(0,0),(1,0),(2,0)])
            pulses=np.zeros(64);pulses[::8]=1;t=m.periodicity(pulses,16);self.assertEqual(t['bpm'][7],120);self.assertEqual(t['bpm'][15],60);self.assertEqual(t['overlap_normalized'][7],t['overlap_normalized'][15])
            self.assertAlmostEqual(m.average_precision(['a','b','c','d'],{'a','c'})['ap'],5/6);self.assertIsNone(m.average_precision(['a'],set())['ap'])
        else:
            r=m.note_events([0,8,3]);self.assertEqual([(x['pitch'],x['start'],x['end']) for x in r],[(60,0,.25),(64,.5,.75)])
            self.assertEqual(m.demo()['causal_prefix_error'],0);layout=m.delay_pack(np.zeros((4,3),int));self.assertEqual(layout.shape,(6,3))
            with self.assertRaises(ValueError):m.delay_unpack(layout[:4],4)
            joint=np.array([[.5,0],[0,.5]]);q=np.outer(joint.sum(axis=1),joint.sum(axis=0));self.assertEqual(q[joint==0].sum(),.5)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(tests.MIRTests if name=='mir' else tests.GenerationTests));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=FORMULAS[name],executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX math, program, bilingual structure and reference checks; not publication, human review or rendered-page acceptance',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
