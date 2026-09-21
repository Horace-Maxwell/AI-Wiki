"""Independent oracles and boundary cases, reusable against actual manuscript code."""
import itertools,math,unittest
import numpy as np
import retrieval,inverted,boolean,bm25,vector

class Retrieval(unittest.TestCase):
 def test_authored_relevance(self):
  d=retrieval.demo();a=d['results'];self.assertEqual(a['lexical']['ranking'][:4],[0,5,7,1]);self.assertEqual(a['normalized']['ranking'][:4],[0,4,5,7]);self.assertEqual(a['lexical']['cutoffs']['4']['recall_at_k'],.75);self.assertEqual(a['normalized']['cutoffs']['4']['precision_at_k'],1)
 def test_synonym_collision(self):
  d=retrieval.demo()['ambiguous_cycle'];self.assertEqual(d['literal']['metrics']['recall_at_k'],1);self.assertEqual(d['normalized']['metrics']['recall_at_k'],0)
 def test_precision_denominator(self):
  r=retrieval.evaluate([0],{0,2},range(3),4);self.assertEqual(r['precision_at_k'],.25);self.assertEqual(r['recall_at_k'],.5);self.assertEqual(r['returned'],1)
 def test_empty_labels(self):
  r=retrieval.evaluate([],set(),range(3),3);self.assertIsNone(r['recall_at_k']);self.assertEqual(r['precision_at_k'],0);self.assertEqual(r['reciprocal_rank'],0)
 def test_recall_ceiling(self):
  relevant={0,4,5,7};candidates=[0,5,7]
  for order in itertools.permutations(candidates):self.assertEqual(retrieval.evaluate(order,relevant,range(9),3)['recall_at_k'],.75)
 def test_normalization_contract(self):
  self.assertEqual(retrieval.tokens('BRAKE-cable 12'),['brake','cable']);self.assertEqual(retrieval.rank('brake brake'),retrieval.rank('brake'));self.assertEqual(retrieval.rank('quasar'),[]);self.assertEqual(retrieval.rank(''),[])
 def test_domains(self):
  for ranking,rel in [([1,1],{1}),([4],{1}),([1],{4})]:
   with self.assertRaises(ValueError):retrieval.evaluate(ranking,rel,range(3),1)
  with self.assertRaises(ValueError):retrieval.rank('x',[])

class Inverted(unittest.TestCase):
 def test_postings_independent_scan(self):
  idx=inverted.build()
  for t in idx:
   expected={d:[p for p,w in enumerate(inverted.tokens(text)) if w==t] for d,text in enumerate(inverted.DOCUMENTS) if t in inverted.tokens(text)};self.assertEqual(idx[t],expected)
 def test_phrase_scan_oracle(self):
  idx=inverted.build();live=set(range(9))
  for q in ['bicycle brake','brake cable','cable cable','repair bicycle brake','quasar','']:
   words=inverted.tokens(q);expected={}
   for d,text in enumerate(inverted.DOCUMENTS):
    ts=inverted.tokens(text);hits=[i for i in range(len(ts)-len(words)+1) if words and ts[i:i+len(words)]==words]
    if hits:expected[d]=hits
   self.assertEqual(inverted.phrase(q,idx,live),expected)
 def test_repeated_and_live(self):
  idx=inverted.build();self.assertEqual(inverted.phrase('cable cable',idx,set(range(9))),{5:[3,4]});self.assertEqual(inverted.phrase('cable cable',idx,set(range(9))-{5}),{})
 def test_gaps_and_encoding(self):
  self.assertEqual(inverted.gaps([0,3,5,7]),[0,3,2,2]);self.assertEqual(inverted.encode([0,127,128,16384]),[128,255,1,128,1,0,128])
 def test_roundtrip_boundary(self):
  numbers=[0,1,126,127,128,129,16383,16384,2**21,2**31-1];self.assertEqual(inverted.decode(inverted.encode(numbers)),numbers);self.assertEqual(inverted.decode([]),[])
 def test_known_sizes(self):
  r=inverted.demo();self.assertEqual([r[k] for k in ['terms','document_term_pairs','positions']],[16,32,34]);self.assertEqual(r['encoded_docid_bytes'],4);self.assertEqual(r['uncompressed_docid_bytes'],16)
 def test_rejection(self):
  for stream in [[1],[256],[-1],[True],[127]*5+[255]]:
   with self.assertRaises(ValueError):inverted.decode(stream)
  for ids in [[2,1],[1,1],[-1],[True]]:
   with self.assertRaises(ValueError):inverted.gaps(ids)

