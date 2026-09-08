"""Execute numerical suites against the code in both complete bilingual drafts."""
from pathlib import Path
import json,re,types,unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'editorial/pending-010'
CONFIG={'video-understanding':('video_time.py',14),'action-recognition':('action_model.py',13)}


def article(topic,locale):return (ROOT/'src/content/articles'/locale/f'{topic}.mdx').read_text()
def blocks(text,kind):return re.findall(r'```'+kind+r'\n(.*?)\n```',text,re.S)


APIS={}
for topic in CONFIG:
    api={'__name__':'draft_example'}
    exec(blocks(article(topic,'en'),'python')[0],api)
    APIS[topic]=api
video_checks=types.ModuleType('video_checks')
video_checks.__dict__['m']=types.SimpleNamespace(**APIS['video-understanding'])
exec(r'''import unittest
import numpy as np



class VideoTimeChecks(unittest.TestCase):
    def fixture(self):
        rng=np.random.default_rng(12)
        return rng.normal(size=(3,2,3)),[rng.normal(0,.2,(3,3)) for _ in range(4)],[rng.normal(0,.2,(3,3)) for _ in range(4)]

    def test_timestamp_nearest_and_tie(self):
        np.testing.assert_array_equal(m.sample_timestamps([0.,.25,.5],[.125,.5,.26]),[0,2,1])
        np.testing.assert_array_equal(m.sample_timestamps([.2],[.2,.2]),[0,0])

    def test_irregular_timestamps_against_exhaustive_distance(self):
        rng=np.random.default_rng(9);pts=np.cumsum(rng.uniform(.01,.1,20));query=rng.uniform(pts[0],pts[-1],100)
        np.testing.assert_array_equal(m.sample_timestamps(pts,query),np.abs(pts[:,None]-query).argmin(axis=0))

    def test_single_head_scalar_reference(self):
        x,wt,_=self.fixture();a=x[:,0];actual,_=m.attention(a,wt)
        q,k,v=[a@w for w in wt[:3]];context=np.zeros_like(a)
        for i in range(len(a)):
            score=np.array([sum(q[i,c]*k[j,c] for c in range(3))/np.sqrt(3) for j in range(len(a))])
            prob=np.exp(score-score.max());prob/=sum(prob)
            for j in range(len(a)):context[i]+=prob[j]*v[j]
        np.testing.assert_allclose(actual,a+context@wt[3],atol=1e-13)

    def test_zero_output_projection_gives_residual(self):
        x,wt,_=self.fixture();wt[-1][:]=0
        np.testing.assert_allclose(m.attention(x[:,0],wt)[0],x[:,0])

    def test_divided_all_72_parameters_and_18_inputs(self):
        x,wt,ws=self.fixture();g=np.arange(x.size).reshape(x.shape)/x.size
        _,cache=m.divided_attention(x,wt,ws);dx,dt,ds=m.divided_backward(cache,g);h=1e-6
        args=[x]+wt+ws;grads=[dx]+dt+ds
        for group,value in enumerate(args):
            for index in np.ndindex(value.shape):
                plus=[v.copy() for v in args];minus=[v.copy() for v in args]
                plus[group][index]+=h;minus[group][index]-=h
                y1=m.divided_attention(plus[0],plus[1:5],plus[5:])[0]
                y0=m.divided_attention(minus[0],minus[1:5],minus[5:])[0]
                self.assertAlmostEqual(float(np.sum((y1-y0)*g)/(2*h)),grads[group][index],places=7)

    def test_causal_gradients(self):
        x,wt,_=self.fixture();x=x[:,0];g=np.ones_like(x)
        _,cache=m.attention(x,wt,True);dx,dw=m.attention_backward(cache,g);h=1e-6
        for i,j in np.ndindex(x.shape):
            plus=x.copy();minus=x.copy();plus[i,j]+=h;minus[i,j]-=h
            numeric=np.sum((m.attention(plus,wt,True)[0]-m.attention(minus,wt,True)[0])*g)/(2*h)
            self.assertAlmostEqual(numeric,dx[i,j],places=7)
        self.assertTrue(np.all(np.triu(cache[5],1)==0))

    def test_causal_core_cannot_see_future(self):
        x,wt,ws=self.fixture();changed=x.copy();changed[-1]+=10
        a=m.divided_attention(x,wt,ws,True)[0];b=m.divided_attention(changed,wt,ws,True)[0]
        np.testing.assert_allclose(a[:-1],b[:-1],atol=1e-13)
        offline=m.divided_attention(x,wt,ws)[0]
        changed_offline=m.divided_attention(changed,wt,ws)[0]
        self.assertGreater(np.max(np.abs(offline[0]-changed_offline[0])),1e-5)

    def test_permutation_equivariance_without_position(self):
        x,wt,ws=self.fixture();order=[2,0,1]
        y=m.divided_attention(x,wt,ws)[0];shuffled=m.divided_attention(x[order],wt,ws)[0]
        np.testing.assert_allclose(shuffled,y[order],atol=1e-13)
        np.testing.assert_allclose(shuffled.mean(axis=(0,1)),y.mean(axis=(0,1)),atol=1e-13)

    def test_divided_not_equal_to_joint_attention(self):
        x,wt,ws=self.fixture()
        divided=m.divided_attention(x,wt,ws)[0]
        joint=m.attention(x.reshape(-1,3),wt)[0].reshape(x.shape)
        self.assertGreater(np.max(np.abs(divided-joint)),1e-4)

    def test_score_entry_counts(self):
        self.assertEqual(m.attention_pair_counts(8,196),{'joint':2458624,'divided':319872})
        self.assertEqual(m.attention_pair_counts(1,1),{'joint':1,'divided':2})

    def test_tube_mask_fixed_across_time(self):
        mask=m.tube_mask(5,10,9,seed=3)
        np.testing.assert_array_equal(mask.sum(axis=1),[9]*5)
        for row in mask:np.testing.assert_array_equal(row,mask[0])
        np.testing.assert_array_equal(mask,m.tube_mask(5,10,9,seed=3))

    def test_masked_loss_and_gradient(self):
        p=np.arange(12,dtype=float).reshape(2,3,2);target=np.ones_like(p);mask=np.array([[1,0,1],[1,0,1]],bool)
        loss,gradient=m.masked_mse(p,target,mask)
        expected=sum((p[t,s,c]-1)**2 for t in range(2) for s in [0,2] for c in range(2))/8
        self.assertEqual(loss,expected)
        np.testing.assert_array_equal(gradient[:,1],0)
        h=1e-5
        for index in np.ndindex(p.shape):
            a=p.copy();b=p.copy();a[index]+=h;b[index]-=h
            numeric=(m.masked_mse(a,target,mask)[0]-m.masked_mse(b,target,mask)[0])/(2*h)
            self.assertAlmostEqual(numeric,gradient[index],places=7)

    def test_actual_sampling_order_training_and_camera_counterexamples(self):
        d=m.demo();self.assertFalse(d['sampling']['sampled_event']);self.assertEqual(d['sampling']['event_frames'],[2])
        self.assertLess(d['without_position_reversal_mean_difference'],1e-12)
        self.assertGreater(d['with_position_reversal_mean_difference'],1e-7)
        self.assertEqual(d['training']['parameters'],72)
        self.assertLess(d['training']['loss_after'],d['training']['loss_before'])
        self.assertEqual(d['static_frame_copy_mse'],0)
        self.assertEqual(d['camera_ambiguity']['moving_object'],d['camera_ambiguity']['moving_camera'])

    def test_rejected_invalid_inputs(self):
        x,wt,ws=self.fixture()
        bad=[lambda:m.sample_timestamps([0,0],[0]),lambda:m.sample_timestamps([0,1],[2]),lambda:m.sample_timestamps([],[]),
             lambda:m.sample_timestamps([0,float('nan')],[0]),lambda:m.divided_attention(np.zeros((0,2,3)),wt,ws),
             lambda:m.attention(x[:,0],wt[:3]),lambda:m.attention_pair_counts(0,3),
             lambda:m.tube_mask(2,3,3),lambda:m.tube_mask(2,3,0),lambda:m.masked_mse(x,x,np.zeros((3,2),bool)),
             lambda:m.masked_mse(np.zeros((1,1,0)),np.zeros((1,1,0)),np.ones((1,1),bool))]
        for call in bad:
            with self.assertRaises(ValueError):call()


if __name__ == '__main__':
    unittest.main()
''',video_checks.__dict__)
action_checks=types.ModuleType('action_checks')
action_checks.__dict__['m']=types.SimpleNamespace(**APIS['action-recognition'])
exec(r'''import itertools
import unittest
import numpy as np



class ActionModelChecks(unittest.TestCase):
    def test_conv_scalar_reference(self):
        rng=np.random.default_rng(3);x=rng.normal(size=(3,3,3,2));k=rng.normal(size=(2,2,2,2,3));b=rng.normal(size=3)
        y,_=m.conv3d(x,k,b)
        for t,h,w,o in np.ndindex(y.shape):
            expected=b[o]+sum(x[t+a,h+c,w+d,i]*k[a,c,d,i,o] for a,c,d,i in np.ndindex(k.shape[:-1]))
            self.assertAlmostEqual(y[t,h,w,o],expected,places=12)

    def test_conv_adjoint_and_bias(self):
        rng=np.random.default_rng(4);x=rng.normal(size=(3,3,4,1));k=rng.normal(size=(2,2,2,1,2));b=np.zeros(2)
        y,cache=m.conv3d(x,k,b);g=rng.normal(size=y.shape);dx,dk,db=m.conv3d_backward(cache,g)
        self.assertAlmostEqual(float(np.sum(y*g)),float(np.sum(x*dx)),places=11)
        self.assertAlmostEqual(float(np.sum(y*g)),float(np.sum(k*dk)),places=11)
        np.testing.assert_allclose(db,g.sum(axis=(0,1,2)))

    def test_all_24_classifier_parameters_and_60_inputs(self):
        x=m.moving_dot();parameters=m.initial_parameters();loss,prob,dx,dp=m.loss_and_gradients(x,1,parameters);h=1e-5
        for index in np.ndindex(x.shape):
            a=x.copy();b=x.copy();a[index]+=h;b[index]-=h
            numeric=(m.loss_and_gradients(a,1,parameters)[0]-m.loss_and_gradients(b,1,parameters)[0])/(2*h)
            self.assertAlmostEqual(numeric,dx[index],places=8)
        for group,p in enumerate(parameters):
            for index in np.ndindex(p.shape):
                a=[v.copy() for v in parameters];b=[v.copy() for v in parameters];a[group][index]+=h;b[group][index]-=h
                numeric=(m.loss_and_gradients(x,1,a)[0]-m.loss_and_gradients(x,1,b)[0])/(2*h)
                self.assertAlmostEqual(numeric,dp[group][index],places=8)
        self.assertAlmostEqual(sum(prob),1.)

    def test_tiou_known_values_symmetry_and_translation(self):
        self.assertEqual(m.temporal_iou((0,2),(1,3)),1/3)
        self.assertEqual(m.temporal_iou((0,2),(2,4)),0)
        self.assertEqual(m.temporal_iou((0,2),(0,2)),1)
        for a,b,c,d in itertools.product(range(4),repeat=4):
            if b<=a or d<=c:continue
            left={i for i in range(a,b)};right={i for i in range(c,d)}
            expected=len(left&right)/len(left|right)
            self.assertEqual(m.temporal_iou((a,b),(c,d)),expected)
            self.assertEqual(m.temporal_iou((a+7,b+7),(c+7,d+7)),expected)

    def test_duplicate_cannot_claim_same_event(self):
        result=m.temporal_ap([('v',0,2),('v',4,6)],[('v',0,2,.9),('v',0,2,.8),('v',4,6,.7)])
        self.assertEqual(result['tp'],[1,0,1]);self.assertAlmostEqual(result['ap'],5/6)

    def test_second_eligible_unmatched_ground_truth(self):
        result=m.temporal_ap([('v',0,2),('v',.2,2.2)],[('v',0,2,.9),('v',0,2,.8)])
        self.assertEqual(result['matched'],[0,1]);self.assertEqual(result['ap'],1)

    def test_video_id_threshold_and_stable_ties(self):
        gt=[('a',0,2)];pred=[('b',0,2,.9),('a',0,1,.9)]
        self.assertEqual(m.temporal_ap(gt,pred,.5)['tp'],[0,1])
        self.assertEqual(m.temporal_ap(gt,pred,np.nextafter(.5,1.))['tp'],[0,0])
        self.assertEqual(m.temporal_ap(gt,pred,.5)['ap'],.5)

    def test_empty_predictions_and_absent_class(self):
        self.assertEqual(m.temporal_ap([('v',0,1)],[])['ap'],0)
        self.assertIsNone(m.temporal_ap([],[])['ap'])
        self.assertEqual(m.temporal_ap([],[('v',0,1,.9)])['tp'],[0])

    def test_ap_envelope_all_binary_rankings(self):
        for size in range(1,7):
            for bits in itertools.product([0,1],repeat=size):
                if not sum(bits):continue
                gt=[(str(i),0,1) for i,v in enumerate(bits) if v]
                pred=[(str(i),0,1,float(size-i)) for i in range(size)]
                result=m.temporal_ap(gt,pred)
                tp=np.cumsum(bits);precision=tp/np.arange(1,size+1)
                expected=sum(max([float(precision[i]) for i in range(size) if tp[i]>=j],default=0) for j in range(1,sum(bits)+1))/sum(bits)
                self.assertAlmostEqual(result['ap'],expected)
                self.assertEqual(result['tp'],list(bits))

    def test_multilabel_bce_gradient_and_extremes(self):
        z=np.array([-.7,.3,2.]);y=np.array([1.,0.,1.]);loss,g=m.multilabel_bce(z,y);h=1e-6
        for i in range(3):
            a=z.copy();b=z.copy();a[i]+=h;b[i]-=h
            self.assertAlmostEqual((m.multilabel_bce(a,y)[0]-m.multilabel_bce(b,y)[0])/(2*h),g[i],places=8)
        self.assertEqual(m.multilabel_bce([1000.,-1000.],[1.,0.])[0],0)
        self.assertAlmostEqual(m.multilabel_bce([0.,0.],[1.,1.])[0],np.log(2))

    def test_consensus_order_of_operations_changes_class(self):
        z=np.array([[10.,0.],[-4.,0.],[-4.,0.]])
        self.assertEqual(int(m.softmax(z.mean(axis=0)).argmax()),0)
        self.assertEqual(int(m.softmax(z).mean(axis=0).argmax()),1)
        np.testing.assert_allclose(m.softmax(z.mean(axis=0)),m.softmax(z[::-1].mean(axis=0)))

    def test_inflation_boundary_and_actual_training(self):
        d=m.demo();self.assertEqual(d['mean_frame_difference'],0)
        self.assertLess(d['inflation']['valid_max_difference'],1e-10)
        self.assertAlmostEqual(d['inflation']['zero_padded_first_ratio'],2/3)
        t=d['training'];self.assertEqual(t['parameters'],24);self.assertLess(t['loss_after'],t['loss_before'])
        self.assertEqual(t['after_predicted_classes'],[0,0]);self.assertEqual(t['true_classes'],[1,0])
        self.assertEqual(d['long_interval_tiou'],.2)

    def test_rejected_inputs(self):
        p=m.initial_parameters();x=m.moving_dot()
        calls=[lambda:m.temporal_iou((1,1),(0,1)),lambda:m.temporal_iou((1,0),(0,1)),
               lambda:m.temporal_ap([],[],0),lambda:m.temporal_ap([],[('a',0,1,float('nan'))]),
               lambda:m.loss_and_gradients(x,2,p),lambda:m.loss_and_gradients(x,True,p),
               lambda:m.conv3d(x[:1],p[0],p[1]),lambda:m.softmax([float('nan')]),
               lambda:m.multilabel_bce([0.],[2.]),lambda:m.multilabel_bce([],[])]
        for call in calls:
            with self.assertRaises(ValueError):call()


if __name__ == '__main__':
    unittest.main()
''',action_checks.__dict__)
video_checks.m=types.SimpleNamespace(**APIS['video-understanding'])
action_checks.m=types.SimpleNamespace(**APIS['action-recognition'])


