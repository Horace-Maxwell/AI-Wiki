import copy,math,unittest
import numpy as np
import relation as m


class RelationChecks(unittest.TestCase):
    def test_names_are_masked_but_order_is_preserved(self):
        a=m.example('A','B',['works','for']);b=m.example('C','D',['works','for'])
        self.assertEqual(m.features(a),m.features(b));self.assertNotEqual(m.features(a),m.features(m.example('A','B',['works','for'],True)))
    def test_bag_sums_evidence_with_explicit_duplicates(self):
        r=m.example('A','B',['works','for']);one=m.features(r);r['sentences']*=2;two=m.features(r)
        self.assertEqual(two,{k:2*v for k,v in one.items()})
    def test_train_only_vocabulary_and_unknown_features(self):
        train=[m.example('A','B',['works','for'])];v=m.vocabulary(train);before=v.copy()
        x=m.transform([m.example('C','D',['spoke','near'])],v);self.assertEqual(x[0,0],4);self.assertEqual(v,before)
    def test_hand_zero_logits_loss_and_gradient(self):
        x=np.array([[1.,2.]]);loss,gw,gb,p=m.objective(x,np.array([0]),np.zeros((2,5)),np.zeros(5))
        self.assertAlmostEqual(loss,math.log(5));np.testing.assert_allclose(p,[np.ones(5)/5]);np.testing.assert_allclose(gb,[-.8,.2,.2,.2,.2]);np.testing.assert_allclose(gw,x.T@gb[None,:])
    def test_every_weight_and_bias_gradient(self):
        rng=np.random.default_rng(81);x=rng.normal(size=(3,4));y=np.array([0,3,4]);w=rng.normal(size=(4,5))*.1;b=rng.normal(size=5)*.1
        _,gw,gb,_=m.objective(x,y,w,b)
        for idx in np.ndindex(w.shape):
            a=w.copy();c=w.copy();a[idx]+=1e-6;c[idx]-=1e-6
            self.assertAlmostEqual((m.objective(x,y,a,b)[0]-m.objective(x,y,c,b)[0])/2e-6,gw[idx],places=8)
        for i in range(5):
            a=b.copy();c=b.copy();a[i]+=1e-6;c[i]-=1e-6
            self.assertAlmostEqual((m.objective(x,y,w,a)[0]-m.objective(x,y,w,c)[0])/2e-6,gb[i],places=8)
    def test_large_common_shift_preserves_loss_and_probabilities(self):
        x=np.array([[1.,2.]]);w=np.zeros((2,5));b=np.array([1.,2.,3.,4.,5.]);a=m.objective(x,np.array([0]),w,b);c=m.objective(x,np.array([0]),w,b+1e6)
        self.assertAlmostEqual(a[0],c[0]);np.testing.assert_allclose(a[3],c[3])
    def test_training_trace_and_disjoint_toy_predictions(self):
        r=m.demo();self.assertEqual(r['predictions'],r['gold']);self.assertEqual(r['test_metrics']['macro_f1'],1)
        self.assertTrue(all(a>=b-1e-12 for a,b in zip(r['loss_trace'],r['loss_trace'][1:])))
    def test_direction_error_counts_as_fp_and_fn_in_same_family(self):
        r=m.demo()['direction_error'];self.assertEqual(r['families']['employment'],{'tp':1,'fp':1,'fn':1,'f1':.5});self.assertEqual(r['macro_f1'],.25)
    def test_other_inflates_accuracy_without_improving_macro(self):
        a=m.demo()['direction_error'];b=m.demo()['other_inflation'];self.assertEqual(a['macro_f1'],b['macro_f1']);self.assertEqual(a['accuracy'],.25);self.assertEqual(b['accuracy'],21/24)
    def test_reversed_pair_cannot_leak_across_split(self):
        a=m.example('A','B',['works','for']);b=m.example('A','B',['is','in'],True)
        with self.assertRaises(ValueError):m.assert_disjoint_groups([a],[b])
    def test_overlapping_and_invalid_spans_rejected(self):
        for span in [[0,2],[2,2],[-1,0]]:
            r=m.example('A','B',[]);r['sentences'][0]['span1']=span
            with self.assertRaises(ValueError):m.features(r)
    def test_model_contract_and_empty_predictions(self):
        with self.assertRaises(ValueError):m.objective(np.ones((1,1)),[5],np.zeros((1,5)),np.zeros(5))
        with self.assertRaises(ValueError):m.objective(np.ones((1,1)),[0],np.full((1,5),np.nan),np.zeros(5))
        model=m.fit([m.example('A','B',['met'])],['other'],steps=1);self.assertEqual(m.predict(model,[]),([],[]))
    def test_inputs_and_registry_order_are_not_mutated(self):
        rows=[m.example('A','B',['met'])];before=copy.deepcopy(rows);a=m.fit(rows,['other'],steps=2);b=m.fit(rows,['other'],steps=2)
        self.assertEqual(rows,before);self.assertEqual(a['vocabulary'],b['vocabulary']);np.testing.assert_array_equal(a['weights'],b['weights'])

if __name__=='__main__':unittest.main()
