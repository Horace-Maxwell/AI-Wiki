import unittest
import numpy as np
import depth as m


class DepthChecks(unittest.TestCase):
    def setup_camera(self):
        k=np.array([[4.,.2,3],[0,5,2],[0,0,1.]])
        p=np.array([[1.2,1.3],[2.1,1.4],[3.3,2.2]])
        return k,p,np.array([2.,3.,4.])

    def test_projection_backprojection_and_depth_not_range(self):
        k,p,z=self.setup_camera();x=m.backproject(p,z,k)
        np.testing.assert_allclose(m.project(x,k),p,atol=1e-12)
        np.testing.assert_allclose(x[:,2],z)
        self.assertTrue(np.all(np.linalg.norm(x,axis=1)>z))
        np.testing.assert_allclose(m.project(5*x,k),p)

    def test_resize_and_crop_intrinsics(self):
        k,p,z=self.setup_camera();x=m.backproject(p,z,k)
        resized=k.copy();resized[:2]*=.5
        np.testing.assert_allclose(m.project(x,resized),.5*p)
        cropped=k.copy();cropped[:2,2]-=[.3,.7]
        np.testing.assert_allclose(m.project(x,cropped),p-[.3,.7])

    def test_scale_gauge_changes_depth_and_translation_together(self):
        k,p,z=self.setup_camera();r=np.eye(3);t=np.array([.2,-.1,.3])
        uv,_,_=m.warp_coordinates(p,z,k,r,t)
        scaled,_,_=m.warp_coordinates(p,11*z,k,r,11*t)
        np.testing.assert_allclose(uv,scaled,atol=1e-12)
        changed,_,_=m.warp_coordinates(p,11*z,k,r,t)
        self.assertGreater(np.max(np.abs(uv-changed)),.05)

    def test_nontrivial_pure_rotation_has_no_depth_information(self):
        k,p,z=self.setup_camera();a=.17;r=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
        uv,gradient,front=m.warp_coordinates(p,z,k,r,np.zeros(3))
        other,_,_=m.warp_coordinates(p,z*np.array([3,5,7]),k,r,np.zeros(3))
        np.testing.assert_allclose(uv,other,atol=1e-12)
        np.testing.assert_allclose(gradient,0,atol=1e-12);self.assertTrue(front.all())

    def test_warp_depth_jacobian_finite_difference(self):
        k,p,z=self.setup_camera();t=[.2,-.1,.3];r=np.eye(3)
        uv,gradient,_=m.warp_coordinates(p,z,k.tolist(),r,t);h=1e-6
        for i in range(len(z)):
            a=z.copy();b=z.copy();a[i]+=h;b[i]-=h
            ua=m.warp_coordinates(p,a,k,r,t)[0];ub=m.warp_coordinates(p,b,k,r,t)[0]
            np.testing.assert_allclose((ua[i]-ub[i])/(2*h),gradient[i],rtol=1e-6,atol=1e-9)

    def test_bilinear_affine_plane_and_image_gradient(self):
        yy,xx=np.mgrid[:5,:7];image=2*xx+3*yy+1;p=np.array([[1.3,2.4],[5.8,3.9]])
        value,gradient,valid=m.bilinear(image,p)
        np.testing.assert_allclose(value,2*p[:,0]+3*p[:,1]+1)
        np.testing.assert_allclose(gradient,[[2,3],[2,3]]);self.assertTrue(valid.all())

    def test_bilinear_invalid_boundaries(self):
        p=np.array([[0.,0.],[3.,1.],[1.,3.],[-.01,1.],[np.nan,1.]])
        value,gradient,valid=m.bilinear(np.ones((4,4)),p)
        np.testing.assert_array_equal(valid,[True,False,False,False,False])
        np.testing.assert_array_equal(value,[1,0,0,0,0]);np.testing.assert_allclose(gradient,0)

    def test_photometric_gradient_and_mask(self):
        k,p,z=self.setup_camera();yy,xx=np.mgrid[:5,:7];image=.1*xx**2+.07*yy**2;target=np.array([.2,.3,.4])
        loss,g,valid=m.photometric_depth_loss(p,z,target,image,k,np.eye(3),[.2,-.1,.3]);self.assertTrue(valid.all());h=1e-6
        for i in range(len(z)):
            a=z.copy();b=z.copy();a[i]+=h;b[i]-=h
            f=lambda d:m.photometric_depth_loss(p,d,target,image,k,np.eye(3),[.2,-.1,.3])[0]
            self.assertAlmostEqual((f(a)-f(b))/(2*h),g[i],places=7)
        p=np.vstack([p,[100,100]]);z=np.r_[z,2.];target=np.r_[target,0.]
        new,grad,valid=m.photometric_depth_loss(p,z,target,image,k,np.eye(3),[.2,-.1,.3])
        self.assertAlmostEqual(new,loss);self.assertFalse(valid[-1]);self.assertEqual(grad[-1],0)

    def test_empty_photometric_support_is_not_zero_loss(self):
        with self.assertRaises(ValueError):m.photometric_depth_loss([[100,100]],[2],[0],np.ones((4,4)),np.eye(3),np.eye(3),[0,0,0])
        uv,g,valid=m.warp_coordinates([[1,1]],[1],np.eye(3),np.eye(3),[0,0,-2])
        self.assertFalse(valid[0]);self.assertTrue(np.isnan(uv).all());np.testing.assert_array_equal(g,0)

    def test_minimum_and_strict_automask_ties(self):
        value,mask=m.reprojection_selection([[.1,10],[5,.2]],[[.3,.1],[.4,.8]])
        np.testing.assert_allclose(value,[.1,.2]);np.testing.assert_array_equal(mask,[True,False])
        _,mask=m.reprojection_selection([[.1,.2]],[[.1,.2]])
        self.assertFalse(mask.any())

    def test_log_scale_invariance_only_at_lambda_one(self):
        p=np.array([.1,.2,.5]);y=np.array([1.,2.,4.])
        self.assertAlmostEqual(m.log_depth_loss(p,y,lam=1)[0],m.log_depth_loss(p+3,y,lam=1)[0])
        self.assertAlmostEqual(m.log_depth_loss(p,y,lam=1)[1].sum(),0)
        self.assertNotAlmostEqual(m.log_depth_loss(p,y,lam=.5)[0],m.log_depth_loss(p+3,y,lam=.5)[0])

    def test_ordered_pair_form_requires_half_factor(self):
        # Eigen arXiv v1 p4 Eq2 uses 1/n^2 with sum i,j. With ordered
        # pairs the factor must be 1/(2*n^2) to equal Eq1 and Eq3.
        for error in [np.array([0.,1.]), np.array([-.3,1.1,2.,-.8])]:
            n=len(error)
            ordered=sum((a-b)**2 for a in error for b in error)/(2*n*n)
            centered=np.mean((error-error.mean())**2)
            actual=m.log_depth_loss(error,np.ones(n),lam=1)[0]
            self.assertAlmostEqual(actual,ordered)
            self.assertAlmostEqual(actual,centered)
        self.assertAlmostEqual(m.log_depth_loss([0.,1.],[1.,1.],lam=1)[0],.25)
        self.assertEqual(sum((a-b)**2 for a in [0,1] for b in [0,1])/4,.5)

    def test_camera_to_world_rays_preserve_optical_depth(self):
        k,p,z=self.setup_camera();theta=.3
        rotation=np.array([[np.cos(theta),0,np.sin(theta)],[0,1,0],[-np.sin(theta),0,np.cos(theta)]])
        origin=np.array([.1,.3,-.2])
        homogeneous=np.column_stack([p,np.ones(len(p))])
        world_rays=np.linalg.solve(k,homogeneous.T).T@rotation.T
        world=origin+z[:,None]*world_rays
        np.testing.assert_allclose((world-origin)@rotation,m.backproject(p,z,k),atol=1e-12)
        unit_rays=world_rays/np.linalg.norm(world_rays,axis=1,keepdims=True)
        self.assertGreater(np.max(np.abs(origin+z[:,None]*unit_rays-world)),.1)
        # Under this explicitly stated convention K R p is not R inv(K) p.
        incompatible=(k@rotation@homogeneous.T).T
        self.assertGreater(np.max(np.linalg.norm(np.cross(incompatible,world_rays),axis=1)),1)

    def test_log_loss_gradient_and_missing_truth(self):
        p=np.array([.1,.2,.3,.4]);y=np.array([1.,2.,np.nan,4.]);mask=np.array([1,1,0,1],dtype=bool)
        loss,g=m.log_depth_loss(p,y,mask,.5);h=1e-6
        for i in range(4):
            a=p.copy();b=p.copy();a[i]+=h;b[i]-=h
            self.assertAlmostEqual((m.log_depth_loss(a,y,mask)[0]-m.log_depth_loss(b,y,mask)[0])/(2*h),g[i],places=8)
        self.assertEqual(g[2],0)

    def test_network_forward_scalar_reference(self):
        x=np.arange(36).reshape(3,4,3)/36;p=m.initialize();result,_=m.forward(x,p)
        expected=np.zeros((2,3))
        for y,z in np.ndindex(expected.shape):
            channels=[]
            for c in range(2):
                value=p['bias'][c]+sum(x[y+i,z+j,k]*p['kernel'][i,j,k,c] for i,j,k in np.ndindex(2,2,3))
                channels.append(np.tanh(value))
            expected[y,z]=sum(v*w for v,w in zip(channels,p['head']))+p['offset'][0]
        np.testing.assert_allclose(result,expected,atol=1e-12)

    def test_all_29_parameters_and_36_pixels(self):
        x=np.random.default_rng(5).normal(size=(3,4,3));p=m.initialize();truth=np.array([[1.,2.,3.],[2.,3.,4.]])
        pred,cache=m.forward(x,p);_,g=m.log_depth_loss(pred,truth);dx,dp=m.backward(g,cache);h=1e-6
        objective=lambda x,p:m.log_depth_loss(m.forward(x,p)[0],truth)[0]
        for key,value in p.items():
            for idx in np.ndindex(value.shape):
                a={k:v.copy() for k,v in p.items()};b={k:v.copy() for k,v in p.items()};a[key][idx]+=h;b[key][idx]-=h
                self.assertAlmostEqual((objective(x,a)-objective(x,b))/(2*h),dp[key][idx],places=7)
        for idx in np.ndindex(x.shape):
            a=x.copy();b=x.copy();a[idx]+=h;b[idx]-=h
            self.assertAlmostEqual((objective(a,p)-objective(b,p))/(2*h),dx[idx],places=7)
        self.assertEqual(sum(v.size for v in p.values()),29)

    def test_real_update_and_raw_scale_error(self):
        d=m.demo();self.assertLess(d['supervised_loss_after'],d['supervised_loss_before'])
        self.assertLess(d['photometric_loss_after_depth_update'],d['photometric_loss_before'])
        self.assertEqual(d['raw_twice_depth']['AbsRel'],1)
        self.assertEqual(d['aligned_twice_depth']['AbsRel'],0)

    def test_depth_metrics_threshold_units_and_masks(self):
        r=m.depth_metrics([1.25,2],[1,2]);self.assertEqual(r['delta1'],.5)
        self.assertAlmostEqual(r['AbsRel'],.125);self.assertAlmostEqual(r['RMSE'],np.sqrt(.25**2/2))
        doubled=m.depth_metrics([2.5,4],[2,4]);self.assertEqual(doubled['AbsRel'],r['AbsRel']);self.assertAlmostEqual(doubled['RMSE'],2*r['RMSE'])
        self.assertEqual(m.depth_metrics([1,np.nan],[1,0],[1,0])['delta1'],1)

    def test_median_ratio_is_not_median_of_ratios(self):
        p=np.array([1.,1.,100.]);y=np.array([1.,10.,10.]);aligned,scale=m.median_scale(p,y)
        self.assertEqual(scale,10);self.assertEqual(np.median(y/p),1)
        self.assertGreater(m.depth_metrics(aligned,y)['AbsRel'],0)

    def test_affine_alignment_matches_lstsq_in_stated_domain(self):
        p=np.array([1.,2.,4.,8.]);y=np.array([3.,6.,7.,17.]);aligned,s,b=m.affine_alignment(p,y)
        expected=np.linalg.lstsq(np.c_[p,np.ones(4)],y,rcond=None)[0]
        np.testing.assert_allclose([s,b],expected)
        np.testing.assert_allclose(aligned,np.c_[p,np.ones(4)]@expected)
        inv=2*p+1;depth=1/inv
        self.assertGreater(np.max(np.abs(depth-1/(2*p))),.05)

    def test_degenerate_affine_fit(self):
        with self.assertRaises(ValueError):m.affine_alignment([1,1,1],[1,2,3])

    def test_invalid_domains(self):
        cases=[(m.intrinsics,([[0,0,0],[0,1,0],[0,0,1]],)),(m.backproject,([[1,1]],[-1],np.eye(3))),
               (m.project,([[0,0,-1]],np.eye(3))),(m.log_depth_loss,([0],[0])),
               (m.log_depth_loss,([0],[1],[False])),(m.log_depth_loss,([0],[1],None,2)),
               (m.depth_metrics,([0],[1])),(m.median_scale,([],[])),(m.forward,(np.zeros((1,1,3)),m.initialize()))]
        for f,args in cases:
            with self.assertRaises(ValueError):f(*args)

if __name__=='__main__':unittest.main()
