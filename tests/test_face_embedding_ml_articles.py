import unittest
import numpy as np
from pathlib import Path
import json,re,types
ROOT=Path(__file__).resolve().parents[1]
DRAFT=ROOT/'editorial/pending-010/face-recognition'
def article(locale):
    return (ROOT/'src/content/articles'/locale/'face-recognition.mdx').read_text()
def block(text, language):
    return re.findall(r'```'+language+r'\n(.*?)\n```',text,re.S)
api={'__name__':'pose_article_example'}
exec(block(article('en'),'python')[0],api)
m=types.SimpleNamespace(**api)


def numerical(value, objective, step=1e-6):
    result=np.zeros_like(value)
    for index in np.ndindex(value.shape):
        old=value[index]
        value[index]=old+step; high=objective()
        value[index]=old-step; low=objective()
        value[index]=old; result[index]=(high-low)/(2*step)
    return result


class FaceEmbeddingChecks(unittest.TestCase):
    def test_normalization_gradient_and_radial_invariance(self):
        x=np.array([[3.,4.,2.],[-2.,1.,3.]])
        gradient=np.array([[.2,-.3,.7],[1.,2.,-.5]])
        unit,length=m.normalize(x)
        analytic=m.normalize_backward(gradient,unit,length)
        np.testing.assert_allclose(analytic,numerical(x,lambda:float((m.normalize(x)[0]*gradient).sum())),atol=1e-9)
        np.testing.assert_allclose((analytic*x).sum(axis=1),0,atol=1e-15)
        np.testing.assert_allclose(m.normalize(x*7)[0],unit)

    def test_cosine_and_squared_distance_equivalence(self):
        a=np.array([[1.,2.],[-3.,1.]])
        b=np.array([[2.,-1.],[1.,4.]])
        u,_=m.normalize(a);v,_=m.normalize(b)
        np.testing.assert_allclose(((u[:,None]-v[None])**2).sum(axis=-1),2-2*m.cosine_matrix(a,b))
        np.testing.assert_allclose(m.cosine_matrix([[1,0]],[[-2,0],[0,3]]),[[-1,0]])

    def test_arcface_forward_target_only_and_scale(self):
        f=np.array([[1.,1.]]);w=np.eye(2)
        loss,_,_,logits=m.angular_loss(f,w,[0],scale=4,margin=.2)
        expected=np.array([[4*np.cos(np.pi/4+.2),4/np.sqrt(2)]])
        np.testing.assert_allclose(logits,expected)
        self.assertAlmostEqual(loss,np.logaddexp(0,expected[0,1]-expected[0,0]))
        self.assertGreater(loss,m.angular_loss(f,w,[0],scale=4,margin=0)[0])
        np.testing.assert_allclose(m.angular_loss(f*3,w*2,[0],scale=4,margin=.2)[3],logits)

    def test_arcface_zero_margin_is_normalized_softmax(self):
        f=np.array([[.5,1.,.2],[1.,-.2,.3]])
        w=np.array([[1.,0.,.2],[.1,1.,-.1],[0.,.3,1.]])
        loss,_,_,logits=m.angular_loss(f,w,[0,1],margin=0,scale=3)
        expected=3*m.cosine_matrix(f,w)
        np.testing.assert_allclose(logits,expected)
        self.assertAlmostEqual(loss,np.mean(np.log(np.exp(expected).sum(axis=1))-expected[[0,1],[0,1]]))

    def test_arcface_all_feature_and_weight_gradients(self):
        f=np.array([[.5,1.,.2],[1.,-.2,.3],[.1,.3,1.]])
        w=np.array([[1.,0.,.2],[.1,1.,-.1],[0.,.3,1.2]])
        loss,df,dw,_=m.angular_loss(f,w,[0,1,2],scale=3,margin=.15)
        objective=lambda:m.angular_loss(f,w,[0,1,2],scale=3,margin=.15)[0]
        np.testing.assert_allclose(df,numerical(f,objective),atol=2e-8,rtol=2e-6)
        np.testing.assert_allclose(dw,numerical(w,objective),atol=2e-8,rtol=2e-6)
        np.testing.assert_allclose((df*f).sum(axis=1),0,atol=1e-14)

    def test_arcface_clip_and_invalid_angular_tail(self):
        f=np.array([[1.,0.]]);w=np.eye(2)
        loss,df,dw,logits=m.angular_loss(f,w,[0],margin=.2)
        self.assertTrue(np.isfinite([loss,*df.ravel(),*dw.ravel()]).all())
        expected=np.cos(np.arccos(1-1e-7)+.2)
        self.assertAlmostEqual(logits[0,0],4*expected)
        with self.assertRaises(ValueError):
            m.angular_loss([[-1,0]],w,[0],margin=.2)

    def test_triplet_exact_hinge_gradients_and_accumulation(self):
        e=np.array([[0.,0.],[1.,0.],[.5,.5]])
        loss,grad=m.triplet_loss(e,[[0,1,2]],margin=.2)
        self.assertAlmostEqual(loss,.7)
        np.testing.assert_allclose(grad,[[-1,1],[2,0],[-1,-1]])
        both=m.triplet_loss(e,[[0,1,2],[0,1,2]],margin=.2)
        self.assertAlmostEqual(both[0],loss);np.testing.assert_allclose(both[1],grad)
        np.testing.assert_allclose(grad,numerical(e,lambda:m.triplet_loss(e,[[0,1,2]],margin=.2)[0]),atol=1e-9)

    def test_triplet_inactive_boundary_and_empty(self):
        e=np.array([[0.,0.],[0.,0.],[1.,0.]])
        for triplets,margin in [([[0,1,2]],0.),([[0,1,2]],1.),(np.empty((0,3),int),.2)]:
            loss,grad=m.triplet_loss(e,triplets,margin)
            self.assertEqual(loss,0);np.testing.assert_array_equal(grad,np.zeros_like(e))

    def test_semi_hard_strict_bounds_and_no_fallback(self):
        # Distances from anchor0: positive1, too-hard.25, eligible1.5, boundary2.
        e=np.array([[0.],[1.],[.5],[np.sqrt(1.5)],[np.sqrt(2.)]])
        triples=m.semi_hard(e,[0,0,1,2,3],margin=1.)
        self.assertIn([0,1,3],triples.tolist())
        self.assertNotIn([0,1,2],triples.tolist())
        # Exact integer boundary avoids floating-point sqrt rounding.
        self.assertEqual(m.semi_hard([[0.],[1.],[2.]],[0,0,1],margin=3.).shape,(0,3))
        self.assertEqual(m.semi_hard([[0.],[1.]],[0,1],margin=1.).shape,(0,3))

    def test_verification_counts_threshold_ties_and_empty(self):
        r=m.verification([.3,.5,.8],[.1,.5,.7],.5)
        self.assertEqual(r['falseMatches'],2);self.assertEqual(r['falseNonmatches'],1)
        self.assertEqual(r['FMR'],2/3);self.assertEqual(r['FNMR'],1/3)
        empty=m.verification([],[],.5)
        self.assertIsNone(empty['FMR']);self.assertIsNone(empty['FNMR'])

    def test_threshold_uses_next_float_and_respects_budget(self):
        scores=np.array([.1,.2,.4,.4,.6])
        t=m.choose_threshold(scores,0)
        self.assertEqual(t,np.nextafter(.6,np.inf))
        self.assertEqual(m.verification([],scores,t)['FMR'],0)
        self.assertEqual(m.choose_threshold(scores,.2),np.nextafter(.4,np.inf))
        self.assertEqual(m.choose_threshold([.4,.4],.5),np.nextafter(.4,np.inf))
        for target in [0,.2,.4,.6,.8]:
            threshold=m.choose_threshold(scores,target)
            self.assertLessEqual((scores>=threshold).mean(),target)

    def test_frozen_validation_threshold_can_fail_on_test(self):
        threshold=m.choose_threshold([.1,.2,.4,.4,.6],0)
        self.assertEqual(m.verification([.7,.8,.9],[.1,.2,.4,.4,.6],threshold)['FMR'],0)
        test=m.verification([.55,.75,.85],[.2,.5,.65,.7],threshold)
        self.assertEqual(test['FMR'],.5);self.assertEqual(test['FNMR'],1/3)

    def test_open_set_rejects_unknown_and_supports_duplicate_templates(self):
        p=[[1,0],[0,1],[-1,0]];g=[[1,0],[.8,.2],[0,1]]
        ids,scores=m.identify(p,g,[10,10,20],.8)
        self.assertEqual(ids,[10,20,None]);np.testing.assert_allclose(scores,[1,1,0])
        self.assertEqual(m.identify([[1,0]],[[1,0],[1,0]],[20,10],1)[0],[20])
        self.assertEqual(m.identify(np.empty((0,2)),g,[10,10,20],.8),([],[]))
        self.assertEqual(m.identify(p,np.empty((0,2)),np.empty(0,int),.8),([None]*3,[None]*3))

    def test_identification_rates_have_probe_denominators(self):
        r=m.identification_rates([10,20,None,10],[10,10,99,98],[10,20])
        self.assertEqual(r['FPIR'],.5);self.assertEqual(r['top1FNIR'],.5)
        self.assertEqual(r['unknownProbes'],2);self.assertEqual(r['knownProbes'],2)
        empty=m.identification_rates([],[],[])
        self.assertIsNone(empty['FPIR']);self.assertIsNone(empty['top1FNIR'])
        with self.assertRaises(ValueError):m.identification_rates([999],[10],[10])

    def test_gallery_risk_independence_formula_and_edges(self):
        self.assertAlmostEqual(m.gallery_false_alarm(.1,2),.19)
        self.assertEqual(m.gallery_false_alarm(.1,0),0)
        self.assertEqual(m.gallery_false_alarm(1,2),1)
        self.assertEqual(m.gallery_false_alarm(0,2),0)
        self.assertAlmostEqual(m.gallery_false_alarm(.0001,1000),1-(1-.0001)**1000)
        self.assertGreater(m.gallery_false_alarm(.0001,1000),m.gallery_false_alarm(.0001,10))

    def test_zero_error_bound_inverts_binomial_probability(self):
        for n in [1,10,100,1000000]:
            bound=m.zero_error_upper(n)
            self.assertAlmostEqual(n*np.log1p(-bound),np.log(.05),places=9)
        self.assertAlmostEqual(m.zero_error_upper(1),.95)
        self.assertGreater(m.zero_error_upper(100),.029)

    def test_all64_cnn_parameters_and48_input_gradients(self):
        p=m.parameters();images=np.random.default_rng(23).normal(.2,.1,(3,4,4,1));labels=[0,1,2]
        features,unit,cache=m.forward(images,p)
        loss,df,dw,_=m.angular_loss(features,p[4],labels)
        derivatives,dx=m.backward(p,cache,df,dw)
        objective=lambda:m.angular_loss(m.forward(images,p)[0],p[4],labels)[0]
        self.assertEqual(sum(v.size for v in p),64)
        for value,gradient in zip(p,derivatives):
            np.testing.assert_allclose(gradient,numerical(value,objective),atol=3e-8,rtol=3e-5)
        np.testing.assert_allclose(dx,numerical(images,objective),atol=3e-8,rtol=3e-5)
        np.testing.assert_allclose(np.linalg.norm(unit,axis=1),1)

    def test_demo_descent_and_separate_evaluation(self):
        result=m.demo()
        self.assertLess(result['lossAfterOneStep'],result['lossBefore'])
        self.assertEqual(result['parameters'],64)
        self.assertGreater(result['inputGradientNorm'],0)
        self.assertEqual(result['validation']['FMR'],0)
        self.assertEqual(result['test']['FMR'],.5)
        self.assertEqual(result['openSetPredictions'],[10,20,None])

    def test_invalid_inputs_rejected(self):
        calls=[lambda:m.normalize([[0,0]]),lambda:m.normalize([[1,0]],epsilon=0),
            lambda:m.cosine_matrix([[1,0]],[[1,0,0]]),
            lambda:m.angular_loss([[1,1]],np.eye(2),[True]),
            lambda:m.angular_loss([[1,1]],np.eye(2),[2]),
            lambda:m.angular_loss([[1,1]],np.eye(2),[0],scale=0),
            lambda:m.angular_loss([[1,1]],np.eye(2),[0],margin=-.2),
            lambda:m.triplet_loss([[1,2]],[[0,1,2]]),
            lambda:m.semi_hard([[1,2]],[0],margin=0),
            lambda:m.choose_threshold([],0),lambda:m.choose_threshold([.2],1),
            lambda:m.verification([np.nan],[],.5),
            lambda:m.identify([[0,0]],[[1,0]],[10],.5),
            lambda:m.identify([[1,0]],[[1,0]],[-1],.5),
            lambda:m.zero_error_upper(0),lambda:m.gallery_false_alarm(-.1,10)]
        for call in calls:
            with self.subTest(call=call),self.assertRaises(ValueError):call()


