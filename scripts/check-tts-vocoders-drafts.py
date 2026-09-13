"""Execute the actual bilingual 011l MDX examples and preserve fresh reports."""
from pathlib import Path
import argparse,hashlib,importlib,json,math,re,sys,types,unittest
import numpy as np
R=Path(__file__).resolve().parents[1];P=R/'editorial/pending-011';D=P/'drafts-011l';A=P/'preflight-011l'
MODULES={'text-to-speech':'tts','vocoder':'vocoder','wavenet':'wavenet','tacotron':'tacotron'}
FORMULAS={'tts':6,'vocoder':7,'wavenet':8,'tacotron':7}
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('topic',choices=MODULES);parser.add_argument('--report',type=Path,required=True);args=parser.parse_args();assert not args.report.exists()
name=MODULES[args.topic];folder=D/args.topic;docs={}
for lang in ['en','zh']:
    raw=(folder/(lang+'.mdx')).read_text();front=re.match(r'^---\n(.*?)\n---\n',raw,re.S);assert front
    blocks=re.findall(r'```python\n(.*?)\n```',raw,re.S);assert len(blocks)==1
    docs[lang]=(json.loads(front[1]),raw,blocks[0]+'\n')
meta=json.loads((folder/'metadata.json').read_text())[args.topic]
m=types.ModuleType(name);m.__file__=str(folder/'en.mdx');exec(compile(docs['en'][2],m.__file__,'exec'),m.__dict__);sys.modules[name]=m;sys.path.insert(0,str(A))
def same(case,actual,expected):
    if isinstance(expected,dict):
        case.assertEqual(actual.keys(),expected.keys())
        for k in expected:same(case,actual[k],expected[k])
    elif isinstance(expected,list):
        case.assertEqual(len(actual),len(expected))
        for a,b in zip(actual,expected):same(case,a,b)
    elif isinstance(expected,float):case.assertTrue(math.isclose(actual,expected,rel_tol=1e-11,abs_tol=1e-11),(actual,expected))
    else:case.assertEqual(actual,expected)
class DraftChecks(unittest.TestCase):
    def test_bilingual_original_program_exact(self):
        self.assertEqual(docs['en'][2],docs['zh'][2]);self.assertEqual(docs['en'][2],(A/(name+'.py')).read_text())
    def test_identity_links_sources_anchors_and_exercises(self):
        ids={line.split('|')[0] for line in (R/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(meta['prerequisites']+meta['related'])<=ids)
        for lang,(front,raw,_) in docs.items():
            self.assertEqual(front['topic'],args.topic);self.assertEqual(front['locale'],lang);self.assertEqual(front['review'],'written')
            self.assertEqual(front['sources'],[s['id'] for s in meta['sources']]);self.assertGreaterEqual(len(front['sources']),2)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',raw),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(raw.count('**Answer:**' if lang=='en' else '<strong>答案：</strong>'),4)
            for target in re.findall(r'\]\(/'+lang+r'/wiki/([^/]+)/\)',raw):self.assertTrue((R/f'src/content/articles/{lang}/{target}.mdx').exists(),target)
    def test_equations_citations_correspond(self):
        eq=[re.findall(r'^\$\$\n(.*?)\n\$\$$',docs[lang][1],re.M|re.S) for lang in ['en','zh']]
        self.assertEqual(*eq);self.assertEqual(len(eq[0]),FORMULAS[name]);refs=[]
        for lang in ['en','zh']:
            text=re.sub(r'```.*?```','',docs[lang][1],flags=re.S);ref=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M))
            self.assertEqual(set(ref),set(re.findall(r'\]\[([^\]]+)\]',text)));self.assertEqual(set(ref.values()),{s['url'] for s in meta['sources']});refs.append(ref)
        self.assertEqual(*refs)
    def test_current_output_matches_saved_values(self):same(self,m.demo(),json.loads((A/(name+'.stdout.json')).read_text()))
