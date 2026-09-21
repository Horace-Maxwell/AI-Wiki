"""Hand calculations, exhaustive references and graph invariants for four articles."""
import unittest
import numpy as np
import late,ann,hnsw,pq

class Late(unittest.TestCase):
 def test_hand_scores(self):np.testing.assert_allclose(late.demo()['maxsim'],[2,np.sqrt(2),1])
 def test_loop_reference(self):
  rng=np.random.default_rng(5);q=late.normalize(rng.normal(size=(5,3)));d=late.normalize(rng.normal(size=(7,3)))
  expected=sum(max(sum(float(a*b) for a,b in zip(u,v)) for v in d) for u in q)
  self.assertAlmostEqual(late.maxsim(q,d)['score'],expected)
 def test_mask_negative(self):
  self.assertEqual(late.maxsim([[1,0]],[[-1,0],[1,0]],[True,False])['score'],-1)
  with self.assertRaises(ValueError):late.maxsim([[1,0]],[[1,0]],[False])
 def test_permutation_and_duplicates(self):
  q=[[1,0],[0,1]];d=[[0,1],[1,0]]
  self.assertEqual(late.maxsim(q,d)['score'],late.maxsim(q[::-1],d[::-1])['score'])
  self.assertEqual(late.maxsim(q,d+d)['score'],2);self.assertEqual(late.maxsim(q+q,d)['score'],4)
 def test_pooling_collision_and_asymmetry(self):
  r=late.demo();self.assertAlmostEqual(r['pooled_cosine'][0],r['pooled_cosine'][1]);self.assertNotEqual(r['forward'],r['reverse'])
 def test_extension_monotonicity(self):
  q=[[1,0]];self.assertGreaterEqual(late.maxsim(q,[[-1,0],[0,1]])['score'],late.maxsim(q,[[-1,0]])['score'])
 def test_bad_and_extreme(self):
  np.testing.assert_allclose(late.normalize([[1e308,1e308],[1e-300,1e-300]]),np.full((2,2),2**-.5))
  for x in [[[0,0]],[[np.nan,1]]]:
   with self.assertRaises(ValueError):late.maxsim([[1,0]],x)

class ANN(unittest.TestCase):
 def test_exact_hand(self):self.assertEqual(ann.rank([0,0],[[1,0],[-1,0],[0,2]],range(3),2),[0,1])
 def test_all_probes(self):
  x,q=ann.fixture();c,l=ann.fit_centroids(x)
  for query in q: self.assertEqual(ann.search(query,x,c,l,len(c))['ids'],ann.rank(query,x,range(len(x)),5))
 def test_nested_pools(self):
  x,q=ann.fixture();c,l=ann.fit_centroids(x);truth=set(ann.rank(q[0],x,range(len(x)),5));last=0
  for count in range(1,9):
   r=ann.search(q[0],x,c,l,count);hits=len(set(r['ids'])&truth);self.assertGreaterEqual(hits,last);last=hits
 def test_training_centroid_condition(self):
  x,_=ann.fixture();c,l=ann.fit_centroids(x)
  for i in range(len(c)):np.testing.assert_allclose(c[i],x[l==i].mean(axis=0))
 def test_filter_ceiling(self):
  r=ann.demo();self.assertEqual(r['filtered_post'],[]);self.assertEqual(len(r['filtered_pre']),5)
 def test_metric_convention(self):self.assertEqual(ann.demo()['metric_example'],dict(dot_winner=0,cosine_winner=1,l2_winner=1))
 def test_duplicates_empty_filter_invalid(self):
  x=np.ones((6,2));c,l=ann.fit_centroids(x,3);self.assertEqual(ann.search([1,1],x,c,l,3,2)['ids'],[0,1]);self.assertEqual(ann.search([1,1],x,c,l,3,2,set())['ids'],[])
  with self.assertRaises(ValueError):ann.fit_centroids(x,7)
  with self.assertRaises(ValueError):ann.search([1,1],x,c,l,0)

