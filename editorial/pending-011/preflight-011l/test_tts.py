import unittest
import numpy as np
import tts as m


class TTSChecks(unittest.TestCase):
    def test_01_number_context(self):
        self.assertEqual(m.normalize('Read 12.'),['read','twelve','.'])
        self.assertEqual(m.normalize('Read 12.','digits'),['read','one','two','.'])
        self.assertEqual(m.normalize('20 21 99'),['twenty','twenty','one','ninety','nine'])

    def test_02_homograph(self):
        self.assertEqual(m.pronounce(['read'],'present')['phones'],['R','IY','D'])
        self.assertEqual(m.pronounce(['read'],'past')['phones'],['R','EH','D'])
        with self.assertRaises(ValueError):m.pronounce(['read'])

    def test_03_unknown_and_malformed(self):
        for words in [['unknown'],[None],[1],[],['read']*30]:
            with self.subTest(words=words),self.assertRaises(ValueError):m.pronounce(words,'present')

    def test_04_scope_rejection(self):
        for text in ['', ' ', '2.5', '1,000','001','a12','12a','你好','+12','01']:
            with self.subTest(text=text),self.assertRaises(ValueError):m.normalize(text)
        self.assertEqual(m.normalize('01','digits'),['zero','one'])

    def test_05_phone_provenance(self):
        r=m.pronounce(['one','.'])
        self.assertEqual(r['word_index'],[0,0,0,1]);self.assertEqual(r['phones'][-1],'PAUSE')

    def test_06_duration_counts(self):
        r=m.duration_labels(np.eye(3)[[0,0,1,2,2]])
        np.testing.assert_array_equal(r['durations'],[2,1,2]);self.assertEqual(r['backward_steps'],0)

    def test_07_focus_is_not_order(self):
        a=m.duration_labels(np.eye(3)[[0,1,2]]);b=m.duration_labels(np.eye(3)[[2,1,0]])
        self.assertEqual(a['focus'],b['focus']);self.assertEqual(b['backward_steps'],2)
        np.testing.assert_array_equal(a['durations'],b['durations'])

    def test_08_ties_and_coverage(self):
        a=m.duration_labels([[.5,.5,0],[0,1,0]])
        np.testing.assert_array_equal(a['path'],[0,1]);np.testing.assert_array_equal(a['uncovered'],[2])

    def test_09_invalid_alignments(self):
        for a in [[[1,1]],[[np.nan,0]],[[1,-.1]],[],[1,0],[[True,False]]]:
            with self.subTest(a=a),self.assertRaises(ValueError):m.duration_labels(a)

    def test_10_loss_hand_calculation(self):
        r=m.duration_loss([[1],[1]],[0],[0,1],penalty=0)
        self.assertAlmostEqual(r['loss'],np.log(2)**2/2)
        np.testing.assert_allclose(r['gradient'],[-np.log(2)])

    def test_11_finite_difference(self):
        x=np.array([[1.,.2],[1.,.8],[1.,-.1]]);w=np.array([.3,.7]);d=[0,2,4]
        r=m.duration_loss(x,w,d)
        for i in range(2):
            delta=np.eye(2)[i]*1e-6
            numeric=(m.duration_loss(x,w+delta,d)['loss']-m.duration_loss(x,w-delta,d)['loss'])/2e-6
            self.assertAlmostEqual(r['gradient'][i],numeric,places=8)

    def test_12_actual_training(self):
        r=m.fit_durations([[1,0],[1,1],[1,0]],[2,4,2])
        self.assertLess(r['history'][-1],r['history'][0]/10)
        self.assertTrue(np.all(np.diff(r['history'])<=1e-12))

    def test_13_rounding_and_boundaries(self):
        r=m.expand(np.eye(4),[2,2,3,1],.5)
        np.testing.assert_array_equal(r['counts'],[1,1,2,1])
        np.testing.assert_array_equal(r['boundaries'],[0,1,2,4,5])
        np.testing.assert_array_equal(r['values'],np.eye(4)[[0,1,2,2,3]])

    def test_14_deleted_and_empty(self):
        r=m.expand([[1],[2]],[.4,2],.5);np.testing.assert_array_equal(r['counts'],[0,1])
        r=m.expand([[1]],[0]);self.assertEqual(r['values'].shape,(0,1))

    def test_15_integer_overflow_and_limits(self):
        for value in [np.iinfo(np.int64).min,np.nan,9]:
            with self.subTest(value=value),self.assertRaises(ValueError):m.duration_loss([[value]],[0],[1])
            with self.subTest(value=value),self.assertRaises(ValueError):m.expand([[value]],[1])
        with self.assertRaises(ValueError):m.expand(np.ones((64,1)),np.full(64,32),4)
        with self.assertRaises(ValueError):m.duration_loss([[1]],[0],[1.5])

    def test_16_demo_and_zero_steps(self):
        d=m.demo();self.assertEqual(d['fast']['length'],12);self.assertEqual(d['normal']['boundaries'][-1],25)
        r=m.fit_durations([[1]],[0],steps=0);self.assertEqual(r['history'],[0.])


if __name__=='__main__':unittest.main()