class ArticleExamples(unittest.TestCase):
    def test_displayed_computations(self):
        d=m.demo()
        if name=='tts':
            self.assertAlmostEqual(d['training']['first'],1.8009823178924929);self.assertAlmostEqual(d['training']['last'],.023389798587038442)
            self.assertEqual(d['normal']['boundaries'][-1],25);self.assertEqual(d['fast']['length'],12);self.assertAlmostEqual(d['training']['predicted'][-1],4.830112805452254)
        elif name=='vocoder':
            self.assertAlmostEqual(d['recovery']['history'][0],.4042606117556792);self.assertAlmostEqual(d['recovery']['history'][-1],.0013044958214814607)
            self.assertAlmostEqual(d['recovery']['waveform_mse'],.15784431507935248);self.assertAlmostEqual(d['recovery']['other_seed_mse'],.1312933418266043)
            self.assertLess(d['roundtrip_error'],1e-14)
        elif name=='wavenet':
            self.assertAlmostEqual(d['training_first'],2.763943970573264);self.assertAlmostEqual(d['training_last'],1.0954977058289028)
            self.assertEqual(sum(np.asarray(v).size for v in d['parameters'].values()),49);self.assertEqual(d['causal']['changed_output_positions'],list(range(51,59)))
        else:
            self.assertAlmostEqual(d['training_first'],.7537243193593157);self.assertAlmostEqual(d['training_last'],.3617740649488814)
            self.assertEqual(d['original_frames'],7);self.assertEqual(d['padded_frames'],8);self.assertEqual(d['padding'],1)
            np.testing.assert_array_equal(d['teacher']['feedback'][2],d['mel_target'][3])
    def test_exercise_answers_and_independent_examples(self):
        if name=='tts':
            self.assertEqual(m.normalize('12','digits'),['one','two'])
            r=m.expand(np.eye(4),[2,2,3,1],.5);np.testing.assert_array_equal(r['phone_indices'],[0,1,2,2,3])
            a=m.duration_labels(np.eye(4)[[3,2,2,1,0,0]]);self.assertEqual(a['focus'],1);self.assertEqual(a['backward_steps'],3)
            self.assertEqual(m.expand([[1]],[.4],.5)['counts'][0],0)
        elif name=='vocoder':
            x=np.sin(np.arange(64));np.testing.assert_allclose(abs(m.stft(x)),abs(m.stft(-x)),atol=1e-14,rtol=0)
            self.assertAlmostEqual(np.mean((x-(-x))**2),4*np.mean(x*x))
            a=m.source_filter(f0=125);b=m.source_filter(f0=250);self.assertEqual(a['pole_radii'],b['pole_radii'])
            ids,w=m.geometry(32,16,4);den=np.zeros(32);np.add.at(den,ids.ravel(),np.broadcast_to(w*w,ids.shape).ravel());np.testing.assert_allclose(den,2)
        elif name=='wavenet':
            self.assertEqual(m.quantize([0])[0],8);self.assertAlmostEqual(m.mu_transform(m.decode([8]))[0],1/15)
            p={k:np.zeros_like(v) for k,v in m.initialize().items()};self.assertAlmostEqual(m.objective([0,1,2],p)['loss'],np.log(16))
            p['f'][0,0]=1;p['s'][0]=1;p['o'][0]=1
            self.assertAlmostEqual(m.objective([8,0],p)['logits'][1,0],.5*np.tanh(1/15))
            for lang in ['en','zh']:self.assertIn(r'h_t^{(0)}=\widehat z_{t-1}',docs[lang][1])
            c=np.arange(24)%16;altered=c.copy();altered[20]=(altered[20]+2)%16
            np.testing.assert_array_equal(m.objective(c,m.initialize())['logits'][:21],m.objective(altered,m.initialize())['logits'][:21])
        else:
            d=m.demo();r=m.pack(d['mel_target']);np.testing.assert_array_equal(r['feedback'][2],d['mel_target'][3])
            np.testing.assert_array_equal(r['padded'][-1],[0,0]);self.assertEqual(len(r['blocks']),4)
            y=np.zeros((4,2));y[2]=1;np.testing.assert_allclose((m.smoother(4)@y)[1],[.1,.1])
            self.assertEqual(d['inference']['stopping'],'external fixed step limit')
suite=unittest.TestSuite();suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_'+name)));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks));suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples));result=unittest.TextTestRunner(verbosity=2).run(suite)
paths=[folder/(lang+'.mdx') for lang in ['en','zh']]+[folder/'metadata.json',Path(__file__),A/(name+'.py'),A/('test_'+name+'.py'),A/(name+'.stdout.json'),R/'src/data/catalogue.txt']
report=dict(topic=args.topic,status='passed' if result.wasSuccessful() else 'failed',tests=result.testsRun,skipped=len(result.skipped),pairedEquations=FORMULAS[name],executedProgram=str((folder/'en.mdx').relative_to(R)),scope='Actual draft code, independent prototype math and bilingual structural/formula/reference checks; not formal publication, human review or article-page acceptance',files={str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
with args.report.open('x') as out:json.dump(report,out,indent=2);out.write('\n')
if not result.wasSuccessful() or result.skipped:raise SystemExit(1)
