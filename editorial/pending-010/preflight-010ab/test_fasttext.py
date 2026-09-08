import copy,math,unittest
import numpy as np
import fasttext as m


def numeric_gradient(p,inputs,target,negatives,aggregation,epsilon=1e-6):
    result={k:np.zeros_like(v) for k,v in p.items()}
    for key,array in p.items():
        for index in np.ndindex(array.shape):
            plus={k:v.copy() for k,v in p.items()};minus={k:v.copy() for k,v in p.items()}
            plus[key][index]+=epsilon;minus[key][index]-=epsilon
            result[key][index]=(m.loss_gradient(plus,inputs,target,negatives,aggregation)[0]-m.loss_gradient(minus,inputs,target,negatives,aggregation)[0])/(2*epsilon)
    return result


class FastTextChecks(unittest.TestCase):
    def test_trigram_example_and_boundary_markers(self):
        self.assertEqual(m.substrings('where',3,3),['<wh','whe','her','ere','re>'])
        self.assertEqual(m.substrings('a',1,1),['a'])
        self.assertEqual(m.substrings('a',4,4),[])
    def test_unicode_ngrams_count_codepoints_not_utf8_bytes_or_graphemes(self):
        self.assertEqual(m.substrings('é',1,2),['<é','é','é>'])
        self.assertEqual(m.substrings('研究',3,3),['<研究','研究>'])
        self.assertIn('\u0301',m.substrings('e\u0301',1,1));self.assertNotEqual(m.substrings('é'),m.substrings('e\u0301'))
    def test_ascii_hash_known_value_and_unsigned_empty_basis(self):
        self.assertEqual(m.hash32('a'),3826002220);self.assertEqual(m.hash32('a',False),3826002220)
        self.assertEqual(m.hash32(''),2166136261)
    def test_legacy_signed_nonascii_hash_has_declared_byte_semantics(self):
        # UTF-8 C3 A9; legacy promotion uses FFFFFFC3 and FFFFFFA9.
        expected=((((2166136261^0xffffffc3)*16777619)&0xffffffff)^0xffffffa9)*16777619&0xffffffff
        self.assertEqual(m.hash32('é'),expected);self.assertNotEqual(m.hash32('é'),m.hash32('é',False))
        self.assertTrue(0<=m.hash32('研究')<2**32)
    def test_whole_word_row_is_separate_from_hashed_substrings(self):
        model=m.build([['where','her']],minn=3,maxn=3,buckets=7);rows=m.features(model,'where')
        self.assertEqual(rows[0],{'id':model['index']['where'],'text':'where','kind':'whole_word','seen_gram':None})
        self.assertEqual([r['text'] for r in rows[1:]],['<wh','whe','her','ere','re>'])
        self.assertTrue(all(r['id']>=len(model['words']) for r in rows[1:]))
    def test_repeated_raw_substrings_are_not_deduplicated(self):
        model=m.build([['aaaa','other']],minn=3,maxn=3,buckets=97);rows=m.features(model,'aaaa')
        copies=[r for r in rows if r['text']=='aaa'];self.assertEqual(len(copies),2);self.assertEqual(copies[0]['id'],copies[1]['id'])
        self.assertEqual(len(rows),5)
    def test_collision_can_merge_oov_without_any_shared_raw_gram(self):
        model=m.build([['cat','dog']],minn=3,maxn=3,buckets=1)
        a=m.vector(model,'zzzz');b=m.vector(model,'qqqq')
        self.assertEqual(a['vector'],b['vector']);self.assertFalse(a['known_word'])
        self.assertFalse(set(r['text'] for r in a['trace'])&set(r['text'] for r in b['trace']))
    def test_sum_and_mean_export_have_explicit_scale(self):
        model=m.build([['cat','cats']])
        for word in ['cats','catlike']:
            total=m.vector(model,word,'sum');average=m.vector(model,word,'mean')
            np.testing.assert_allclose(total['vector'],np.array(average['vector'])*average['feature_count'])
    def test_oov_has_no_whole_word_row_and_reports_unknown_grams(self):
        model=m.build([['cat','cats']]);row=m.vector(model,'catlike')
        self.assertFalse(row['known_word']);self.assertTrue(all(r['kind']=='subword' for r in row['trace']))
        self.assertTrue(any(r['seen_gram'] for r in row['trace']));self.assertTrue(any(not r['seen_gram'] for r in row['trace']))
    def test_empty_subword_oov_has_zero_vector_and_reason(self):
        model=m.build([['longword']],minn=6,maxn=6);row=m.vector(model,'a')
        self.assertEqual(row['feature_count'],0);self.assertEqual(row['vector'],[0.,0.,0.]);self.assertEqual(row['zero_reason'],'no_subwords')
        self.assertEqual(m.vector(model,'longword')['trace'][0]['kind'],'whole_word')
    def test_zero_output_hand_gradient_accumulates_bucket_occurrences(self):
        p={'input':np.array([[1.,0.],[0.,1.]]),'output':np.zeros((3,2))}
        loss,g=m.loss_gradient(p,[0,0],1,[2,2])
        self.assertAlmostEqual(loss,3*math.log(2));np.testing.assert_array_equal(g['input'],0)
        np.testing.assert_array_equal(g['output'][1],[-1,0]);np.testing.assert_array_equal(g['output'][2],[2,0])
    def test_sum_gradient_finite_difference_with_repeated_rows_and_negatives(self):
        p=m.build([['cat','dog','play']],buckets=3,dim=2)['parameters'];inputs=[3,3,4]
        _,g=m.loss_gradient(p,inputs,0,[1,1,2]);numeric=numeric_gradient(p,inputs,0,[1,1,2],'sum')
        for key in p:np.testing.assert_allclose(g[key],numeric[key],atol=2e-9,rtol=2e-6)
    def test_mean_gradient_has_the_chain_rule_divisor(self):
        p=m.build([['cat','dog','play']],buckets=3,dim=2)['parameters'];inputs=[3,3,4]
        _,g=m.loss_gradient(p,inputs,0,[1,2],'mean');numeric=numeric_gradient(p,inputs,0,[1,2],'mean')
        for key in p:np.testing.assert_allclose(g[key],numeric[key],atol=2e-9,rtol=2e-6)
    def test_sum_vs_scaled_mean_scores_and_parameter_derivatives(self):
        p=m.build([['cat','dog']],buckets=3,dim=2)['parameters'];inputs=[0,2,2];scaled=copy.deepcopy(p);scaled['input']*=3
        a,ga=m.loss_gradient(p,inputs,0,[1],'sum');b,gb=m.loss_gradient(scaled,inputs,0,[1],'mean')
        self.assertAlmostEqual(a,b);np.testing.assert_allclose(ga['output'],gb['output']);np.testing.assert_allclose(ga['input']/3,gb['input'])
    def test_fixed_noise_uses_exclusion_and_is_reproducible(self):
        sentences=[['cat','dog'],['cat','play']];model=m.build(sentences);a=m.fixed_events(model,sentences)
        self.assertEqual(a,m.fixed_events(model,sentences));self.assertEqual(len(a),4)
        self.assertTrue(all(r['target'] not in r['negative'] for r in a))
        # With only one permitted alternative, every replacement draw is that target.
        two=m.build([['a','b']]);rows=m.fixed_events(two,[['a','b']],k=5)
        self.assertEqual(rows[0]['negative'],[0]*5);self.assertEqual(rows[1]['negative'],[1]*5)
    def test_positive_only_objective_supports_one_word_vocabulary(self):
        model=m.build([['a','a']]);events=m.fixed_events(model,[['a','a']],k=0)
        self.assertTrue(all(r['negative']==[] for r in events));self.assertGreater(m.batch(model['parameters'],events,'sum')[0],0)
    def test_training_decreases_fixed_loss_and_preserves_unused_random_rows(self):
        sentences=[['cat','plays'],['cats','play']];model=m.build(sentences,buckets=31,dim=2);events=m.fixed_events(model,sentences);before=copy.deepcopy(model)
        fitted,trace=m.train(model,events,steps=20)
        self.assertLess(trace[-1],trace[0]);self.assertTrue(all(b<a for a,b in zip(trace,trace[1:])))
        used={i for row in events for i in row['input']};self.assertEqual(fitted['touched_rows'],used)
        for index in set(range(len(model['parameters']['input'])))-used:
            np.testing.assert_array_equal(fitted['parameters']['input'][index],before['parameters']['input'][index])
        for key in model['parameters']:np.testing.assert_array_equal(model['parameters'][key],before['parameters'][key])
        self.assertEqual(model['touched_rows'],set())
    def test_nonzero_random_oov_vector_does_not_imply_any_training(self):
        model=m.build([['cat','dog']]);row=m.vector(model,'catlike')
        self.assertTrue(any(row['vector']));self.assertEqual(row['used_in_update_occurrences'],0)
    def test_extreme_finite_logits_and_overflow_contract(self):
        p={'input':np.array([[1000.]]),'output':np.array([[1.],[-1.]])}
        loss,g=m.loss_gradient(p,[0],1,[0]);self.assertEqual(loss,2000.);self.assertTrue(np.isfinite(g['input']).all())
        p={'input':np.full((2,2),1e308),'output':np.full((2,2),1e308)}
        with self.assertRaises(ValueError):m.loss_gradient(p,[0,1],1,[0])
    def test_invalid_tokens_ranges_shapes_and_sampling_inputs(self):
        for word in ['',None,'a b','<cat>','\ud800']:
            with self.assertRaises(ValueError):m.substrings(word)
        for options in [{'minn':0},{'minn':4,'maxn':3},{'buckets':0},{'dim':True}]:
            with self.assertRaises(ValueError):m.build([['cat']],**options)
        p=m.build([['cat','dog']],buckets=3)['parameters']
        for inputs,target,negatives in [([],0,[1]),([99],0,[1]),([0],0,[0]),([0],-1,[])]:
            with self.assertRaises(ValueError):m.loss_gradient(p,inputs,target,negatives)
        with self.assertRaises(ValueError):m.fixed_events(m.build([['a']]),[['a','a']],k=1)
        with self.assertRaises(ValueError):m.train(m.build([['a','b']]),[],steps=1)


if __name__=='__main__':unittest.main()
