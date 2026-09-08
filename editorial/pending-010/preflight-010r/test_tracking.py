import unittest,itertools
import numpy as np
import tracking as m


def brute(cost):
    a=np.asarray(cost)
    if a.shape[0]>a.shape[1]:return brute(a.T)
    if not min(a.shape):return 0.
    return min(sum(a[i,j] for i,j in enumerate(p)) for p in itertools.permutations(range(a.shape[1]),a.shape[0]))


def box(x=0):return [x,0,x+2,2]


class TrackingTests(unittest.TestCase):
    def test_assignment_all_rectangles_against_permutations(self):
        rng=np.random.default_rng(41)
        for n in range(1,5):
            for k in range(1,5):
                for _ in range(20):
                    a=rng.integers(-8,9,(n,k))/3
                    pairs=m.assignment(a)
                    self.assertAlmostEqual(sum(a[i,j] for i,j in pairs),brute(a))
                    self.assertEqual(len({i for i,j in pairs}),min(n,k))
                    self.assertEqual(len({j for i,j in pairs}),min(n,k))
        self.assertEqual(m.assignment(np.empty((0,4))),[])
        self.assertEqual(m.assignment(np.zeros((3,3))),[(0,0),(1,1),(2,2)])

    def test_gated_objective_against_all_partial_matchings(self):
        for values in itertools.product([0.,.5,1.],repeat=4):
            s=np.array(values).reshape(2,2)
            chosen=m.gated_matching(s,.5)
            scores=[]
            for size in range(3):
                for rows in itertools.combinations(range(2),size):
                    for cols in itertools.permutations(range(2),size):
                        pairs=list(zip(rows,cols))
                        if all(s[i,j]>=.5 for i,j in pairs):scores.append((size,sum(s[i,j] for i,j in pairs)))
            self.assertEqual((len(chosen),sum(s[i,j] for i,j in chosen)),max(scores))
        self.assertEqual(m.gated_matching([[.9,.6],[.6,.49]],.5),[(0,1),(1,0)])
        self.assertEqual(m.gated_matching([[.1]],.5),[])
        self.assertEqual(m.gated_matching([[0]],0),[(0,0)])

    def test_iou_geometry_and_affine_units(self):
        a=np.array([[0,0,2,2],[1,1,3,3]])
        np.testing.assert_allclose(m.iou(a,a),[[1,1/7],[1/7,1]])
        shift=np.array([17,-6,17,-6]);scale=np.array([3,7,3,7])
        np.testing.assert_allclose(m.iou(a*scale+shift,a*scale+shift),m.iou(a,a))
        self.assertEqual(m.iou([box()],[box(2)])[0,0],0)
        self.assertEqual(m.iou([],a).shape,(0,2))

    def test_kalman_posterior_information_form(self):
        rng=np.random.default_rng(73)
        for _ in range(10):
            a=rng.normal(size=(4,4));p=a@a.T+.3*np.eye(4)
            x=rng.normal(size=4);z=rng.normal(size=2);h=np.eye(4)[:2]
            inverse=np.linalg.inv(p)
            expected_p=np.linalg.inv(inverse+h.T@h/.2)
            expected_x=expected_p@(inverse@x+h.T@z/.2)
            actual_x,actual_p=m.update(x,p,z)
            np.testing.assert_allclose(actual_x,expected_x,atol=1e-12)
            np.testing.assert_allclose(actual_p,expected_p,atol=1e-12)

    def test_elapsed_time_process_noise_and_psd(self):
        x=np.array([1,2,3,-4.]);p=np.eye(4)
        xn,pn=m.predict(x,p,2,0)
        np.testing.assert_allclose(xn,[7,-6,3,-4])
        f=np.eye(4);f[:2,2:]=2*np.eye(2)
        np.testing.assert_allclose(pn,f@p@f.T)
        for dt in [.1,1.,3.,.7]:
            x,p=m.predict(x,p,dt)
            self.assertGreaterEqual(np.linalg.eigvalsh(p).min(),-1e-12)
            x,p=m.update(x,p,[0,0])
            self.assertGreaterEqual(np.linalg.eigvalsh(p).min(),-1e-12)
            np.testing.assert_allclose(p,p.T,atol=1e-12)

    def test_uncertainty_growth_without_observations(self):
        x=np.zeros(4);p=np.eye(4);variances=[]
        for _ in range(5):
            x,p=m.predict(x,p,1);variances.append(p[0,0])
        self.assertTrue(np.all(np.diff(variances)>0))

    def test_low_scores_recover_but_never_initialize(self):
        tracker=m.Tracker(min_hits=1)
        self.assertEqual(tracker.step(0,[box()+[.3]]),{})
        self.assertEqual(list(tracker.step(1,[box()+[.9]])),[1])
        self.assertEqual(list(tracker.step(2,[box(.2)+[.3]])),[1])
        self.assertEqual(list(tracker.step(3,[box(.4)+[.9]])),[1])
        self.assertEqual(tracker.next_id,2)

    def test_exact_score_thresholds_and_no_low_rebirth(self):
        t=m.Tracker(min_hits=1)
        self.assertEqual(list(t.step(0,[box()+[.6]])),[1])
        self.assertEqual(list(t.step(1,[box()+[.1]])),[1])
        self.assertEqual(t.step(2,[]),{})
        self.assertEqual(t.step(3,[box()+[.3]]),{})
        self.assertEqual(list(t.step(4,[box()+[.9]])),[1])

    def test_birth_confirmation_misses_and_expiry(self):
        t=m.Tracker(min_hits=2,max_misses=1)
        self.assertEqual(t.step(0,[box()+[.9]]),{})
        self.assertEqual(t.step(1,[]),{})
        self.assertEqual(t.tracks,[])
        self.assertEqual(t.step(2,[box()+[.9]]),{})
        self.assertEqual(list(t.step(3,[box()+[.9]])),[2])
        self.assertEqual(t.step(4,[]),{})
        self.assertEqual(len(t.tracks),1)
        self.assertEqual(t.step(5,[]),{})
        self.assertEqual(len(t.tracks),0)
        t.step(6,[box()+[.9]])
        self.assertEqual(list(t.step(7,[box()+[.9]])),[3])

    def test_two_objects_keep_distinct_tracks(self):
        t=m.Tracker(min_hits=1)
        for time in range(6):
            d=[box(.1*time)+[.9],box(10-.1*time)+[.9]]
            if time%2:d.reverse()
            out=t.step(time,d)
            self.assertEqual(set(out),{1,2})
            self.assertLess(out[1][0],out[2][0])

    def test_camera_jump_failure_is_visible(self):
        t=m.Tracker(min_hits=1)
        self.assertEqual(list(t.step(0,[box()+[.9]])),[1])
        self.assertEqual(list(t.step(1,[box(100)+[.9]])),[2])

    def test_template_translation_contrast_and_distractor(self):
        z=np.array([[0.,1.],[2.,0.]])
        x=np.zeros((5,7));x[2:4,3:5]=z
        s=m.template_scores(z,x)
        self.assertEqual(np.unravel_index(s.argmax(),s.shape),(2,3))
        np.testing.assert_allclose(m.template_scores(3*z+2,4*x+7),s,atol=1e-12)
        self.assertAlmostEqual(s.max(),1.)
        x[:2,:2]=z
        s=m.template_scores(z,x)
        self.assertEqual(np.count_nonzero(np.isclose(s,1)),2)
        with self.assertRaises(ValueError):m.template_scores(np.ones((2,2)),x)

    def test_fft_kernel_response_against_dense_regression(self):
        rng=np.random.default_rng(19)
        for n in [1,2,5,8]:
            for _ in range(8):
                x,z,y=rng.normal(size=(3,n));sigma=.9;ridge=.2
                samples=np.array([np.roll(x,i) for i in range(n)])
                candidates=np.array([np.roll(z,j) for j in range(n)])
                kernel=lambda a,b:np.exp(-np.sum((a[:,None,:]-b[None,:,:])**2,axis=2)/sigma**2)
                weights=np.linalg.solve(kernel(samples,samples)+ridge*np.eye(n),y)
                direct=kernel(samples,candidates).T@weights
                np.testing.assert_allclose(m.kernel_shift_response(x,z,y,ridge,sigma),direct,atol=1e-11)

    def test_cyclic_alignment_direction_and_regularization(self):
        x=np.array([0.,1.,.2,0.,0.,0.,0.,0.]);y=np.eye(8)[0]
        for shift in range(8):
            score=m.kernel_shift_response(x,np.roll(x,shift),y)
            self.assertEqual(score.argmax(),(-shift)%8)
        self.assertLess(m.kernel_shift_response(x,x,y,100).max(),m.kernel_shift_response(x,x,y,.1).max())
        for args in [([],[],[]),([1],[1],[1],0),([1],[1],[1],.1,0),([1],[1,2],[1])]:
            with self.assertRaises(ValueError):m.kernel_shift_response(*args)

    def test_perfect_and_id_renaming(self):
        g=[{1:box(),2:box(5)} for _ in range(4)]
        p=[{71:f[1],-5:f[2]} for f in g]
        r=m.metrics(g,p)
        self.assertEqual((r['MOTA'],r['IDF1'],r['HOTA']),(1,1,1))
        self.assertEqual(r['IDSW'],0)

    def test_swapped_ids_have_perfect_detection_but_low_association(self):
        r=m.demo()['perfect_boxes_swapped_ids']
        self.assertEqual((r['TP'],r['FP'],r['FN'],r['IDSW']),(8,0,0,2))
        self.assertEqual(r['MOTA'],.75)
        self.assertEqual(r['IDF1'],.5)
        self.assertAlmostEqual(r['HOTA'],np.sqrt(1/3))

    def test_all_two_id_permutations_independent_pair_ledger(self):
        g=[{1:box(),2:box(5)} for _ in range(4)]
        for bits in itertools.product([0,1],repeat=4):
            p=[{1:f[1+b],2:f[2-b]} for f,b in zip(g,bits)]
            r=m.metrics(g,p)
            a=bits.count(0);b=4-a
            counts=[a,a,b,b]
            ass=sum(c*c/(8-c) for c in counts if c)/8
            self.assertAlmostEqual(r['HOTA'],np.sqrt(ass))
            self.assertEqual(r['IDTP'],2*max(a,b))
            self.assertEqual(r['IDSW'],2*sum(x!=y for x,y in zip(bits,bits[1:])))

    def test_identity_global_mapping_not_detection_matches(self):
        # Both predictions overlap both truths every frame. Identity potentials
        # are counted before per-frame one-to-one matching, then globally assigned.
        g=[{1:box(),2:box(.1)} for _ in range(3)]
        p=[{6:box(.05),7:box(.06)} for _ in range(3)]
        r=m.metrics(g,p)
        self.assertEqual(r['IDTP'],6)
        self.assertEqual(r['IDF1'],1)

    def test_fragmentation_and_gap_identity_memory(self):
        g=[{1:box()} for _ in range(3)]
        p=[{4:box()},{},{5:box()}]
        r=m.metrics(g,p)
        self.assertEqual((r['TP'],r['FN'],r['IDSW']),(2,1,1))
        self.assertAlmostEqual(r['MOTA'],1/3)
        self.assertEqual(r['IDTP'],1)
        self.assertEqual(r['IDF1'],.4)
        self.assertAlmostEqual(r['HOTA'],np.sqrt(2/9))

    def test_empty_false_positive_negative_mota(self):
        self.assertIsNone(m.metrics([],[])['MOTA'])
        r=m.metrics([{}],[{1:box()}])
        self.assertIsNone(r['MOTA']);self.assertEqual(r['FP'],1)
        self.assertEqual(m.metrics([{1:box()}],[{}])['HOTA'],0)
        r=m.metrics([{1:box()}],[{2:box(10),3:box(20)}])
        self.assertEqual(r['MOTA'],-2)
        self.assertEqual(r['IDF1'],0)

    def test_localization_threshold_curve(self):
        # Width 3, displacement 1: IoU exactly 2/4 = 0.5.
        g=[{1:[0,0,3,2]}];p=[{2:[1,0,4,2]}]
        r=m.metrics(g,p)
        self.assertEqual(r['TP'],1)
        self.assertEqual(r['curve'][9]['HOTA'],1)
        self.assertEqual(r['curve'][10]['HOTA'],0)
        self.assertAlmostEqual(r['HOTA'],10/19)

    def test_invalid_inputs_leave_tracker_unchanged(self):
        t=m.Tracker();t.step(0,[box()+[.9]])
        for time,data in [(0,[]),(1,[[0,0,0,2,.9]]),(1,[box()+[1.1]]),(float('nan'),[])]:
            with self.assertRaises(ValueError):t.step(time,data)
            self.assertEqual(t.time,0)
        for f,args in [(m.assignment,([[float('inf')]],)),(m.iou,([[0,0,0,2]],[])),
                       (m.gated_matching,([[2]],.5)),(m.predict,(np.zeros(4),np.eye(4),0)),
                       (m.update,(np.zeros(4),np.eye(4),[0,0],0)),(m.metrics,([{}],[])),
                       (m.metrics,([{1:box()}],[{}],0))]:
            with self.assertRaises(ValueError):f(*args)


if __name__=='__main__':unittest.main()
