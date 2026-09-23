import itertools
import json
import math
from pathlib import Path
import tempfile
import unittest
import numpy as np
import vdb
import chunks
import expansion
import feedback
import ragmodel
import rageval
import graphrag


class VectorDatabase(unittest.TestCase):
    def test_restart_and_filter(self):
        d=vdb.demo(); self.assertEqual(d['restarted'],[(.25,'lyra')]); self.assertEqual(d['before'],[(1.,'orion'),(4.,'lyra')])
    def test_snapshot_isolation(self):
        d=vdb.demo(); self.assertEqual(d['snapshot'],d['before']); self.assertNotEqual(d['snapshot'],d['updated'])
    def test_versions(self):
        with tempfile.TemporaryDirectory() as p:
            f=str(Path(p)/'a.db'); s=vdb.Store(f); s.close()
            for dim,enc in [(3,'museum-v1'),(2,'museum-v2')]:
                with self.assertRaises(ValueError):vdb.Store(f,dim,enc)
    def test_atomic_invalid_update(self):
        s=vdb.Store(':memory:'); s.put('a','x',[1,0],'old')
        for bad in [[1],[math.nan,0],[math.inf,0]]:
            with self.assertRaises(ValueError):s.put('a','x',bad,'bad')
        self.assertEqual(s.search([0,0],'x'),[(1.,'a')]); s.close()
    def test_ties_empty_and_k(self):
        s=vdb.Store(':memory:'); s.put('b','x',[1,0],''); s.put('a','x',[-1,0],'')
        self.assertEqual(s.search([0,0],'x',9),[(1.,'a'),(1.,'b')]); self.assertEqual(s.search([0,0],'none'),[]); self.assertEqual(s.search([0,0],'x',0),[])
        with self.assertRaises(ValueError):s.search([0,0],'x',-1)
        s.close()
    def test_upsert_and_delete(self):
        s=vdb.Store(':memory:'); s.put('a','x',[1,0],''); s.put('a','x',[2,0],'')
        self.assertEqual(s.search([0,0],'x'),[(4.,'a')]); s.delete('a'); s.delete('a'); self.assertEqual(s.search([0,0],'x'),[]); s.close()
    def test_sql_parameter_data(self):
        s=vdb.Store(':memory:'); odd="x' OR 1=1 --"; s.put('a',odd,[0,0],'')
        self.assertEqual(s.search([0,0],'x'),[]); self.assertEqual(s.search([0,0],odd),[(0.,'a')]); s.close()


class Chunking(unittest.TestCase):
    def test_offsets(self):
        text='  中文\tA.\n B C!  '
        for group in [chunks.fixed(text,2,1),chunks.sentences(text)]:
            for c in group:self.assertEqual(text[c['start']:c['end']],c['text'])
    def test_coverage_example(self):
        d=chunks.demo(); self.assertEqual([x['coverage'] for x in d['methods']],[0.,1.,1.]); self.assertEqual(d['original_tokens'],16)
    def test_overlap_cost(self):
        d=chunks.demo(); rows=d['methods']; self.assertGreater(rows[1]['stored_tokens'],rows[0]['stored_tokens']); self.assertLess(rows[1]['budget_coverage'],rows[2]['budget_coverage'])
    def test_whitespace_not_bpe(self):
        self.assertEqual(len(chunks.spans('人工智能百科')),1); self.assertEqual(chunks.fixed('',5),[])
    def test_invalid(self):
        for size,overlap in [(0,0),(3,3),(3,-1),(2.5,0)]:
            with self.assertRaises(ValueError):chunks.fixed('a b c',size,overlap)
        with self.assertRaises(ValueError):chunks.packed([], -1)
    def test_budget_and_duplicates(self):
        cs=chunks.sentences(chunks.TEXT); chosen,cost=chunks.packed(cs+cs,18)
        self.assertEqual(len(chosen),2); self.assertEqual(cost,16); self.assertEqual(chunks.packed(cs,7),([],0))
    def test_parent_recovery(self):
        d=chunks.demo(); self.assertEqual(len(d['parent_spans']),2)
        for p in d['parent_spans']:self.assertEqual(chunks.TEXT[p['start']:p['end']],p['text'])


