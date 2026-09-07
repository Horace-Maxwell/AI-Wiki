import unittest
import numpy as np
from numpy.testing import assert_allclose
from unet import conv_valid,pool2,upconv2,crop_to,make_parameters,forward


class ArchitectureChecks(unittest.TestCase):
    def test_upconv_literal_phases(self):
        x=np.array([[[5.]]]);k=np.array([[1.,2.],[3.,4.]])[...,None,None]
        assert_allclose(upconv2(x,k)[...,0],[[5,10],[15,20]])
        assert_allclose(upconv2(np.array([[[1.],[2.]]]),np.ones((2,2,1,1)))[...,0],[[1,1,2,2],[1,1,2,2]])

    def test_transposed_operator_against_explicit_matrix(self):
        rng=np.random.default_rng(31);k=rng.normal(size=(2,2,2,3));shape=(4,6,3)
        columns=[]
        for n in range(np.prod(shape)):
            basis=np.zeros(shape);basis.flat[n]=1
            columns.append(conv_valid(basis,k.swapaxes(2,3),stride=2).ravel())
        matrix=np.array(columns).T;x=rng.normal(size=(2,3,2));z=rng.normal(size=shape)
        assert_allclose(upconv2(x,k).ravel(),matrix.T @ x.ravel(),atol=1e-12)
        self.assertAlmostEqual(np.sum(upconv2(x,k)*z),np.sum(x*conv_valid(z,k.swapaxes(2,3),stride=2)),places=11)

    def test_pool_and_crop_literal(self):
        x=np.arange(16).reshape(4,4,1)
        assert_allclose(pool2(x)[...,0],[[5,7],[13,15]])
        assert_allclose(crop_to(x,[2,2])[...,0],[[5,6],[9,10]])
        assert_allclose(crop_to(x,[4,4]),x)
        for size in [[3,2],[6,2],[0,2]]:
            with self.assertRaises(ValueError):crop_to(x,size)
        with self.assertRaises(ValueError):pool2(np.zeros((3,4,1)))

    def test_complete_reduced_forward_shapes(self):
        p=make_parameters();logits,trace=forward(np.zeros((64,64,1)),p)
        self.assertEqual(logits.shape,(24,24,2));self.assertTrue(np.isfinite(logits).all())
        self.assertEqual([s[:2] for name,s in trace if name=='skip'],[[60,60],[26,26]])
        self.assertEqual([s for name,s in trace if name=='bottleneck'],[[9,9,8]])
        self.assertEqual([s[:2] for name,s in trace if name=='upsampled'],[[18,18],[28,28]])
        self.assertEqual([s[:2] for name,s in trace if name=='decoded'],[[14,14],[24,24]])
        self.assertEqual(forward(np.zeros((44,44,1)),p)[0].shape,(4,4,2))

    def test_full_original_geometry_with_small_channels(self):
        # Four down/up levels and valid spatial geometry; channels reduced, not original model weights.
        output,trace=forward(np.zeros((572,572,1)),make_parameters(base=1,levels=4))
        self.assertEqual(output.shape,(388,388,2))
        self.assertEqual([s[0] for name,s in trace if name=='skip'],[568,280,136,64])
        self.assertEqual([s[0] for name,s in trace if name=='bottleneck'],[28])
        self.assertEqual([s[0] for name,s in trace if name=='decoded'],[52,100,196,388])

    def test_invalid_operator_inputs(self):
        for x in [np.zeros((0,2,1)),np.zeros((2,2)),np.full((2,2,1),np.nan)]:
            with self.assertRaises(ValueError):upconv2(x,np.ones((2,2,1,1)))
        with self.assertRaises(ValueError):conv_valid(np.zeros((2,2,1)),np.zeros((3,3,1,1)))
        with self.assertRaises(ValueError):upconv2(np.zeros((2,2,1)),np.zeros((3,3,1,1)))
        with self.assertRaises(ValueError):forward(np.zeros((32,32,1)),make_parameters())


if __name__=='__main__':unittest.main()
