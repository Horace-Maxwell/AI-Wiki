import unittest
import chinese as m


class ChineseTests(unittest.TestCase):
    def test_positions_reconstruct_exact_text(self):
        self.assertEqual(m.partition('南京市长江大桥',['南京市','长江','大桥']),((0,3),(3,5),(5,7)))
    def test_word_and_boundary_metrics_differ(self):
        r=m.demo()['scores'];self.assertAlmostEqual(r['word']['f1'],2/5);self.assertAlmostEqual(r['boundary']['f1'],2/3)
    def test_same_policy_is_exact(self):
        r=m.compare('南京市',['南京市'],['南京市']);self.assertEqual(r['word']['f1'],1);self.assertIsNone(r['boundary']['f1'])
    def test_no_shared_words(self):
        r=m.compare('中文',['中','文'],['中文']);self.assertEqual(r['word']['f1'],0);self.assertEqual(r['boundary']['f1'],0)
    def test_seed_closure_depends_on_policy(self):
        r=m.demo()['single_seed'];self.assertEqual(r['coarse'],[3,4,5,6]);self.assertEqual(r['fine'],[3,4])
    def test_closure_extensive_idempotent_and_monotone(self):
        text='甲乙丙丁';words=['甲乙','丙丁'];a=m.expand(text,words,[1]);self.assertTrue({1}<=set(a));self.assertEqual(m.expand(text,words,a),a);self.assertTrue(set(a)<=set(m.expand(text,words,[1,2])))
    def test_enumeration_matches_closed_form(self):
        for words in [['甲','乙','丙'],['甲乙','丙'],['甲乙丙']]:
            for p in [0,.15,.5,1]:
                r=m.masking('甲乙丙',words,p);self.assertAlmostEqual(r['mass'],1)
                for a,b in [('expected_selected','closed_selected'),('expected_expanded','closed_expanded'),('expected_partial_words','closed_partial')]:self.assertAlmostEqual(r[a],r[b])
    def test_mask_expansion_does_not_preserve_budget(self):
        r=m.demo()['coarse'];self.assertAlmostEqual(r['expected_selected'],1.05);self.assertAlmostEqual(r['expected_expanded'],3.0696);self.assertAlmostEqual(r['expected_partial_words'],.8599875)
    def test_all_or_no_selection_has_no_partial_word(self):
        for p in [0,1]:self.assertEqual(m.masking('甲乙',['甲乙'],p)['expected_partial_words'],0)
    def test_unicode_positions_are_code_points(self):
        r=m.demo()['code_points'];self.assertEqual(r['python_length'],3);self.assertEqual(r['utf16_units'],4);self.assertEqual(m.partition('𠮷野家',['𠮷野家']),((0,3),))
    def test_invalid_partitions(self):
        for text,words in [('',[]),('甲',['']),('甲',['乙']),('甲'*13,['甲'*13]),('甲',None)]:
            with self.assertRaises(ValueError):m.partition(text,words)
    def test_invalid_masks_and_probabilities(self):
        for indices in [[True],[-1],[2],[.5],None]:
            with self.assertRaises(ValueError):m.expand('甲乙',['甲乙'],indices)
        for p in [True,-.1,1.1,float('nan')]:
            with self.assertRaises(ValueError):m.masking('甲乙',['甲乙'],p)


if __name__=='__main__':unittest.main()