class QueryExpansion(unittest.TestCase):
    def test_cosine_hand(self):
        self.assertAlmostEqual(expansion.cosine({'a':1},{'a':1,'b':1}),1/math.sqrt(2))
    def test_rank_and_drift(self):
        rows=expansion.demo()['trials']; self.assertEqual([r['ranking'][0][1] for r in rows],[0,1,0]); self.assertEqual([r['recall_at_2'] for r in rows],[.5,1.,0.])
    def test_identity(self):
        q={'a':1}; self.assertEqual(expansion.expand(q,{'b':1},0),{'a':1,'b':0}); self.assertEqual(q,{'a':1})
    def test_weight(self):
        self.assertEqual(expansion.expand({'a':1},{'a':2,'b':1},.5),{'a':2,'b':.5})
    def test_pseudo_normalization(self):
        q={'jaguar':1}; p=expansion.pseudo(q,depth=2,weight=2)
        self.assertAlmostEqual(sum(p.values())-sum(q.values()),2)
    def test_invalid(self):
        for w in [-1,math.nan,math.inf]:
            with self.assertRaises(ValueError):expansion.expand({}, {}, w)
        for k in [0,5,1.5]:
            with self.assertRaises(ValueError):expansion.pseudo({},k)
    def test_unknown_and_ties(self):
        self.assertEqual(expansion.rank({'unseen':1})[0],(0.,0)); self.assertEqual(expansion.cosine({},{}),0.)


class RetrievalFeedback(unittest.TestCase):
    def test_rocchio_hand(self):
        np.testing.assert_allclose(feedback.rocchio([1,0,0],[[1,1,0]],[[1,0,1]]),[1.5,.75,0])
    def test_empty_groups(self):
        np.testing.assert_allclose(feedback.rocchio([1,2],[],[],alpha=2),[2,4]); np.testing.assert_equal(feedback.rocchio([0,0],[],[[1,1]]),[0,0])
    def test_em_monotone(self):
        p,h=feedback.mixture([8,6,6],[.8,.1,.1]); self.assertTrue(np.all(np.diff(h)>=-1e-12)); self.assertAlmostEqual(p.sum(),1); self.assertLess(p[0],.01); self.assertAlmostEqual(p[1],p[2])
    def test_no_noise_empirical(self):
        p,h=feedback.mixture([2,3,5],[.2,.3,.5],noise=0); np.testing.assert_allclose(p,[.2,.3,.5])
    def test_zero_count_zero_noise(self):
        p,h=feedback.mixture([2,0],[.5,.5],noise=0,steps=3)
        np.testing.assert_equal(p,[1,0]); self.assertTrue(np.isfinite(h).all())
    def test_em_one_step(self):
        p,h=feedback.mixture([2,3],[.8,.2],noise=.5,steps=1)
        a=np.array([2*.5/(.5+.8),3*.5/(.5+.2)]); np.testing.assert_allclose(p,a/a.sum())
    def test_holdout_drift(self):
        d=feedback.demo(); self.assertEqual(d['heldout_orders'][1][0],2); self.assertEqual(d['heldout_orders'][2][0],1)
    def test_invalid(self):
        for c,b in [([0,0],[.5,.5]),([1,-1],[.5,.5]),([1,2],[1,0])]:
            with self.assertRaises(ValueError):feedback.mixture(c,b)
        with self.assertRaises(ValueError):feedback.rocchio([1,2],[[1]],[])


class RAG(unittest.TestCase):
    def test_gradient(self):
        w=np.arange(8,dtype=float).reshape(2,2,2)/10; r=[.7,.3]; y=[0,1]; loss,grad,post=ragmodel.objective(w,r,y)
        for ix in np.ndindex(w.shape):
            a=w.copy(); b=w.copy(); a[ix]+=1e-5; b[ix]-=1e-5
            fd=(ragmodel.objective(a,r,y)[0]-ragmodel.objective(b,r,y)[0])/2e-5
            self.assertAlmostEqual(fd,grad[ix],places=8)
        self.assertAlmostEqual(post.sum(),1)
    def test_normalized_joint(self):
        w=np.arange(8,dtype=float).reshape(2,2,2)
        for mode in ['sequence','token']:self.assertAlmostEqual(sum(ragmodel.sequence_distribution(w,[.3,.7],mode).values()),1)
    def test_marginals_hand(self):
        w=np.log([[[.9,.1],[.9,.1]],[[.1,.9],[.1,.9]]])
        self.assertAlmostEqual(ragmodel.sequence_distribution(w,[.5,.5])['01'],.09)
        self.assertAlmostEqual(ragmodel.sequence_distribution(w,[.5,.5],'token')['01'],.25)
    def test_one_token_equivalence(self):
        w=np.array([[[1,2]],[[3,1]]],float)
        self.assertEqual(ragmodel.sequence_distribution(w,[.5,.5]),ragmodel.sequence_distribution(w,[.5,.5],'token'))
    def test_actual_training(self):
        w,h=ragmodel.train(); self.assertLess(h[-1],.13); self.assertTrue(np.all(np.diff(h)<=1e-12)); self.assertGreater(np.linalg.norm(w),1)
    def test_retrieval_swap(self):
        d=ragmodel.demo(); self.assertEqual(d['generated'],'00'); self.assertEqual(max(d['swapped'],key=d['swapped'].get),'11'); self.assertLess(d['ambiguous_sequence']['01'],d['ambiguous_token']['01'])
    def test_stability_and_invalid(self):
        w=np.array([[[1000,-1000]]],float); loss,g,p=ragmodel.objective(w,[1],[1]); self.assertTrue(np.isfinite(loss)); self.assertAlmostEqual(loss,2000)
        with self.assertRaises(ValueError):ragmodel.objective(w,[.5],[0])
        with self.assertRaises(ValueError):ragmodel.train(rate=0)