class HNSW(unittest.TestCase):
 def test_empty_and_single(self):
  idx=hnsw.HNSW(2);self.assertEqual(idx.search([0,0])['ids'],[]);idx.add([1,1],level=0);self.assertEqual(idx.search([0,0])['ids'],[0])
 def test_invariants(self):
  x,_=hnsw.fixture();idx=hnsw.HNSW(4)
  for row in x:idx.add(row)
  self.assertEqual(idx.levels[idx.entry],idx.top)
  for level,graph in enumerate(idx.graph):
   self.assertEqual(set(graph),{i for i,l in enumerate(idx.levels) if l>=level})
   for i,neighbors in graph.items():self.assertNotIn(i,neighbors);self.assertTrue(neighbors<=graph.keys());self.assertLessEqual(len(neighbors),8 if level==0 else 4)
 def test_complete_graph_reference(self):
  x=np.array([[0.,0.],[1,0],[-1,0],[0,1],[0,-1],[2,2]])
  idx=hnsw.HNSW(2,m=8,ef_construction=12)
  for row in x:idx.add(row,level=0)
  for q in [[0,0],[.2,.3],[3,4]]:
   expected=sorted(range(len(x)),key=lambda i:(sum((float(a)-float(b))**2 for a,b in zip(q,x[i])),i))[:3]
   self.assertEqual(idx.search(q,3,6)['ids'],expected)
 def test_neighbor_diversity(self):
  idx=hnsw.HNSW(2);idx.vectors=[np.array(x,dtype=float) for x in [[1,0],[1.1,0],[0,2]]]
  self.assertEqual(idx.select(np.zeros(2),[0,1,2],2),[0,2]);idx.heuristic=False;self.assertEqual(idx.select(np.zeros(2),[0,1,2],2),[0,1])
 def test_seed_and_upper_entry(self):
  x,_=hnsw.fixture();a=hnsw.HNSW(4);b=hnsw.HNSW(4)
  for row in x[:25]:a.add(row);b.add(row)
  self.assertEqual(a.levels,b.levels);self.assertEqual(a.graph,b.graph)
  i=a.add([0,0,0,0],level=12);self.assertEqual(a.entry,i);self.assertEqual(a.top,12)
 def test_search_quality_and_cost(self):
  r=hnsw.demo();np.testing.assert_allclose([x['recall_at5'] for x in r['rows']],[.94,.99,1,1]);self.assertGreater(r['rows'][-1]['mean_distance_calls'],120);self.assertGreater(r['build_distance_calls'],0)
 def test_invalid_and_duplicate(self):
  idx=hnsw.HNSW(2)
  with self.assertRaises(ValueError):idx.search([0,0],5,4)
  with self.assertRaises(ValueError):idx.add([np.inf,0])
  with self.assertRaises(ValueError):idx.add([0,0],level=-1)
  for _ in range(5):idx.add([1,1],level=0)
  self.assertEqual(idx.search([1,1],3,5)['ids'],[0,1,2])

class PQ(unittest.TestCase):
 def test_hand_codebook(self):
  books=np.array([[[0.],[2.]],[[0.],[4.]]]);x=np.array([[.1,3.8],[1.9,.1]]);codes=pq.encode(x,books)
  np.testing.assert_array_equal(codes,[[0,1],[1,0]]);np.testing.assert_allclose(pq.adc([1,1],codes,books),[10,2]);np.testing.assert_allclose(pq.adc([1,1],codes,books,True),[16,4])
 def test_lookup_equals_decode(self):
  train,x,q=pq.fixture();books,_=pq.fit(train,4);codes=pq.encode(x,books);decoded=pq.decode(codes,books)
  for query in q:np.testing.assert_allclose(pq.adc(query,codes,books),pq.squared(query[None,:],decoded)[0],rtol=1e-12,atol=1e-12)
  from unittest.mock import patch
  with patch.object(pq,'decode',side_effect=AssertionError('ADC must not reconstruct database')):self.assertEqual(len(pq.adc(q[0],codes,books)),len(x))
 def test_lloyd_nonincrease(self):
  train,_,_=pq.fixture();_,histories=pq.fit(train,4)
  for history in histories:self.assertTrue(np.all(np.diff(history)<=1e-10))
 def test_distortion_decomposes(self):
  train,x,_=pq.fixture();books,_=pq.fit(train,4);decoded=pq.decode(pq.encode(x,books),books)
  self.assertAlmostEqual(np.sum((x-decoded)**2),sum(np.sum((a-b)**2) for a,b in zip(np.split(x,4,axis=1),np.split(decoded,4,axis=1))))
 def test_triangle_bound(self):
  train,x,q=pq.fixture();books,_=pq.fit(train,4);codes=pq.encode(x,books);error=np.linalg.norm(x-pq.decode(codes,books),axis=1)
  for query in q:self.assertTrue(np.all(np.abs(np.sqrt(pq.squared(query[None,:],x)[0])-np.sqrt(pq.adc(query,codes,books)))<=error+1e-12))
 def test_bytes_and_quality(self):
  r=pq.demo();self.assertEqual(r['original_database_bytes'],8192);self.assertEqual([x['code_bytes'] for x in r['rows']],[128,256,512,1024]);self.assertEqual([x['codebook_bytes'] for x in r['rows']],[512]*4);self.assertEqual([x['ideal_bits'] for x in r['rows']],[3,6,12,24]);np.testing.assert_allclose([x['adc_recall_at5'] for x in r['rows']],[.2,.36,.56,.77])
 def test_bad_input_and_identical(self):
  with self.assertRaises(ValueError):pq.fit(np.ones((5,3)),2,2)
  books,_=pq.fit(np.ones((5,4)),2,3);codes=pq.encode(np.ones((2,4)),books);np.testing.assert_array_equal(pq.decode(codes,books),np.ones((2,4)))
  with self.assertRaises(ValueError):pq.decode([[3,0]],books)

if __name__=='__main__':unittest.main(verbosity=2)