class DraftChecks(unittest.TestCase):
    def compare(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(a.keys(),b.keys())
            for key in a:self.compare(a[key],b[key])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b):self.compare(x,y)
        elif a is None or isinstance(a,(str,bool)):
            self.assertEqual(a,b)
        else:np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)

    def bilingual(self,topic):
        en,zh=article(topic,'en'),article(topic,'zh')
        for language in ['python','text']:
            self.assertEqual(len(blocks(en,language)),1)
            self.assertEqual(blocks(en,language),blocks(zh,language))
        for pattern in [r'\$\$(.*?)\$\$',r'^\[([a-z0-9-]+)\]: (https://\S+)$',r'\]\[([a-z0-9-]+)\]']:
            self.assertEqual(re.findall(pattern,en,re.S|re.M),re.findall(pattern,zh,re.S|re.M))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z0-9-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),8)
            exercises=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',exercises,re.M)),4)
            self.assertEqual(exercises.count('<strong>'),4)
            refs=dict(re.findall(r'^\[([a-z0-9-]+)\]: (https://\S+)$',text,re.M))
            self.assertEqual(len(refs),CONFIG[topic][1])
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            self.assertTrue(set(re.findall(r'\]\[([a-z0-9-]+)\]',prose)) <= refs.keys())
            self.assertNotIn('@@',text)

    def output(self,topic):
        text=article(topic,'en');actual=APIS[topic]['demo']()
        if topic=='action-recognition':actual={k:v for k,v in actual.items() if not k.endswith('_pixels')}
        self.compare(json.loads(blocks(text,'text')[0]),actual)
        self.assertEqual(blocks(text,'python')[0],(ROOT/'editorial/pending-010/preflight-010q'/CONFIG[topic][0]).read_text().rstrip())

    def metadata(self,topic):
        data=json.loads((BASE/topic/'metadata.json').read_text())[topic]
        catalogue={row.split('|')[0] for row in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in row}
        self.assertTrue(set(data['prerequisites']+data['related']) <= catalogue)
        sources={s['id']:s for s in data['sources']}
        self.assertEqual(len(sources),CONFIG[topic][1])
        self.assertEqual({c['source'] for c in data['sourceChecks']},sources.keys())
        for locale in ['en','zh']:
            header=json.loads(article(topic,locale).split('---',2)[1])
            self.assertEqual(header['topic'],topic);self.assertEqual(header['locale'],locale)
            self.assertIn(header['review'],['written','checked'])
            self.assertEqual(set(header['sources']),sources.keys())
        self.assertEqual(data['quiz']['answer'],0)
        registry=json.loads((BASE/'video-action-source-registry.json').read_text())
        registry_by_id={s['id']:s for s in registry.values()}
        for sid,s in sources.items():self.assertEqual(s,registry_by_id[sid])
        for row in data['timeline']:
            self.assertTrue(set(row[6]) <= catalogue)
            self.assertTrue(set(row[7]) <= sources.keys())

    def test_video_bilingual(self):self.bilingual('video-understanding')
    def test_action_bilingual(self):self.bilingual('action-recognition')
    def test_video_actual_output(self):self.output('video-understanding')
    def test_action_actual_output(self):self.output('action-recognition')
    def test_video_metadata(self):self.metadata('video-understanding')
    def test_action_metadata(self):self.metadata('action-recognition')

    def test_shared_sources_and_events_are_unique(self):
        sources={};events=[]
        for topic in CONFIG:
            data=json.loads((BASE/topic/'metadata.json').read_text())[topic]
            for source in data['sources']:
                if source['id'] in sources:self.assertEqual(source,sources[source['id']])
                sources[source['id']]=source
            events+=data['timeline']
        self.assertEqual(len(sources),25)
        self.assertEqual(len(events),11)
        self.assertEqual(len({r[1] for r in events}),11)

    def test_video_figure_binding(self):
        d=json.loads((ROOT/'public/examples/vision/video-understanding/data.json').read_text())
        self.compare(d,APIS['video-understanding']['demo']())
        self.assertFalse(d['sampling']['sampled_event'])
        self.assertEqual(d['training']['parameters'],72)

    def test_action_figure_binding(self):
        d=json.loads((ROOT/'public/examples/vision/action-recognition/data.json').read_text())
        self.compare(d,APIS['action-recognition']['demo']())
        self.assertEqual(d['training']['after_predicted_classes'],[0,0])
        self.assertEqual(d['duplicate_temporal_detection']['tp'],[1,0,1])


def load_tests(loader,tests,pattern):
    return unittest.TestSuite([loader.loadTestsFromTestCase(video_checks.VideoTimeChecks),
                              loader.loadTestsFromTestCase(action_checks.ActionModelChecks),
                              loader.loadTestsFromTestCase(DraftChecks)])


if __name__=='__main__':unittest.main()