class RAGEvaluation(unittest.TestCase):
    def test_stale_faithful_false(self):
        d=rageval.demo()['cases'][1]; self.assertEqual(d['faithfulness'],1); self.assertEqual(d['correctness'],0); self.assertEqual(d['recall'],0)
    def test_unsupported_true(self):
        d=rageval.demo()['cases'][2]; self.assertEqual(d['correctness'],1); self.assertEqual(d['faithfulness'],0); self.assertEqual(d['citation_precision'],0)
    def test_mixed(self):
        d=rageval.demo()['cases'][3]; self.assertEqual(d['faithfulness'],.5); self.assertEqual(d['correctness'],.5); self.assertEqual(d['citation_coverage'],.5)
    def test_abstention(self):
        d=rageval.demo()['cases'][4]; self.assertIsNone(d['faithfulness']); self.assertIsNone(d['recall']); self.assertTrue(d['appropriate_decision'])
    def test_citation_assignment(self):
        d=rageval.score(['new','lyra'],['orion_tuesday'],{'orion_tuesday':['lyra']},['new'])
        self.assertEqual(d['faithfulness'],1); self.assertEqual(d['citation_precision'],0)
    def test_wilson(self):
        low,high=rageval.wilson(8,10); self.assertAlmostEqual(low,.4901568,places=6); self.assertAlmostEqual(high,.9433191,places=6)
        self.assertAlmostEqual(rageval.wilson(0,10)[0],0); self.assertAlmostEqual(rageval.wilson(10,10)[1],1)
    def test_invalid(self):
        with self.assertRaises(ValueError):rageval.score(['new','new'],[],{},[])
        with self.assertRaises(ValueError):rageval.score(['new'],['orion_tuesday'],{'orion_tuesday':['old']},['new'])
        with self.assertRaises(ValueError):rageval.wilson(0,0)


class GraphRAG(unittest.TestCase):
    def test_all_partitions(self):
        self.assertEqual(len(list(graphrag.partitions(6))),203); self.assertEqual(len(list(graphrag.partitions(3))),5)
    def test_best_partition(self):
        p,q,n=graphrag.communities(); self.assertEqual(p,(0,0,0,1,1,1)); self.assertAlmostEqual(q,17/38)
    def test_null_model(self):
        self.assertAlmostEqual(graphrag.modularity(graphrag.NODES,graphrag.EDGES,[0]*6),0)
    def test_bridge_preserved(self):
        d=graphrag.demo(); self.assertEqual(d['communities'][0]['bridge_sources'],['s7']); self.assertEqual(d['global_sources'],['s1','s2','s3','s4','s5','s6','s7'])
    def test_local_global(self):
        d=graphrag.demo(); self.assertEqual(d['local_sources'],['s1','s2']); self.assertEqual(d['source_coverage'],[2/7,1])
    def test_relabel_invariance(self):
        p,q,n=graphrag.communities(); self.assertAlmostEqual(graphrag.modularity(graphrag.NODES,graphrag.EDGES,[7-x for x in p]),q)
    def test_empty_edges_and_invalid(self):
        self.assertEqual(graphrag.modularity(['A'],[],[0]),0)
        with self.assertRaises(ValueError):list(graphrag.partitions(9))
        with self.assertRaises(ValueError):graphrag.modularity(['A'],[('A','B',1,'x')],[0])


if __name__ == '__main__':
    unittest.main()
