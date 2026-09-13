import unittest
import numpy as np
import tacotron as m


class TacotronChecks(unittest.TestCase):
    def setUp(self):
        self.memory=np.array([[1.,0.],[0.,1.],[-1.,.5]])
        self.mel=np.array([[.2,.1],[.3,.2],[.5,.4],[.6,.5],[.7,.4],[.4,.2],[.1,.1]])
        self.linear=self.mel@np.array([[1.,.5,.2],[.3,.8,1.1]])

    def test_01_packing(self):
        r=m.pack(self.mel);self.assertEqual(r['padding'],1);self.assertEqual(r['blocks'].shape,(4,2,2))
        np.testing.assert_array_equal(r['padded'][-1],[0,0])

    def test_02_teacher_forcing_every_rth_frame(self):
        r=m.pack(self.mel);np.testing.assert_array_equal(r['feedback'],np.vstack([np.zeros(2),self.mel[[1,3,5]]]))
        r=m.pack(self.mel,r=3);np.testing.assert_array_equal(r['feedback'],np.vstack([np.zeros(2),self.mel[[2,5]]]))

    def test_03_attention_normalization_and_context(self):
        a,c,_=m.attention(self.memory,np.zeros(2),np.zeros(2))
        np.testing.assert_allclose(a,1/3);np.testing.assert_allclose(c,self.memory.mean(axis=0))

    def test_04_context_is_convex(self):
        a,c,_=m.attention(self.memory,np.array([.2,.3]),np.array([.4,-.6]))
        self.assertTrue(np.all(a>0));self.assertAlmostEqual(a.sum(),1)
        self.assertTrue(np.all(c<=self.memory.max(axis=0)));self.assertTrue(np.all(c>=self.memory.min(axis=0)))

    def test_05_all_parameter_gradients(self):
        p=m.initialize();r=m.objective(self.memory,self.mel,self.linear,p)
        for name,a in p.items():
            for index in np.ndindex(a.shape):
                plus={k:v.copy() for k,v in p.items()};minus={k:v.copy() for k,v in p.items()}
                plus[name][index]+=1e-6;minus[name][index]-=1e-6
                numeric=(m.objective(self.memory,self.mel,self.linear,plus)['loss']-m.objective(self.memory,self.mel,self.linear,minus)['loss'])/2e-6
                self.assertAlmostEqual(r['gradient'][name][index],numeric,places=8,msg=str((name,index)))

    def test_06_l1_loss_includes_padding(self):
        p=m.initialize();r=m.objective(self.memory,self.mel,self.linear,p)
        expected=np.mean(abs(r['mel']-np.pad(self.mel,((0,1),(0,0)))))+np.mean(abs(r['linear']-np.pad(self.linear,((0,1),(0,0)))))
        self.assertAlmostEqual(r['loss'],expected)
        unpadded=np.mean(abs(r['mel'][:-1]-self.mel))+np.mean(abs(r['linear'][:-1]-self.linear))
        self.assertNotAlmostEqual(r['loss'],unpadded)

    def test_07_l1_subgradient_at_zero(self):
        p={k:np.zeros_like(v) for k,v in m.initialize().items()}
        r=m.objective(self.memory,np.zeros((2,2)),np.zeros((2,3)),p)
        self.assertEqual(r['loss'],0.)
        for g in r['gradient'].values():np.testing.assert_array_equal(g,0)

    def test_08_post_context_future_access(self):
        k=m.smoother(4);y=np.zeros((4,2));y[2]=1
        np.testing.assert_allclose((k@y)[1],[.1,.1])
        np.testing.assert_allclose(k.sum(axis=1),[.9,1,1,.9])

    def test_09_inference_feedback(self):
        r=m.generate(self.memory,m.initialize())
        np.testing.assert_array_equal(r['feedback'][0],[0,0])
        np.testing.assert_array_equal(r['feedback'][1:],r['mel'][[1,3,5]])
        self.assertEqual(r['stopping'],'external fixed step limit')

    def test_10_training_changes_parameters(self):
        r=m.fit(self.memory,self.mel,self.linear)
        self.assertLess(r['history'][-1],r['history'][0]/2)
        for name in r['parameters']:self.assertGreater(np.linalg.norm(r['parameters'][name]-m.initialize()[name]),1e-4)

    def test_11_teacher_vs_inference(self):
        p=m.initialize();a=m.objective(self.memory,self.mel,self.linear,p);b=m.generate(self.memory,p)
        np.testing.assert_allclose(a['mel'][:2],b['mel'][:2],atol=1e-14,rtol=0)
        self.assertFalse(np.allclose(a['mel'][2:],b['mel'][2:]))

    def test_12_reduction_factor_one(self):
        r=m.objective(self.memory,self.mel,self.linear,m.initialize(1),r=1)
        self.assertEqual(r['padding'],0);self.assertEqual(r['attention'].shape,(7,3))

    def test_13_invalid_frames(self):
        for frames in [[],[[1]],[[np.nan,0]],[[np.iinfo(np.int64).min,0]]]:
            with self.subTest(frames=frames),self.assertRaises(ValueError):m.pack(frames)
        with self.assertRaises(ValueError):m.objective(self.memory,self.mel,self.linear[:-1],m.initialize())

    def test_14_invalid_parameters(self):
        p=m.initialize();p['v']=np.zeros(3)
        with self.assertRaises(ValueError):m.objective(self.memory,self.mel,self.linear,p)
        p=m.initialize();p['w'][0,0]=np.inf
        with self.assertRaises(ValueError):m.generate(self.memory,p)

    def test_15_limits(self):
        for kw in [dict(r=0),dict(steps=0),dict(steps=17)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.generate(self.memory,m.initialize(),**kw)
        r=m.fit(self.memory,self.mel,self.linear,steps=0);self.assertEqual(len(r['history']),1)

    def test_16_demo(self):
        d=m.demo();self.assertEqual(d['padded_frames'],8);self.assertEqual(d['padding'],1)
        self.assertEqual(len(d['teacher']['mel']),8);self.assertEqual(len(d['inference']['mel']),8)


if __name__=='__main__':unittest.main()
