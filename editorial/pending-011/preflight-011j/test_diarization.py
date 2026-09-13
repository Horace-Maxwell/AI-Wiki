import unittest
import numpy as np
import diarization as m


class DiarizationChecks(unittest.TestCase):
    def test_hand_computed_error_components(self):
        r=m.demo()['strict'];self.assertAlmostEqual(r['reference'],6);self.assertAlmostEqual(r['miss'],1.2)
        self.assertAlmostEqual(r['false_alarm'],.2);self.assertEqual(r['confusion'],0);self.assertAlmostEqual(r['der'],1.4/6)
    def test_overlap_uses_speaker_time_not_clock_time(self):
        r=m.score([(0,2,'A'),(0,2,'B')],[(0,2,'x')],(0,2))
        self.assertEqual(r['reference'],4);self.assertEqual(r['evaluated_time'],2);self.assertEqual(r['miss'],2);self.assertEqual(r['der'],.5)
    def test_global_permutation_preserves_error(self):
        r=m.demo()
        for key in ['der','reference','correct','miss','false_alarm','confusion']:self.assertAlmostEqual(r['strict'][key],r['renamed'][key])
    def test_perfect_arbitrary_labels_are_not_confusion(self):
        r=m.score([(0,1,'A'),(1,2,'B')],[(0,1,'z'),(1,2,'x')],(0,2))
        self.assertEqual(r['der'],0);self.assertEqual(r['mapping'],dict(x='B',z='A'))
    def test_mapping_cannot_change_at_each_frame(self):
        r=m.score([(0,1,'A'),(1,2,'B')],[(0,2,'x')],(0,2))
        self.assertEqual(r['confusion'],1);self.assertEqual(r['der'],.5)
    def test_uem_is_applied_before_mapping(self):
        r=[(0,1,'A'),(1,4,'B')];h=[(0,4,'x')]
        self.assertEqual(m.score(r,h,(0,1))['mapping']['x'],'A');self.assertEqual(m.score(r,h,(0,4))['mapping']['x'],'B')
    def test_collar_is_full_width_not_radius(self):
        r=m.score([(1,2,'A')],[(1.1,2,'x')],(0,3),collar=.2)
        self.assertAlmostEqual(r['reference'],.8);self.assertAlmostEqual(r['miss'],0);self.assertAlmostEqual(r['der'],0)
    def test_collar_and_overlap_demo_results(self):
        r=m.demo();self.assertAlmostEqual(r['collar']['reference'],4.4);self.assertAlmostEqual(r['collar']['miss'],.6)
        self.assertAlmostEqual(r['collar']['der'],.6/4.4);self.assertAlmostEqual(r['without_overlap']['der'],.1)
    def test_zero_reference_retains_errors_but_rate_undefined(self):
        a=m.score([],[(1,2,'x')],(0,3));self.assertIsNone(a['der']);self.assertEqual(a['false_alarm'],1)
        b=m.score([],[],(0,3));self.assertIsNone(b['der']);self.assertEqual(b['error_time'],0)
    def test_false_alarm_can_make_der_exceed_one(self):
        r=m.score([(0,1,'A')],[(0,3,'x'),(0,3,'y')],(0,3));self.assertEqual(r['false_alarm'],5);self.assertEqual(r['der'],5)
    def test_adjacent_half_open_segments_have_no_overlap(self):
        r=m.score([(0,1,'A'),(1,2,'B')],[(0,1,'x'),(1,2,'y')],(0,2),skip_overlap=True)
        self.assertEqual(r['reference'],2);self.assertEqual(r['der'],0)
    def test_duplicate_same_speaker_tracks_are_rejected(self):
        with self.assertRaises(ValueError):m.score([(0,2,'A'),(1,3,'A')],[],(0,3))
    def test_average_linkage_groups_known_directions(self):
        r=m.demo()['clustering'];self.assertEqual(r['labels'],[0,0,1,1,2]);self.assertEqual(len(r['merges']),2)
        self.assertAlmostEqual(r['merges'][0]['distance'],1-.99/1.01)
    def test_cluster_threshold_and_positive_scaling(self):
        x=np.array([[1.,0],[1.,.1],[0,1]])
        self.assertEqual(m.agglomerate(x)['labels'],m.agglomerate(x*np.array([2,3,4])[:,None])['labels'])
        self.assertEqual(m.agglomerate(x,threshold=2)['labels'],[0,0,0]);self.assertEqual(m.agglomerate([[1,0],[1,0]],threshold=0)['labels'],[0,0])
    def test_scoring_is_invariant_to_joint_time_translation(self):
        r=m.demo();a=r['strict'];b=m.score([(s+1,e+1,l) for s,e,l in r['reference']],[(s+1,e+1,l) for s,e,l in r['hypothesis']],(1,7))
        for key in ['der','correct','reference','miss','false_alarm']:self.assertAlmostEqual(a[key],b[key])
    def test_invalid_boundaries_shapes_and_flags(self):
        for rows in [[(1,1,'A')],[(True,2,'A')],[(0,float('inf'),'A')]]:
            with self.assertRaises(ValueError):m.score(rows,[])
        with self.assertRaises(ValueError):m.score([],[],skip_overlap=1)
        with self.assertRaises(ValueError):m.agglomerate([[0,0]])
        with self.assertRaises(ValueError):m.agglomerate([[True,False]])


if __name__=='__main__':unittest.main()