class Boolean(unittest.TestCase):
 def test_precedence(self):
  r=boolean.demo()['results'];self.assertEqual(r['bicycle OR brake AND cable'],[0,1,2,3,5,7]);self.assertEqual(r['(bicycle OR brake) AND cable'],[0,3,5,7])
 def test_truth_tables(self):
  docs=['','a','b','a b'];idx=boolean.build(docs);u=set(range(4))
  for expression,fn in [('a AND b',lambda a,b:a and b),('a OR b',lambda a,b:a or b),('NOT a',lambda a,b:not a),('NOT (a OR b)',lambda a,b:not(a or b)),('NOT a AND NOT b',lambda a,b:not a and not b)]:
   expected={i for i,d in enumerate(docs) if fn('a' in d.split(),'b' in d.split())};self.assertEqual(boolean.evaluate(boolean.parse(expression),idx,u),expected)
 def test_universe_and_deleted(self):
  idx=boolean.build();u=set(range(9))-{7};self.assertEqual(boolean.evaluate(boolean.parse('NOT quasar'),idx,u),u);self.assertNotIn(7,boolean.evaluate(boolean.parse('bicycle'),idx,u));self.assertIn(6,boolean.evaluate(boolean.parse('NOT bicycle'),idx,u))
 def test_sorted_intersection(self):
  subsets=[list(x) for n in range(5) for x in itertools.combinations(range(4),n)]
  for a,b in itertools.product(subsets,repeat=2):self.assertEqual(boolean.intersect(a,b)[0],sorted(set(a)&set(b)))
 def test_plan_cost(self):
  r=boolean.demo()['plans'];self.assertEqual(r['shortest_first']['result'],r['longest_first']['result']);self.assertEqual(r['shortest_first']['comparisons'],4);self.assertEqual(r['longest_first']['comparisons'],8)
 def test_parser_domain(self):
  for q in ['', 'a b','a AND','OR a','(a','a)','a | b','a; __import__','(' *18+'a'+')'*18]:
   with self.assertRaises(ValueError,msg=q):boolean.parse(q)
 def test_operator_case(self):
  self.assertEqual(boolean.parse('and'),('term','and'));self.assertEqual(boolean.parse('BRAKE'),('term','brake'));self.assertEqual(boolean.parse('NOT NOT a'),('not',('not',('term','a'))))

class BM25(unittest.TestCase):
 def test_statistics(self):
  s=bm25.stats();self.assertEqual(s['n'],8);self.assertEqual(s['average'],34/8);self.assertEqual(s['df']['cable'],4);self.assertEqual(s['counts'][5]['cable'],3)
 def test_hand_score(self):
  r=bm25.rank('a',['a a','b']);expected=math.log(2)*2*2.2/(2+1.2*(.25+.75*2/1.5));self.assertEqual(r[0]['doc'],0);self.assertAlmostEqual(r[0]['score'],expected)
 def test_saturation(self):
  vals=[bm25.factor(t,20,20,1.2,0) for t in range(21)];self.assertEqual(vals[0],0);self.assertTrue(all(a<b for a,b in zip(vals,vals[1:])));self.assertLess(vals[-1],2.2);self.assertTrue(all(a>b for a,b in zip(np.diff(vals),np.diff(vals)[1:])))
 def test_length_and_binary(self):
  self.assertEqual(bm25.factor(2,4,8,1.2,0),bm25.factor(2,32,8,1.2,0));self.assertGreater(bm25.factor(2,4,8),bm25.factor(2,32,8));self.assertEqual(bm25.factor(1,4,8,0),1);self.assertEqual(bm25.factor(3,4,8,0),1)
 def test_idf_variant(self):
  self.assertLess(bm25.idf(8,5,False),0);self.assertGreater(bm25.idf(8,5),0);self.assertAlmostEqual(bm25.idf(8,4,False),0)
 def test_empty_and_query_duplicates(self):
  self.assertEqual(bm25.rank('a',['','']),[]);self.assertEqual(bm25.rank(''),[]);self.assertEqual(bm25.rank('quasar'),[]);self.assertEqual(bm25.rank('brake brake'),bm25.rank('brake'))
 def test_domains(self):
  for args in [(2,1,1,1.2,.75),(1,2,0,1.2,.75),(1,2,1,-1,.75),(1,2,1,1.2,float('nan'))]:
   with self.assertRaises(ValueError):bm25.factor(*args)
  with self.assertRaises(ValueError):bm25.idf(2,3)

class Vector(unittest.TestCase):
 def test_hand_cosine(self):
  q=vector.unit([1.,0.]);self.assertAlmostEqual(float(vector.unit([1.,1.])@q),1/math.sqrt(2));self.assertAlmostEqual(float(vector.unit([2.,2.])@q),1/math.sqrt(2))
 def test_distance_identity(self):
  a=vector.unit([1,2,3]);b=vector.unit([3,1,0]);self.assertAlmostEqual(float(np.sum((a-b)**2)),2*(1-float(a@b)))
 def test_order_loss(self):
  d=vector.demo();self.assertTrue(d['order_collision']);self.assertEqual(d['scores'][0],d['scores'][7]);self.assertEqual(d['scores'][4],0)
 def test_idf_and_weights(self):
  m=vector.fit(['a a','a b','']);self.assertAlmostEqual(m['idf'][0],math.log(4/3)+1);v=vector.weights(m['counts'][0],m['vocab'],m['idf']);self.assertAlmostEqual(v[0],(1+math.log(2))*(1+math.log(4/3)+1-1));self.assertEqual(v[1],0)
 def test_zero_vectors(self):
  np.testing.assert_equal(vector.unit([0.,0.]),[0,0]);self.assertEqual(vector.rank('quasar'),[]);self.assertEqual(vector.rank(''),[]);self.assertEqual(vector.rank('a',['','']),[])
 def test_finite_extremes(self):
  np.testing.assert_allclose(vector.unit([1e308,1e308]),[1/math.sqrt(2)]*2,rtol=1e-14);np.testing.assert_allclose(vector.unit([1e-308,1e-308]),[1/math.sqrt(2)]*2,rtol=1e-14)
 def test_domains(self):
  for v in [[float('nan')],[float('inf')],[[1]]]:
   with self.assertRaises(ValueError):vector.unit(v)
  with self.assertRaises(ValueError):vector.fit([])

if __name__=='__main__':unittest.main(verbosity=2)
