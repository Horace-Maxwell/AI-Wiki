"""Execute actual 012a MDX programs and check paired content; no prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1]; P=R/'editorial/pending-012'; D=P/'drafts-012a'; A=P/'preflight-012a'
MODULES={'pixelcnn':('pixelcnn','PixelCNN',9),'elbo':('elbo','ELBO',10),'reparameterization':('reparameterization','Reparameterization',9),'variational-autoencoders':('vae','VAE',9)}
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
assert getattr(tests,{'pixelcnn':'p','elbo':'e','reparameterization':'r','vae':'v'}[name]) is m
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
            self.assertEqual(raw.count('**Answer:**' if lang=='en' else '<strong>答案：</strong>'),4)
            self.assertFalse(re.search('[\u200b\u200c\u200d\ufeff]',raw));self.assertNotIn('@@',raw)
            for target in re.findall(r'\]\(/'+lang+r'/wiki/([^/]+)/\)',raw):self.assertTrue((R/f'src/content/articles/{lang}/{target}.mdx').exists(),target)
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
    def test_displayed_training_or_moments(self):
        a=m.demo()
        if name=='pixelcnn':
            np.testing.assert_allclose([a['nats_per_image'][0],a['nats_per_image'][-1],a['target_entropy_nats'],a['bits_per_pixel'][-1]],[4.185528,2.718718,2.710494,.653713],atol=5e-7,rtol=0)
            self.assertEqual(sum(w.size-int(np.broadcast_to(mask[:,:,None,None],w.shape).sum()) for w,mask in [(m.unpack(m.initial())[0],m.MASK_A),(m.unpack(m.initial())[2],m.MASK_B)]),26)
        elif name=='vae':
            b=a['analytic'];np.testing.assert_allclose([a['exact_quadrature_loss'][0],a['exact_quadrature_loss'][-1],b['reconstruction_nll'],b['kl_prior'],b['marginal_nll'],b['posterior_kl'],a['fixed_seed_mc_negative_elbo']],[3.465322,1.691041,.745127,.945914,1.690697,.000343866,1.672002],atol=5e-7,rtol=0)
            self.assertAlmostEqual(np.var(m.DATA),1.72)
        elif name=='elbo':
            b=a['loose'];np.testing.assert_allclose([b['log_evidence'],b['elbo'],b['gap']],[-.693147,-.916291,.223144],atol=5e-7,rtol=0)
        else:
            b=a['exact'];np.testing.assert_allclose(b['path_variance'],[2.195247,4.187703],atol=5e-7,rtol=0);np.testing.assert_allclose(b['score_variance'],[20.767667,50.272817],atol=5e-7,rtol=0)
            np.testing.assert_allclose(b['mean_baseline_score_variance'],[11.968116,34.648373],atol=5e-7,rtol=0)
    def test_exercise_answers(self):
        if name=='elbo':
            self.assertAlmostEqual(m.gaussian(mean=.8,variance=1)['gap'],1.1952810437829497)
            self.assertAlmostEqual(m.discrete([.1,.4],[1,0])['gap'],np.log(5));self.assertEqual(.5**2,.25)
        elif name=='vae':
            self.assertAlmostEqual(m.analytic([1,0,0,0,np.log(4),0])['kl_prior'],.8068528194400547)
            a=m.analytic([1,0,.8,0,np.log(.2),0],[1]);self.assertAlmostEqual(a['posterior_kl'],0);self.assertEqual(1+m.TAU2,1.25)
        elif name=='pixelcnn':
            self.assertAlmostEqual(m.objective(np.zeros(61))[0],4.1588830833596715);self.assertNotIn((3,4),m.receptive(20));self.assertTrue(np.allclose(m.density(np.zeros(61)),1/64))
        else:
            a=m.exact(mu=0,rho=0,target=0);self.assertEqual(a['path_variance'],[4,8]);self.assertEqual(a['score_variance'],[15,74]);self.assertAlmostEqual(.3*.7,.21)
            self.assertEqual(m.bernoulli()['same_batch_mean_baseline_expectation'],.5)

suite=unittest.TestSuite()
for c in [getattr(tests,cls),DraftChecks,ArticleCalculations]:suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(c))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=count,executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX program, independent calculations and bilingual structure; not publication or independent human review',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
