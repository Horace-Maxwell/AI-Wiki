import itertools
import unittest
import numpy as np
import sfm as m

class SfMChecks(unittest.TestCase):
    def scene(self,noise=0):return m.synthetic_scene(noise=noise)

    def test_rotation_group_and_skew_action(self):
        a=np.array([.2,-.1,.3]);b=np.array([.5,.2,-.1])
        np.testing.assert_allclose(m.skew(a)@b,np.cross(a,b))
        for scale in [0,1e-10,1,8]:
            r=m.rotation(scale*a);np.testing.assert_allclose(r.T@r,np.eye(3),atol=1e-12);self.assertAlmostEqual(np.linalg.det(r),1)
        np.testing.assert_allclose(m.rotation(-a),m.rotation(a).T,atol=1e-12)

    def test_normalization_and_centering(self):
        r,t,x,o,k=self.scene();p=m.normalize_pixels(o[0],k)
        np.testing.assert_allclose(p,x[:,:2]/x[:,2,None],atol=1e-14)
        centered,transform=m.center_scale(p);np.testing.assert_allclose(centered.mean(0),0,atol=1e-14)
        self.assertAlmostEqual(np.linalg.norm(centered,axis=1).mean(),np.sqrt(2))
        np.testing.assert_allclose((np.c_[p,np.ones(len(p))]@transform.T)[:,:2],centered)

    def test_essential_fit_singular_values_and_residual(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k);e=m.essential(a,b)
        expected=m.skew(t[1])@r[1];expected/=np.linalg.norm(expected)
        self.assertLess(min(np.linalg.norm(e-expected),np.linalg.norm(e+expected)),1e-10)
        singular=np.linalg.svd(e,compute_uv=False);self.assertAlmostEqual(singular[0],singular[1]);self.assertLess(singular[2],1e-12)
        self.assertLess(m.sampson(a,b,e).max(),1e-20)

    def test_exact_minimum_eight_points_uses_null_vector(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0,:8],k);b=m.normalize_pixels(o[1,:8],k)
        e=m.essential(a,b);self.assertLess(m.sampson(a,b,e).max(),1e-20)

    def test_sampson_scale_and_scalar_formula(self):
        r,t,x,o,k=self.scene(.2);a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k);e=m.skew(t[1])@r[1]
        distances=[]
        for p,q in zip(a,b):
            p=np.r_[p,1];q=np.r_[q,1];left=e@p;right=e.T@q
            distances.append((q@left)**2/(left[0]**2+left[1]**2+right[0]**2+right[1]**2))
        np.testing.assert_allclose(m.sampson(a,b,e),distances,atol=1e-20)
        np.testing.assert_allclose(m.sampson(a,b,7*e),distances,atol=1e-20)
        self.assertTrue(np.isinf(m.sampson(a,b,np.zeros((3,3)))).all())

    def test_ransac_rejects_constructed_outliers(self):
        r,t,x,o,k=self.scene(.2);o[1,:4]=o[1,[7,11,15,19]]
        a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k);e,mask=m.ransac_essential(a,b,2/700)
        self.assertEqual(mask.sum(),20);self.assertFalse(mask[:4].any())
        ee,mm=m.ransac_essential(a,b,2/700);np.testing.assert_array_equal(e,ee);np.testing.assert_array_equal(mask,mm)

    def test_pose_choice_and_triangulated_scale(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k)
        rr,tt,points,ids=m.recover_pose(a,b,m.essential(a,b));scale=np.linalg.norm(t[1])
        self.assertEqual(len(ids),len(x));np.testing.assert_allclose(rr,r[1],atol=1e-10)
        np.testing.assert_allclose(tt,t[1]/scale,atol=1e-10);np.testing.assert_allclose(points,x[ids]/scale,atol=1e-9)

    def test_pure_rotation_and_collinear_initialization_fail(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(m.project(x,r[1],np.zeros(3),k),k)
        with self.assertRaises(ValueError):m.essential(a,b)
        line=np.c_[np.arange(8),np.zeros(8)]
        with self.assertRaises(ValueError):m.essential(line,line+.1)
        with self.assertRaises(ValueError):m.essential(a[:7],b[:7])

    def test_triangulation_infinity_and_behind(self):
        with self.assertRaises(ValueError):m.triangulate([0,0],[0,0],np.eye(3),[-1,0,0])
        with self.assertRaises(ValueError):m.triangulate([0,0],[.1,0],np.eye(3),[-1,0,0])

    def test_pose_dlt_recovers_third_camera(self):
        r,t,x,o,k=self.scene();rr,tt=m.pose_dlt(x,o[2],k)
        np.testing.assert_allclose(rr,r[2],atol=1e-10);np.testing.assert_allclose(tt,t[2],atol=1e-9)
        with self.assertRaises(ValueError):m.pose_dlt(x[:5],o[2,:5],k)
        flat=x.copy();flat[:,2]=5
        with self.assertRaises(ValueError):m.pose_dlt(flat,m.project(flat,r[2],t[2],k),k)

    def test_every_bundle_parameter_jacobian(self):
        r,t,x,o,k=self.scene(.1);x=x[:10];o=o[:,:10];residual,j=m.residual_jacobian(r,t,x,o,k);eps=1e-6
        for column in range(j.shape[1]):
            d=np.zeros(j.shape[1]);d[column]=eps
            plus=m.residual_jacobian(*m.retract(r,t,x,d),o,k)[0]
            minus=m.residual_jacobian(*m.retract(r,t,x,-d),o,k)[0]
            np.testing.assert_allclose((plus-minus)/(2*eps),j[:,column],rtol=2e-6,atol=2e-7)

    def test_pose_jacobian_includes_translation_rotation(self):
        r,t,x,o,k=self.scene();residual,j=m.residual_jacobian(r,t,x,o,k)
        q=r[1]@x[0]+t[1];h=k@q;projector=(k[:2]*h[2]-h[:2,None]*k[2])/h[2]**2
        actual=j[2*len(x):2*len(x)+2,:3];wrong=projector@(-m.skew(r[1]@x[0]))
        self.assertGreater(np.linalg.norm(actual-wrong),1)

    def test_seven_degree_gauge_reduces_to_scale_after_anchor(self):
        r,t,x,o,k=self.scene();_,j=m.residual_jacobian(r,t,x,o,k)
        self.assertEqual(np.linalg.matrix_rank(j[:-1]),j.shape[1]-1)
        self.assertEqual(np.linalg.matrix_rank(j),j.shape[1])
        direction=np.r_[np.r_[np.zeros(3),t[1]],np.r_[np.zeros(3),t[2]],x.ravel()]
        np.testing.assert_allclose(j[:-1]@direction,0,atol=1e-10)
        self.assertGreater(abs(j[-1]@direction),50)

    def test_similarity_gauge_preserves_all_projections(self):
        r,t,x,o,k=self.scene();q=m.rotation([.3,-.2,.1]);shift=np.array([.7,-.4,.3]);scale=3.7
        new_x=scale*x@q.T+shift;new_r=r@q.T;new_t=scale*t-np.einsum('nij,j->ni',new_r,shift)
        for i in range(3):np.testing.assert_allclose(m.project(new_x,new_r[i],new_t[i],k),o[i],atol=1e-12)

    def test_huber_gradient_matches_directional_difference(self):
        r,t,x,o,k=self.scene(.1);o[1,0]+=[30,-20];residual,j=m.residual_jacobian(r,t,x,o,k)
        _,weighted,jw=m.huber_system(residual,j,2);analytic=jw.T@weighted
        direction=np.random.default_rng(2).normal(size=j.shape[1]);direction/=np.linalg.norm(direction);h=1e-6
        losses=[]
        for sign in [1,-1]:
            rr,jj=m.residual_jacobian(*m.retract(r,t,x,sign*h*direction),o,k);losses.append(m.huber_system(rr,jj,2)[0])
        self.assertAlmostEqual((losses[0]-losses[1])/(2*h),analytic@direction,places=4)

    def test_schur_matches_dense_with_point_blocks(self):
        r,t,x,o,k=self.scene(.2);residual,j=m.residual_jacobian(r,t,x,o,k);_,rw,jw=m.huber_system(residual,j)
        for damping in [1e-4,.01,1.]:
            h=jw.T@jw+damping*np.eye(j.shape[1]);g=jw.T@rw
            np.testing.assert_allclose(m.schur_step(h,g,12),-np.linalg.solve(h,g),atol=1e-8,rtol=1e-7)

    def test_schur_refuses_coupled_points(self):
        h=np.eye(12);h[6,9]=h[9,6]=.1
        with self.assertRaises(ValueError):m.schur_step(h,np.ones(12),6)

    def test_normalization_and_fixed_reference(self):
        r,t,x,o,k=self.scene();d=np.random.default_rng(3).normal(0,.001,size=12+3*len(x))
        rr,tt,xx=m.retract(r,t,x,d,normalize=True)
        np.testing.assert_array_equal(rr[0],r[0]);np.testing.assert_array_equal(tt[0],t[0]);self.assertAlmostEqual(np.linalg.norm(tt[1]),1)
        r0,t0,x0=m.retract(r,t,x,d)
        for i in range(3):np.testing.assert_allclose(m.project(xx,rr[i],tt[i],k),m.project(x0,r0[i],t0[i],k),atol=1e-12)

    def test_complete_pipeline_improves_without_metric_claim(self):
        result=m.demo();self.assertEqual(result['wrong_matches_retained'],0);self.assertEqual(result['triangulated_points'],20)
        self.assertGreater(result['pixel_coordinate_rmse_before'],5);self.assertLess(result['pixel_coordinate_rmse_after'],.15)
        self.assertAlmostEqual(result['final_second_baseline'],1,places=12);losses=result['bundle_robust_losses'];self.assertTrue(all(a>b for a,b in zip(losses,losses[1:])))
        self.assertGreater(len(losses),5);self.assertLess(result['dense_schur_max_difference'],1e-8)

    def test_tracks_enforce_one_observation_per_image(self):
        edges=[((0,0),(1,2)),((1,2),(2,4)),((0,1),(2,4)),((0,0),(1,2))]
        groups,rejected=m.feature_tracks(edges);self.assertEqual(len(rejected),1)
        self.assertEqual(groups,[[(0,0),(1,2),(2,4)],[(0,1)]])
        converted=[(list(a),list(b)) for a,b in edges]
        self.assertEqual(m.feature_tracks(converted),(groups,rejected))
        for group in groups:self.assertEqual(len({x[0] for x in group}),len(group))

    def test_track_greedy_order_is_not_a_semantic_guarantee(self):
        bad=((0,1),(2,4));good=[((0,0),(1,2)),((1,2),(2,4))]
        a,_=m.feature_tracks(good+[bad]);b,_=m.feature_tracks([bad]+good)
        self.assertNotEqual(a,b)
        with self.assertRaises(ValueError):m.feature_tracks([((-1,0),(0,0))])

    def test_bad_numeric_and_gauge_inputs(self):
        r,t,x,o,k=self.scene()
        with self.assertRaises(ValueError):m.project([[0,0,-1]],np.eye(3),np.zeros(3),k)
        with self.assertRaises(ValueError):m.sampson([[0,0]],[[0,0]],np.full((3,3),np.nan))
        with self.assertRaises(ValueError):m.bundle_adjust(r,t,x,o,k,iterations=0)
        r[0]=m.rotation([.1,0,0])
        with self.assertRaises(ValueError):m.residual_jacobian(r,t,x,o,k)

    def test_skew_calibration_round_trip_and_bad_intrinsics(self):
        r,t,x,o,k=self.scene();k[0,1]=17
        pixels=m.project(x,np.eye(3),np.zeros(3),k)
        np.testing.assert_allclose(m.normalize_pixels(pixels,k),x[:,:2]/x[:,2,None],atol=1e-14)
        for bad in [np.zeros((3,3)),np.diag([-1.,1,1]),np.diag([1.,1,0])]:
            with self.assertRaises(ValueError):m.normalize_pixels(pixels,bad)

    def test_missing_observations_have_no_zero_padding_bias(self):
        r,t,x,o,k=self.scene(.2);o[2,:4]=np.nan
        residual,j=m.residual_jacobian(r,t,x,o,k)
        self.assertEqual(len(residual),2*(3*len(x)-4)+1)
        expected=[]
        for camera in range(3):
            prediction=m.project(x,r[camera],t[camera],k)
            for point in range(len(x)):
                if np.isfinite(o[camera,point]).all():expected.extend(prediction[point]-o[camera,point])
        np.testing.assert_allclose(residual[:-1],expected,atol=1e-12)
        eps=1e-6;direction=np.random.default_rng(4).normal(size=j.shape[1]);direction/=np.linalg.norm(direction)
        plus=m.residual_jacobian(*m.retract(r,t,x,eps*direction),o,k)[0]
        minus=m.residual_jacobian(*m.retract(r,t,x,-eps*direction),o,k)[0]
        np.testing.assert_allclose((plus-minus)/(2*eps),j@direction,atol=2e-7,rtol=2e-6)

    def test_disconnected_graph_rejected_even_with_two_views_per_point(self):
        r,t,x,o,k=self.scene();r=np.r_[r,r[2:3]];t=np.r_[t,t[2:3]];o=np.r_[o,o[2:3]]
        o[:2,12:]=np.nan;o[2:,:12]=np.nan
        with self.assertRaisesRegex(ValueError,'Disconnected'):m.residual_jacobian(r,t,x,o,k)

    def test_partial_nan_and_single_view_points_rejected(self):
        r,t,x,o,k=self.scene();o[0,0,0]=np.nan
        with self.assertRaises(ValueError):m.residual_jacobian(r,t,x,o,k)
        r,t,x,o,k=self.scene();o[1:,0]=np.nan
        with self.assertRaises(ValueError):m.residual_jacobian(r,t,x,o,k)
