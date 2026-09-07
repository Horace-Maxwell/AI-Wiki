from pathlib import Path
import unittest
def program():
    return (Path(__file__).parent/'example.py').read_text()

class ImageFormationTests(unittest.TestCase):
    def setUp(self):
        import numpy as np
        self.np=np;self.m={'__name__':'example'};exec(program(),self.m);self.k=[100,120,32,24]
    def test_projection_depth_ambiguity_and_center(self):
        np=self.np
        np.testing.assert_allclose(self.m['project']([[1,.5,5],[2,1,10]],self.k),[[52,36],[52,36]])
        np.testing.assert_allclose(self.m['project']([[1,.5,5]],self.k,translation=[-1,0,0]),[[32,36]])
    def test_homogeneous_reference_with_nontrivial_pose(self):
        np=self.np;r=np.array([[0,-1,0],[1,0,0],[0,0,1.]]) ;t=np.array([.3,-.2,1.])
        p=np.random.default_rng(8).normal(size=(20,3));p[:,2]+=5
        k=np.array([[100,0,32],[0,120,24],[0,0,1.]])
        h=np.column_stack((p,np.ones(len(p))))@(k@np.column_stack((r,t))).T
        np.testing.assert_allclose(self.m['project'](p,self.k,r,t),h[:,:2]/h[:,2,None],atol=1e-12)
    def test_backprojection_uses_camera_z_not_ray_length(self):
        np=self.np;out=self.m['backproject']([[52,36]],[5],self.k)
        np.testing.assert_allclose(out,[[1,.5,5]])
        self.assertNotAlmostEqual(float(np.linalg.norm(out)),5)
    def test_scaling_image_intrinsics(self):
        np=self.np;p=[[1,.5,5]]
        np.testing.assert_allclose(self.m['project'](p,[200,240,64,48]),2*self.m['project'](p,self.k))
    def test_invalid_geometry_and_shapes(self):
        np=self.np
        for p in [[[1,2,0]],[[1,2,-1]],[[np.nan,0,1]],[[1,2]]]:
            with self.assertRaises(ValueError):self.m['project'](p,self.k)
        with self.assertRaises(ValueError):self.m['project']([[0,0,1]],self.k,np.diag([-1,1,1]))
        with self.assertRaises(ValueError):self.m['backproject']([[1,2]],[-1],self.k)

if __name__=='__main__':unittest.main()
