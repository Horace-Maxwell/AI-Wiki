"""Run 011o checks against the actual MDX program, never a prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011o';A=P/'preflight-011o'
MODULES={'generative-models':'generative','autoregressive-models':'autoregressive'};FORMULAS={'generative':9,'autoregressive':10}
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
        if name=='generative':
            self.assertAlmostEqual(d['metrics']['independent']['nll'],np.log(8));self.assertAlmostEqual(d['metrics']['independent']['kl'],np.log(4));self.assertEqual(d['metrics']['independent']['valid_mass'],.25)
            self.assertAlmostEqual(d['mixture']['distribution'][0],.42875);self.assertAlmostEqual(d['metrics']['latent_mixture']['valid_mass'],.8575);self.assertAlmostEqual(d['metrics']['latent_mixture']['nll'],.8468812805019874)
            self.assertIsNone(d['metrics']['memorizer']['nll']);self.assertTrue(d['metrics']['memorizer']['support_failure']);self.assertAlmostEqual(d['high_dimensional']['excess_nll_per_dimension'],.03597789207803196)
        else:
            extreme={k:np.full_like(v,20) for k,v in m.initialize().items()};r=m.objective(m.all_states(),extreme);self.assertTrue(np.any(r['probabilities']==1));self.assertTrue(np.isfinite(r['log_joint']).all())
            self.assertEqual(d['parameter_count'],74);self.assertEqual(sum(d['active_weights'].values())+10,40);self.assertEqual(d['causal_error'],0)
            self.assertAlmostEqual(d['total'],1);self.assertAlmostEqual(d['reversed_total'],1);self.assertAlmostEqual(d['training']['first'],2.7721572985761216);self.assertAlmostEqual(d['training']['last'],1.6702760782392034)
    def test_exercise_answers(self):
        if name=='generative':
            d=m.demo();self.assertEqual(d['metrics']['memorizer']['total_variation'],.5);self.assertEqual(d['metrics']['memorizer']['valid_mass'],1)
            self.assertAlmostEqual(.75**3/(.75**3+.25**3),27/28);self.assertAlmostEqual(1/28,.03571428571428571)
            r=m.fit_mixture(d['truth'],steps=1);np.testing.assert_allclose(r['theta'],[[.05]*3,[.95]*3]);self.assertAlmostEqual(m.high_dimensional_mix()['valid_sample_mass'],.01)
        else:
            mask,degree,hidden=m.masks();self.assertTrue(mask['w'][1,1]);self.assertFalse(mask['v'][1,1]);self.assertTrue(mask['v'][1,2]);self.assertEqual(sum(x.size-int(x.sum()) for x in mask.values()),34)
            self.assertGreater(m.leaky_identity(4)['total'],14);self.assertLess(m.leaky_identity(4)['per_row_reconstruction_nll'],.08)
            d=m.demo();self.assertGreater(np.max(abs(np.array(d['distribution'])-d['reversed_distribution'])),.01)
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(tests.GenerativeTests if name=='generative' else tests.AutoregressiveTests));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=FORMULAS[name],executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX math, program, bilingual structure and reference checks; not publication, human review or rendered-page acceptance',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