class BilingualChecks(unittest.TestCase):
    def test_bilingual_contract_and_references(self):
        en, zh = article('en'), article('zh')
        for language in ['python', 'text']:
            self.assertEqual(len(block(en, language)), 1)
            self.assertEqual(block(en, language), block(zh, language))
        for pattern in [r'\$\$(.*?)\$\$', r'^\[([a-z-]+)\]: (https://\S+)$', r'\]\[([a-z-]+)\]']:
            self.assertEqual(re.findall(pattern, en, re.S | re.M), re.findall(pattern, zh, re.S | re.M))
        for text in [en, zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z-]+)">', text), ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$', text, re.S)), 9)
            exercise = text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ', exercise, re.M)), 4)
            self.assertEqual(exercise.count('<strong>'), 4)
            definitions = dict(re.findall(r'^\[([a-z-]+)\]: (https://\S+)$', text, re.M))
            self.assertEqual(len(definitions), 10)
            self.assertTrue(set(re.findall(r'\]\[([a-z-]+)\]', text)) <= definitions.keys())
            self.assertNotIn('@@', text)

    def test_embedded_result_is_actual_program_output(self):
        recorded = json.loads(block(article('en'), 'text')[0])
        actual = api['demo']()
        self.assertEqual(recorded.keys(), actual.keys())
        def compare(a,b):
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys())
                for key in a:compare(a[key],b[key])
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b))
                for x,y in zip(a,b):compare(x,y)
            elif a is None or isinstance(a,str):self.assertEqual(a,b)
            else:np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
        compare(recorded,actual)
        standalone = (ROOT/'editorial/pending-010/preflight-010n/face_embedding.py').read_text().rstrip()
        self.assertEqual(block(article('en'), 'python')[0], standalone)

    def test_metadata_sources_and_topic_links(self):
        metadata = json.loads((DRAFT/'metadata.json').read_text())['face-recognition']
        sources = {s['id']: s for s in metadata['sources']}
        self.assertEqual(len(sources), 10)
        catalogue = {line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(metadata['prerequisites']+metadata['related']) <= catalogue)
        self.assertEqual({c['source'] for c in metadata['sourceChecks']}, sources.keys())
        for locale in ['en', 'zh']:
            header = json.loads(article(locale).split('---', 2)[1])
            self.assertEqual(set(header['sources']), sources.keys())
            self.assertEqual(header['locale'], locale)
            self.assertIn(header['review'], ['written', 'checked'])
        self.assertEqual(metadata['quiz']['answer'], 0)

    def test_computed_figure_matches_original_operators(self):
        data=json.loads((ROOT/'public/examples/vision/face-recognition/data.json').read_text())
        self.assertTrue(data['evaluationScoresAreHandConstructed'])
        np.testing.assert_allclose(data['plainLogits'],[4/np.sqrt(2)]*2)
        np.testing.assert_allclose(data['angularLogits'],[4*np.cos(np.pi/4+.2),4/np.sqrt(2)])
        self.assertEqual(data['result']['test']['falseMatches'],2)
        self.assertEqual(data['result']['validation']['falseMatches'],0)
        self.assertEqual(data['result']['parameters'],64)
        np.testing.assert_allclose(data['result']['lossAfterOneStep'],m.demo()['lossAfterOneStep'],rtol=1e-12,atol=1e-12)

if __name__=='__main__':unittest.main()
