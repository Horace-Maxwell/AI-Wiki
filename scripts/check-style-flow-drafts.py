"""Execute actual 012c MDX programs and check paired content; no prototype fallback."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,re,sys,types,unittest,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1]; P=R/'editorial/pending-012'; D=P/'drafts-012c'; A=P/'preflight-012c'
MODULES={'normalizing-flows':('normalizing_flows','NormalizingFlows',8),'realnvp':('realnvp','RealNVP',7),'stylegan':('stylegan','StyledGenerator',8)}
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
assert getattr(tests,{'normalizing_flows':'n','realnvp':'r','stylegan':'s'}[name]) is m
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
        if name=='normalizing_flows':
            np.testing.assert_allclose([out['initial_nll'],out['final_nll']], [1.57343794055,1.46442513250],atol=1e-10,rtol=0)
            np.testing.assert_allclose(out['fit'],[.342378217896,-.242637329241],atol=1e-11,rtol=0)
        elif name=='realnvp':
            np.testing.assert_allclose([out['training_nll'][0],out['training_nll'][-1],out['heldout_nll_initial'],out['heldout_nll_final']], [3.20210885926,2.81218893715,3.04091174072,3.11503133382],atol=1e-10,rtol=0)
        else:
            np.testing.assert_allclose([out['supervised_mse_half'][0],out['supervised_mse_half'][-1]], [.155377924918,.009645992213],atol=1e-11,rtol=0)
    def test_exercise_answers(self):
        if name=='normalizing_flows':
            self.assertAlmostEqual(np.exp(m.log_density([0],[0,0])[0]),1/np.sqrt(2*np.pi))
            self.assertAlmostEqual(m.square_density([1])[0],.241970724519,places=11)
            nodes,weights=np.polynomial.legendre.leggauss(300)
            wrong=24*np.dot(weights,3*np.exp(-.5*(24*nodes/3)**2)/np.sqrt(2*np.pi))
            self.assertAlmostEqual(wrong,9,places=10)
        elif name=='realnvp':
            self.assertEqual((10-2**2)/2,3)
            self.assertEqual(np.linalg.det([[1,0],[4,2]]),2)
            p=np.zeros((4,5));p[:,4]=.1
            self.assertGreater(np.linalg.norm(m.transform([[0,0]],p)[0]),0)
            np.testing.assert_allclose(m.transform([[0,0]],p)[1],0)
        else:
            self.assertEqual(4*3/(3+1),3)
            p=m.initial();z=np.array([[.2,-.4],[.3,.5]])
            one=m.forward(p,z,z,m.noise(1,2),psi=0)[0]
            two=m.forward(p,z,z,m.noise(2,2),psi=0)[0]
            self.assertGreater(np.linalg.norm(one-two),.001)

suite=unittest.TestSuite()
for c in [getattr(tests,cls),DraftChecks,ArticleCalculations]:suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(c))
result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(l+'.mdx') for l in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/'test_prototypes.py',A/(name+'.stdout.json'),R/'src/data/catalogue.txt',R/'scripts/validate-tts-vocoders-prototypes.py']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=count,executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual MDX program, independent calculations and bilingual structure; not publication or independent human review',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as f:json.dump(report,f,indent=2);f.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
