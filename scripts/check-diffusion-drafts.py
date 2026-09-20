"""Execute actual 012d MDX programs and check paired content; no prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1]; P=R/'editorial/pending-012'; D=P/'drafts-012d'; A=P/'preflight-012d'
MODULES={'ddpm':('ddpm','DDPM',10),'ddim':('ddim','DDIM',8),'score-matching':('score_matching','ScoreMatching',11),'score-sde':('score_sde','ScoreSDE',10)}
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('topic',choices=MODULES);parser.add_argument('--report',required=True,type=Path);args=parser.parse_args();assert not args.report.exists()
name,cls,count=MODULES[args.topic]; folder=D/args.topic; docs={}
for lang in ['en','zh']:
    raw=(folder/(lang+'.mdx')).read_text();front=re.match(r'^---\n(.*?)\n---\n',raw,re.S);assert front
    code=re.findall(r'```python\n(.*?)\n```',raw,re.S);assert len(code)==1
    docs[lang]=(json.loads(front[1]),raw,code[0]+'\n')
m=types.ModuleType(name); m.__file__=str(folder/'en.mdx')
exec(compile(docs['en'][2],m.__file__,'exec'),m.__dict__)
sys.modules[name]=m;sys.path.insert(0,str(A))
spec=importlib.util.spec_from_file_location('prototype_checks',A/'test_prototypes.py');tests=importlib.util.module_from_spec(spec);spec.loader.exec_module(tests)
assert getattr(tests,{'ddpm':'d','ddim':'i','score_matching':'m','score_sde':'s'}[name]) is m
spec=importlib.util.spec_from_file_location('comparison',R/'scripts/validate-tts-vocoders-prototypes.py');comparison=importlib.util.module_from_spec(spec);spec.loader.exec_module(comparison)
meta=json.loads((folder/'metadata.json').read_text())[args.topic]

class DraftChecks(unittest.TestCase):
    def test_actual_bilingual_program(self):
        self.assertEqual(docs['en'][2],docs['zh'][2]);self.assertEqual(docs['en'][2],(A/(name+'.py')).read_text())
    def test_identity_structure_and_navigation(self):
        ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(meta['prerequisites']+meta['related'])<=ids)
        for lang,(front,raw,_) in docs.items():
            self.assertEqual(front['topic'],args.topic);self.assertEqual(front['locale'],lang);self.assertEqual(front['review'],'written')
            self.assertEqual(front['sources'],[s['id'] for s in meta['sources']]);self.assertGreaterEqual(len(front['sources']),2)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',raw),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(raw.count('<strong>Answer:</strong>' if lang=='en' else '<strong>答案：</strong>'),4)
            self.assertFalse(re.search('[\u200b\u200c\u200d\ufeff]',raw));self.assertNotIn('@@',raw)
            for target in re.findall(r'\]\(/'+lang+r'/wiki/([^/]+)/\)',raw):self.assertTrue((R/f'src/content/articles/{lang}/{target}.mdx').exists() or (D/target/(lang+'.mdx')).exists(),target)
    def test_equations_and_references(self):
        formulas=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[l][1],re.M|re.S) for l in ['en','zh']]
        self.assertEqual(*formulas);self.assertEqual(len(formulas[0]),count);refs=[]
        for lang in ['en','zh']:
            text=re.sub(r'```.*?```','',docs[lang][1],flags=re.S)
            references=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M))
            self.assertEqual(set(references),set(re.findall(r'\]\[([^\]]+)\]',text)))
            self.assertEqual(set(references.values()),{s['url'] for s in meta['sources']});refs.append(references)
        self.assertEqual(*refs)
    def test_reproduced_output(self):
        run=subprocess.run([sys.executable,'-c',docs['en'][2]],capture_output=True,text=True)
        self.assertEqual(run.returncode,0,run.stderr)
        comparison.compare(json.loads(run.stdout),json.loads((A/(name+'.stdout.json')).read_text()),name)


class ArticleCalculations(unittest.TestCase):
    def test_displayed_calculations(self):
        out=m.demo()
        if name=='ddpm':
            np.testing.assert_allclose([out['training_mse'][0],out['training_mse'][-1]],[1,.2924168646064641],atol=1e-12,rtol=0)
            np.testing.assert_allclose([out['reverse'][key][1] for key in ['posterior','beta','exact-gaussian']],[.2785386372991948,.36098205618234586,.36],atol=1e-12,rtol=0)
            np.testing.assert_allclose(out['standard_prior_moments'],[.6926850273345079,.2786085263768731],atol=1e-12,rtol=0)
        elif name=='ddim':
            np.testing.assert_allclose([out['steps']['16'][key][1] for key in ['eta0','eta1']],[.16493974378763432,.1499314206937436],atol=1e-12,rtol=0)
            self.assertEqual(out['deterministic_seed_error'],0)
            self.assertGreater(out['deterministic_output_variance'],.16)
        elif name=='score_matching':
            np.testing.assert_allclose(out['parameters'],[.702753917385173,-.9987707544289982,.3405360428744645],atol=1e-12,rtol=0)
            np.testing.assert_allclose(out['dsm_minus_implicit'],[3.125,3.125],atol=1e-12,rtol=0)
            self.assertAlmostEqual(out['objective'][-1],-1.1197596484409384)
        else:
            np.testing.assert_allclose(out['convergence']['128']['sde_moments'],[.698424663283287,.3743282019964686],atol=1e-12,rtol=0)
            self.assertLess(out['convergence']['128']['ode_max_error'],3.1e-8)
            self.assertAlmostEqual(out['wrong_noiseless_reverse_variance'],.0024018614906617247)
    def test_exercise_answers(self):
        if name=='ddpm':
            beta,alpha,_,_=m.schedule();self.assertAlmostEqual(beta[0],.02);self.assertAlmostEqual(np.sqrt(alpha[0]),np.sqrt(.98))
            c0,cx,var=m.coefficients();np.testing.assert_allclose([c0[0],cx[0],var[0]],[1,0,0],atol=1e-14)
            self.assertGreater(m.reverse_parameters(m.optimal(),'exact-gaussian')[2][0],0)
        elif name=='ddim':
            a=np.exp(-5);v=a*.36+1-a
            self.assertAlmostEqual(m.moments(1)[1],a*.36**2/v)
            x=np.array([-.2,.4,.9]);np.testing.assert_array_equal(m.sample(x,16,0,seed=1),m.sample(x,16,0,seed=99))
            self.assertGreater(np.var(m.sample(x,16,0)),0)
        elif name=='score_matching':
            self.assertAlmostEqual(1/(2*.4**2),3.125)
            self.assertEqual((-3)**2/6,1.5);self.assertEqual((-3)**2/6-3,-1.5)
            theta=np.array([.4,-.2,.3]);self.assertAlmostEqual(m.denoising(theta)[0]-m.objective(theta,.4)[0],3.125)
        else:
            h=.01;self.assertAlmostEqual(m.BETA*h,.02);self.assertAlmostEqual((np.sqrt(m.BETA)*h)**2,.0002)
            self.assertGreater(np.sqrt(m.BETA*h),np.sqrt(m.BETA)*h)
            mean,var=m.marginal(0);self.assertAlmostEqual(mean,.7);self.assertAlmostEqual(var,.36)

suite=unittest.TestSuite()
for c in [getattr(tests,cls),DraftChecks,ArticleCalculations]:suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(c))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=count,executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX program, independent calculations and bilingual structure; not publication or independent human review',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
