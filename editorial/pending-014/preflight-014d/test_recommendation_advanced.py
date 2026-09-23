import json
import math
import unittest
import numpy as np
import towers
import sequential
import ranking
import cold
import diversity


class TwoTower(unittest.TestCase):
    def test_all_weight_gradients(self):
        u=np.array([[1.,.2],[-.3,.8]]);i=np.array([[.5,1.],[-.5,.4],[1.,-.2]]);rng=np.random.default_rng(3);model=tuple(rng.normal(0,.2,(3,2)) for _ in range(2));targets=[0,2]
        _,g=towers.objective_gradient(u,i,targets,model,.07)
        for part in range(2):
            for ix in np.ndindex(model[part].shape):
                a=[w.copy() for w in model];b=[w.copy() for w in model];a[part][ix]+=1e-5;b[part][ix]-=1e-5
                fd=(towers.objective_gradient(u,i,targets,a,.07)[0]-towers.objective_gradient(u,i,targets,b,.07)[0])/2e-5
                self.assertAlmostEqual(fd,g[part][ix],places=8)
    def test_cached_scores_independent_loop(self):
        u,i,y=towers.fixture();model,_=towers.fit(u,i,y,steps=3);v,_=towers.encode(i,model[1]);_,scores=towers.retrieve(u,v,model[0]);q,_=towers.encode(u,model[0]);expected=[[sum(a*b for a,b in zip(row,item)) for item in v] for row in q];np.testing.assert_allclose(scores,expected,atol=1e-12)
    def test_training(self):
        d=towers.demo();self.assertLess(d['loss'][1],.21);self.assertEqual(d['top1_accuracy'],1);self.assertEqual(d['cache_max_error'],0)
    def test_both_towers_change(self):
        u,i,y=towers.fixture();a,_=towers.fit(u,i,y,steps=0);b,_=towers.fit(u,i,y,steps=1)
        for x,z in zip(a,b):self.assertGreater(np.linalg.norm(z-x),0)
    def test_stale_cache_and_eligibility(self):
        d=towers.demo();self.assertEqual(d['stale_first'],[0,1]);self.assertEqual(d['fresh_first'],[1,2]);self.assertEqual(d['eligible_first'],[1,2])
    def test_sampling_identity(self):
        x=towers.demo()['sampling_example'];self.assertAlmostEqual(x['naive_expectation'],1.3);self.assertAlmostEqual(x['importance_expectation'],7);self.assertEqual(x['full_sum'],7)
    def test_duplicate_metadata(self):
        u,i,y=towers.fixture();model,_=towers.fit(u,i,y,steps=2);items=np.vstack([i[0],i[0]]);v,_=towers.encode(items,model[1]);ids,s=towers.retrieve(u,v,model[0]);np.testing.assert_array_equal(s[:,0],s[:,1]);self.assertEqual(ids[0],[0,1])
    def test_empty_eligible(self):
        u,i,y=towers.fixture();model,_=towers.fit(u,i,y,steps=0);v,_=towers.encode(i,model[1]);ids,_=towers.retrieve(u,v,model[0],eligible=np.zeros(len(i),bool));self.assertTrue(all(row==[] for row in ids))
    def test_invalid(self):
        u,i,y=towers.fixture();model,_=towers.fit(u,i,y,steps=0)
        with self.assertRaises(ValueError):towers.objective_gradient(u,i,np.full(9,6),model)
        with self.assertRaises(ValueError):towers.fit(u,i,y,dimension=0)


