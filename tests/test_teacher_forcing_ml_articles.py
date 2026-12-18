"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='teacher-forcing';FORMULAS=6;CODE_LINES=135;name='teacher_forcing';KIND='concept'
FOLDER=ROOT/'editorial/pending-011'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S)[1])
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S)[1]+'\n'
m=types.ModuleType(TOPIC)
exec(compile(program(read('en')),TOPIC+'-production-mdx','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)
import copy
import unittest
import numpy as np


class TeacherForcingTests(unittest.TestCase):
    def test_shift_and_empty_sequence(self):
        x,y,mask=m.pack([[0,1],[]])
        np.testing.assert_array_equal(x,[[3,0,1],[3,4,4]])
        np.testing.assert_array_equal(y,[[0,1,2],[2,-1,-1]])
        np.testing.assert_array_equal(mask,[[1,1,1],[1,0,0]])

    def test_uniform_model_hand_loss(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        loss,g,probs=m.loss_grad(p,*m.pack([[0,1],[]]))
        self.assertAlmostEqual(loss,np.log(3))
        np.testing.assert_allclose(g['c'],np.array([1/3,1/3,1/3])-[1/4,1/4,2/4],atol=1e-15)
        np.testing.assert_allclose(probs[0],np.ones((3,3))/3)

    def test_all_parameter_derivatives(self):
        p=m.initialize(hidden=2); data=m.pack([[0,1],[1],[]])
        _,grad,_=m.loss_grad(p,*data); eps=1e-6
        for key,value in p.items():
            for index in np.ndindex(value.shape):
                high=copy.deepcopy(p); low=copy.deepcopy(p)
                high[key][index]+=eps; low[key][index]-=eps
                numeric=(m.loss_grad(high,*data)[0]-m.loss_grad(low,*data)[0])/(2*eps)
                self.assertAlmostEqual(grad[key][index],numeric,places=8,msg=str((key,index)))

    def test_padding_does_not_change_loss_or_gradients(self):
        p=m.initialize(); a=m.loss_grad(p,*m.pack([[0,1],[]])); b=m.loss_grad(p,*m.pack([[0,1],[]],pad_to=16))
        self.assertEqual(a[0],b[0])
        for key in a[1]:np.testing.assert_array_equal(a[1][key],b[1][key])
        np.testing.assert_array_equal(b[2][:,3:],0)
        np.testing.assert_array_equal(a[1]['E'][m.PAD],0)

    def test_batch_uses_token_weighting(self):
        p=m.initialize(); first=m.loss_grad(p,*m.pack([[0,1]])); second=m.loss_grad(p,*m.pack([[]]))
        together=m.loss_grad(p,*m.pack([[0,1],[]]))
        self.assertAlmostEqual(together[0],(3*first[0]+second[0])/4)
        for key in together[1]:np.testing.assert_allclose(together[1][key],(3*first[1][key]+second[1][key])/4,atol=1e-15)

    def test_future_targets_do_not_change_earlier_predictions(self):
        p=m.initialize()
        a=m.loss_grad(p,*m.pack([[0,1,0]]))[2]
        b=m.loss_grad(p,*m.pack([[0,0,1]]))[2]
        np.testing.assert_array_equal(a[:,:2],b[:,:2])
        self.assertGreater(np.max(abs(a[:,2]-b[:,2])),1e-5)

    def test_full_gradient_differs_from_detached_control(self):
        p=m.initialize(); data=m.pack([[0,1,0],[1,0,1]])
        full=m.loss_grad(p,*data); detached=m.loss_grad(p,*data,detach_history=True)
        self.assertEqual(full[0],detached[0])
        np.testing.assert_array_equal(full[2],detached[2])
        self.assertGreater(np.linalg.norm(full[1]['E']-detached[1]['E']),1e-4)

    def test_sequence_probability_product(self):
        p=m.initialize(); x,y,mask=m.pack([[0,1]])
        loss,_,probs=m.loss_grad(p,x,y,mask)
        product=np.prod([probs[0,t,token] for t,token in enumerate(y[0])])
        self.assertAlmostEqual(np.exp(-3*loss),product)

    def test_greedy_prefix_cap_and_eos(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        p['c'][0]=2
        out=m.generate(p,3)
        self.assertEqual(out['tokens'],[0,0,0]); self.assertFalse(out['terminated'])
        self.assertAlmostEqual(out['log_probability'],3*np.log(np.exp(2)/(np.exp(2)+2)))
        p['c'][2]=3
        out=m.generate(p,3)
        self.assertEqual(out['tokens'],[2]); self.assertTrue(out['terminated'])

    def test_repeatable_training_reduces_loss(self):
        a=m.demo(); b=m.demo()
        self.assertEqual(a,b); self.assertLess(a['final_token_nll'],a['initial_token_nll']*.6)

    def test_invalid_tokens_masks_and_shift(self):
        for sequences in ([], [[True]],[[2]],[[.5]],[[0]*64]):
            with self.assertRaises(ValueError):m.pack(sequences)
        x,y,mask=m.pack([[0,1]],pad_to=4); p=m.initialize()
        for bad_x,bad_y,bad_m in ((y,y,mask),(x,y,~mask),(x.astype(float),y,mask)):
            with self.assertRaises(ValueError):m.loss_grad(p,bad_x,bad_y,bad_m)
        y[0,-1]=1
        with self.assertRaises(ValueError):m.loss_grad(p,x,y,mask)

    def test_parameter_bounds_and_stable_logsoftmax(self):
        p=m.initialize(); p['c']=np.array([100.,-100.,0.])
        loss,g,_=m.loss_grad(p,*m.pack([[0,1]]))
        self.assertTrue(np.isfinite(loss)); self.assertTrue(all(np.isfinite(v).all() for v in g.values()))
        for v in (np.nan,np.inf,101):
            p['c'][0]=v
            with self.assertRaises(ValueError):m.generate(p)
        with self.assertRaises(ValueError):m.initialize(hidden=True)
        with self.assertRaises(ValueError):m.generate(m.initialize(),0)



class ArticleExamples(unittest.TestCase):
 def test_displayed_computations(self):
  r=m.demo()
  if name=='machine_translation':
   self.assertAlmostEqual(r['hand_probability'],.21);np.testing.assert_allclose(r['output_order_log_probabilities'],[-1.386294,-1.386294],rtol=0,atol=5e-7)
  elif name=='seq2seq':
   self.assertEqual(r['training_pairs'],15);self.assertEqual(r['training_exact_matches'],15)
   self.assertAlmostEqual(r['initial_token_nll'],1.111693,delta=5e-7);self.assertAlmostEqual(r['final_token_nll'],.002948,delta=5e-7)
  elif name=='teacher_forcing':
   self.assertAlmostEqual(r['initial_token_nll'],1.090521,delta=5e-7);self.assertAlmostEqual(r['final_token_nll'],.205453,delta=5e-7)
   self.assertAlmostEqual(r['full_vs_detached_embedding_gradient_l2'],.018125,delta=5e-7)
   self.assertEqual(r['greedy']['tokens'],[1,0,1,2]);self.assertTrue(r['greedy']['terminated']);self.assertAlmostEqual(r['greedy']['log_probability'],-.820675,delta=5e-7)
  else:
   self.assertAlmostEqual(r['no_recovery'][-1],.878423,delta=5e-7);self.assertAlmostEqual(r['recovery_point_four'][-1],.1999998,delta=5e-8)
   np.testing.assert_allclose([x['gold_second_token_nll'] for x in r['schedules']],[0,.133531,.287682,.470004,.693147],rtol=0,atol=5e-7)
 def test_exercise_arithmetic_and_edge_cases(self):
  if name=='machine_translation':
   t=np.array([[.5,.5],[.8,.2],[.1,.9]]);q,_=m.posterior([1,1],[0,1],t)
   self.assertAlmostEqual(q[0,1:].sum(),16/21)
   learned,_=m.fit([([1,1],[0,1])],t,1);np.testing.assert_allclose(learned[:2],[[3/10,7/10],[12/19,7/19]])
  elif name=='seq2seq':
   import copy
   p=m.initialize(hidden=2);pairs=[([0,1],[1]),([],[0]),([1],[])]
   loss,g=m.loss_grad(p,pairs);self.assertAlmostEqual(loss,-sum(m.sequence_log_probability(p,x,y) for x,y in pairs)/5)
   for key,value in p.items():
    for index in np.ndindex(value.shape):
     hi=copy.deepcopy(p);lo=copy.deepcopy(p);hi[key][index]+=1e-6;lo[key][index]-=1e-6
     self.assertAlmostEqual(g[key][index],(m.loss_grad(hi,pairs)[0]-m.loss_grad(lo,pairs)[0])/2e-6,places=8)
  elif name=='teacher_forcing':
   x,y,mask=m.pack([[1,0]]);np.testing.assert_array_equal(x,[[3,1,0]]);np.testing.assert_array_equal(y,[[1,0,2]]);self.assertEqual(mask.sum(),3)
   self.assertEqual((3*2+6)/4,3);self.assertEqual((2+6)/2,4)
  else:
   np.testing.assert_allclose(m.deviation(.1,.4,2),[0,.1,.15]);q=m.conditional_fit(m.scheduled_joint(.5));np.testing.assert_allclose(q[0],[.75,.25])
   self.assertAlmostEqual(m.cross_entropy(m.scheduled_joint(0),q),-math.log(.75));self.assertIsNone(m.prefix_comparison([1,0],[1,0],[0,0])['ratio'])

class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in (en,zh)]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)
    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ('en','zh'):
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale)
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],KIND)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)
    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources);self.assertEqual(guide['level'],front(read('en'))['level'])
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})
    def test_recorded_output_is_reproduced(self):
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))
    def test_frozen_files_and_final_review_bindings(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-sequence-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)



if __name__=='__main__':unittest.main()
