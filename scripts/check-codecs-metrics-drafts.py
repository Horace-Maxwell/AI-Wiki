"""Run 011m checks against the actual MDX program, never a prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011m';A=P/'preflight-011m'
MODULES={'neural-audio-codecs':'codec','speech-metrics':'metrics'};FORMULAS={'codec':8,'metrics':7}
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
        if name=='codec':
            self.assertAlmostEqual(d['training']['first'],.16636833282361252);self.assertAlmostEqual(d['training']['last'],.0465890376549014)
            self.assertAlmostEqual(d['training']['history'][1],.1746097857,places=8)
            self.assertEqual(d['protocol']['model_bytes'],192)
            for layer,expected in [('1',(20,10000,4000)),('2',(28,14000,8000))]:
                row=d['rates'][layer];self.assertEqual((row['packet_bytes'],row['packet_bps'],row['nominal_bps']),expected)
        else:
            s=d['corpus']['summary'];self.assertEqual(s['a']['pooled_wer'],.1);self.assertEqual(s['b']['pooled_wer'],.3)
            self.assertEqual(s['a']['macro_wer'],.5);self.assertAlmostEqual(s['b']['macro_wer'],1/6)
            np.testing.assert_allclose(d['bootstrap']['percentile_95'],[-.3233333333333333,.91]);np.testing.assert_allclose(d['ratings']['paired_mean_delta'],[-2/3,1,-2/3])
    def test_exercise_answers(self):
        if name=='codec':
            self.assertEqual(24000/320*8*np.log2(1024),6000)
            p=m.pack(np.zeros((32,1),int),128,b'abcd');self.assertEqual(len(p),20);self.assertEqual(len(p)*8/.016,10000)
            d=m.demo()['latent_vs_decoded'];np.testing.assert_allclose(d['latent_mse'],[.5,.145]);np.testing.assert_allclose(d['decoded_mse'],[.5,12.52])
            model=dict(encoder=np.eye(4,2),decoder=np.eye(2,4),books=np.zeros((2,4,2)));model['books'][:,1:]=4
            self.assertAlmostEqual(m.objective([.2,.1,0,0],model,beta=0)['gradient']['encoder'][0,0],-.02)
        else:
            r=m.align('','invented extra words');self.assertIsNone(r['wer']);self.assertEqual(r['counts']['I'],3)
            e=m.envelope_component([1,2,3,4],[2,4,6,8]);self.assertEqual(e['alpha'],.5);self.assertAlmostEqual(e['score'],1)
            s=m.demo()['bootstrap']['percentile_95'];self.assertLess(s[0],0);self.assertGreater(s[1],0)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(tests.CodecTests if name=='codec' else tests.MetricsTests));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=FORMULAS[name],executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX math, program, bilingual structure and reference checks; not publication, human review or rendered-page acceptance',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