class SequentialRecommendation(unittest.TestCase):
    def test_hand_smoothing(self):
        m=sequential.fit([[0,1],[0,1],[0,2]],vocabulary=3,order=1,alpha=.5);p,c=sequential.predict(m,[0]);np.testing.assert_allclose(p,[.5/4.5,2.5/4.5,1.5/4.5]);self.assertEqual(c,(0,))
    def test_order_matters(self):
        d=sequential.demo();a,b=d['same_bag'];self.assertEqual(a['bag'],b['bag']);self.assertNotEqual(a['probabilities'],b['probabilities'])
    def test_order_two_resolves_same_last_item(self):
        d=sequential.demo();self.assertEqual([r['hit_at_1'] for r in d['rows']],[0,.5,1]);self.assertEqual(d['rows'][1]['probabilities'][0],d['rows'][1]['probabilities'][1]);self.assertNotEqual(d['rows'][2]['probabilities'][0],d['rows'][2]['probabilities'][1])
    def test_backoff(self):
        d=sequential.demo();self.assertEqual(d['backoff_context'],[1]);np.testing.assert_allclose(d['backoff_probabilities'],d['rows'][1]['probabilities'][0])
    def test_future_cutoff(self):
        a=[(1,0),(2,1),(3,3)];self.assertEqual(sequential.before(a,2),sequential.before(a+[(4,4)],2));self.assertEqual(sequential.before(a,2),[0,1])
    def test_no_cross_session_transition(self):
        m=sequential.fit([[0,1],[2,3]],vocabulary=4);self.assertEqual(m['transitions'],2);self.assertNotIn((1,),m['counts']);self.assertEqual(m['counts'][()][2],0)
    def test_empty_history_and_training(self):
        m=sequential.fit([],vocabulary=3);p,c=sequential.predict(m,[]);np.testing.assert_allclose(p,[1/3]*3);self.assertEqual(c,())
    def test_counts_and_invalid(self):
        self.assertEqual(sequential.demo()['training_transitions'],66)
        with self.assertRaises(ValueError):sequential.fit([[0,5]])
        with self.assertRaises(ValueError):sequential.before([(2,1),(1,0)],2)


class RankingObjectives(unittest.TestCase):
    def test_three_gradients(self):
        rng=np.random.default_rng(6);x=rng.normal(size=(2,3,4));y=np.array([[2,1,0],[0,2,1]]);w=np.array([.2,-.3,.1,.4])
        for kind in ['pointwise','pairwise','listwise']:
            _,g=ranking.loss_gradient(x,y,w,kind,.03)
            for k in range(4):
                a=w.copy();b=w.copy();a[k]+=1e-5;b[k]-=1e-5;fd=(ranking.loss_gradient(x,y,a,kind,.03)[0]-ranking.loss_gradient(x,y,b,kind,.03)[0])/2e-5;self.assertAlmostEqual(fd,g[k],places=8)
    def test_score_shift(self):
        d=ranking.demo()['offset_example'];self.assertNotAlmostEqual(*d['pointwise']);self.assertAlmostEqual(*d['pairwise']);self.assertAlmostEqual(*d['listwise'])
    def test_hand_loss(self):
        self.assertAlmostEqual(ranking.demo()['hand']['tied_pair_loss'],math.log(2))
    def test_hand_ndcg(self):
        self.assertAlmostEqual(ranking.ndcg([2,1,0],[1,2,0],2),(1+3/math.log2(3))/(3+1/math.log2(3)))
    def test_training_loss_and_rank(self):
        rows=ranking.demo()['rows']
        for r in rows:self.assertLess(r['loss'][1],r['loss'][0])
        self.assertLess(rows[0]['ndcg'][0],1);self.assertEqual(rows[1]['ndcg'],[1,1,1]);self.assertEqual(rows[2]['ndcg'],[1,1,1])
    def test_stable_extreme_pair(self):
        x=np.array([[[1.],[-1.]]]);loss,g=ranking.loss_gradient(x,[[1,0]],[-1000.],regularization=0);self.assertEqual(loss,2000);np.testing.assert_equal(g,[-2])
    def test_ties_and_empty_gain(self):
        self.assertIsNone(ranking.ndcg([0,0],[1,2]));self.assertEqual(ranking.ndcg([1,0],[0,0],1),1)
        with self.assertRaises(ValueError):ranking.loss_gradient([[[1],[2]]],[[0,0]],[1],kind='listwise')
        with self.assertRaises(ValueError):ranking.loss_gradient([[[1],[2]]],[[1,1]],[1],kind='pairwise')
    def test_invalid(self):
        with self.assertRaises(ValueError):ranking.loss_gradient([[[1],[2]]],[[1,-1]],[1])
        with self.assertRaises(ValueError):ranking.ndcg([1],[1],0)


