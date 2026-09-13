"""Execute actual 012b MDX programs and check paired content; no prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1]; P=R/'editorial/pending-012'; D=P/'drafts-012b'; A=P/'preflight-012b'
MODULES={'vqvae':('vqvae','VQVAE',7),'gans':('gan','GAN',7),'gan-training':('gan_training','Training',7),'wgan':('wgan','Wasserstein',7)}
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
assert getattr(tests,{'vqvae':'v','gan':'g','gan_training':'t','wgan':'w'}[name]) is m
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
        if name=='vqvae':
            np.testing.assert_allclose([out['initial_reconstruction'],out['final_reconstruction']],[.018333,.013352],atol=5e-7,rtol=0)
            np.testing.assert_allclose(out['decoded_codebook'],[-1.106195,-.060017,.906013],atol=5e-7,rtol=0)
        elif name=='gan':
            np.testing.assert_allclose([out['final_mean'],out['final_variance']],[.5,.48],atol=1e-7,rtol=0)
            np.testing.assert_allclose(out['generator'],[1.2,.5],atol=1e-7,rtol=0)
        elif name=='gan_training':
            np.testing.assert_allclose(out['runs']['damped']['spectral_radius'],np.sqrt(.91),atol=1e-12)
            a=out['modes']['matched']
            np.testing.assert_allclose([a['non_saturating_loss'],a['best_response_loss']],[.308093,.105361],atol=5e-7,rtol=0)
        else:
            np.testing.assert_allclose(out['minimum_lagging_gap'],-.236000,atol=5e-7,rtol=0)
            self.assertEqual(out['same_mean_example']['w1'],1.)
    def test_exercise_answers(self):
        if name=='vqvae':
            self.assertAlmostEqual(m.code_prior([0,0,2,2])[1],2.)
            self.assertAlmostEqual(np.log(3),1.0986122886681098)
            p=m.INITIAL.copy();p[:2]=[0.,.82]
            self.assertEqual(m.forward(p)['quantized'][0],1.)
            p[1]=.83;self.assertEqual(m.forward(p)['quantized'][0],1.)
        elif name=='gan':
            self.assertAlmostEqual(m.optimal_discriminator([.75,.25],[.25,.75])[0],.75)
            self.assertAlmostEqual(m.finite_game([1,0],[0,1])[0],0.)
            self.assertAlmostEqual(m.finite_game([.5,.5],[.5,.5])[0],-np.log(4))
            z,w=m.quadrature();self.assertAlmostEqual(w@((1.2*z)**2),.48)
        elif name=='gan_training':
            np.testing.assert_allclose(m.trajectory('simultaneous',1)[-1],[1,.1])
            self.assertAlmostEqual(np.sum(m.trajectory('simultaneous',1)[-1]**2),1.01)
            a=m.mode_diagnostics([.5,.5],[1,0],[.9,.6]);self.assertEqual(a['population_coverage'],.5)
            np.testing.assert_allclose(.99**16,.851458,atol=5e-7,rtol=0)
        else:
            self.assertEqual(m.transport([0],[1],[2],[1])[0],2.)
            a=m.soft_linear_critic();np.testing.assert_allclose([a['weight'],a['gap'],a['penalized']],[-1.1,2.2,2.1])
            self.assertAlmostEqual(10*(abs(a['weight'])-1)**2,.1)

suite=unittest.TestSuite()
for c in [getattr(tests,cls),DraftChecks,ArticleCalculations]:suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(c))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=count,executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX program, independent calculations and bilingual structure; not publication or independent human review',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