class ColdStart(unittest.TestCase):
    def test_four_disjoint_quadrants(self):
        d=cold.demo();self.assertEqual((d['training_pairs'],d['test_pairs']),(27,37));self.assertEqual([v['count'] for v in d['metrics']['hybrid'].values()],[9,12,12,4]);self.assertEqual(sum(v['count'] for v in d['metrics']['hybrid'].values()),37)
    def test_unknown_ids_have_no_indicator(self):
        d=cold.demo();np.testing.assert_equal(d['both_cold_features'][1:13],np.zeros(12));self.assertTrue(any(v!=0 for v in d['both_cold_features'][13:]))
    def test_ridge_normal_equations(self):
        x=np.array([[1.,2.],[1.,-1.],[1.,.5]]);y=np.array([2.,-1.,1.]);w=cold.fit(x,y,.2);np.testing.assert_allclose((x.T@x+np.diag([0,.2]))@w,x.T@y)
    def test_targets_outside_train_cannot_change_fit(self):
        u,i,p,y,mask=cold.fixture();ku=set(p[mask,0]);ki=set(p[mask,1]);x=cold.features(p,u,i,ku,ki);w=cold.fit(x[mask],y[mask]);changed=y.copy();changed[~mask]+=100;np.testing.assert_array_equal(w,cold.fit(x[mask],changed[mask]))
    def test_metadata_availability(self):
        d=cold.demo();a=d['metrics']['hybrid'];b=d['missing_user_metadata'];self.assertEqual(a['warm/warm'],b['warm/warm']);self.assertGreater(b['new-user/warm']['rmse'],a['new-user/warm']['rmse']*10)
    def test_synthetic_cross_signal(self):
        d=cold.demo()
        for k,v in d['metrics']['hybrid'].items():self.assertLess(v['rmse'],d['metrics']['id-only'][k]['rmse'])
    def test_json_serialization(self):
        d=cold.demo();self.assertEqual(json.loads(json.dumps(d,allow_nan=False)),d)
    def test_missing_quadrant_and_invalid(self):
        out=cold.audit([[0,0]],[1],[1],{0},{0});self.assertIsNone(out['new-user/new-item']['rmse'])
        with self.assertRaises(ValueError):cold.fit([[0,1]],[1])
        with self.assertRaises(ValueError):cold.fit([[1,1]],[1],regularization=0)


class RecommendationDiversity(unittest.TestCase):
    def test_endpoint_relevance(self):
        d=diversity.demo();self.assertEqual(d['rows'][0]['selected'],[0,1,2])
    def test_hand_choice(self):
        r=[1,.9,.6];s=np.array([[1,1,0],[1,1,0],[0,0,1]])
        selected,trace=diversity.rerank(r,s,k=2,weight=.5);self.assertEqual(selected,[0,2]);self.assertAlmostEqual(trace[1]['objective'],.3)
    def test_more_diverse_can_be_less_relevant(self):
        a,b,c=diversity.demo()['rows'];self.assertGreater(c['mean_dissimilarity'],b['mean_dissimilarity']);self.assertLess(c['mean_relevance'],b['mean_relevance']);self.assertEqual(c['selected'],[0,3,5])
    def test_pair_sum_and_mean(self):
        d=diversity.demo();row=d['rows'][1];self.assertEqual(row['pairs'],3);self.assertAlmostEqual(row['pair_sum']/3,row['mean_similarity']);self.assertAlmostEqual(row['mean_dissimilarity']+row['mean_similarity'],1)
    def test_permutation_insensitive(self):
        d=diversity.demo();expected={k:d['rows'][1][k] for k in ['mean_relevance','pair_sum','mean_similarity','mean_dissimilarity','category_coverage','pairs']};self.assertEqual(expected,d['reversed_metrics'])
    def test_candidate_and_relevance_filters(self):
        d=diversity.demo();self.assertEqual(d['restricted'],[0,1,2]);self.assertEqual(d['filtered'],[0,3,4])
    def test_zero_budget_and_negative_similarity(self):
        self.assertEqual(diversity.rerank([1],[[1]],k=0)[0],[])
        s=[[1,-1,0],[-1,1,0],[0,0,1]];selected,trace=diversity.rerank([1,.8,.9],s,weight=0,k=2);self.assertEqual(selected,[0,1]);self.assertEqual(trace[1]['max_similarity'],-1)
    def test_no_pair_metric_and_invalid(self):
        self.assertIsNone(diversity.measures([0],[1],[[1]],['a'])['mean_similarity'])
        with self.assertRaises(ValueError):diversity.rerank([1],[[1]],weight=2)
        with self.assertRaises(ValueError):diversity.rerank([1],[[1]],eligible=[0,0])
        with self.assertRaises(ValueError):diversity.similarities([[0,0]])


if __name__=='__main__':unittest.main()
