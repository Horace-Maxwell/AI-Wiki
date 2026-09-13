import unittest
import numpy as np
import wavenet as m


class WaveNetChecks(unittest.TestCase):
    def test_01_companding_inverse(self):
        x=np.linspace(-1,1,99)
        np.testing.assert_allclose(m.mu_transform(m.mu_transform(x),inverse=True),x,atol=1e-15)
        np.testing.assert_array_equal(m.mu_transform([-1,0,1]),[-1,0,1])

    def test_02_companding_resolution(self):
        self.assertGreater(float(m.mu_transform([.01])[0]),.01)
        np.testing.assert_allclose(m.mu_transform([-.1]),-m.mu_transform([.1]))

    def test_03_quantization_convention(self):
        np.testing.assert_array_equal(m.quantize([-1,0,1]),[0,8,15])
        np.testing.assert_allclose(m.decode([0,15]),[-1,1],atol=1e-15,rtol=0)
        self.assertGreater(m.decode([8])[0],0) # An even alphabet has no exact center.

    def test_04_quantization_error(self):
        x=np.linspace(-1,1,101);q=16;codes=m.quantize(x)
        self.assertLessEqual(np.max(abs(m.mu_transform(x)-(2*codes/(q-1)-1))),1/(q-1)+1e-14)

    def test_05_stable_probabilities(self):
        p=m.initialize();p['b']=np.linspace(-16,16,16)
        r=m.objective([0,15,1],p);np.testing.assert_allclose(r['probabilities'].sum(axis=1),1)
        self.assertTrue(np.isfinite(r['loss']));self.assertTrue(np.all(r['probabilities']>0))

    def test_06_uniform_loss(self):
        p=m.initialize();p={k:np.zeros_like(v) for k,v in p.items()}
        self.assertAlmostEqual(m.objective([0,3,15],p)['loss'],np.log(16))

    def test_07_all_parameter_gradients(self):
        p=m.initialize();codes=np.array([1,4,8,15,2,5,9,10,11]);r=m.objective(codes,p)
        self.assertEqual(p['r'].shape,(2,));self.assertTrue(np.all(abs(r['gradient']['r'])>1e-8))
        for name,a in p.items():
            for index in np.ndindex(a.shape):
                plus={k:v.copy() for k,v in p.items()};minus={k:v.copy() for k,v in p.items()}
                plus[name][index]+=1e-6;minus[name][index]-=1e-6
                numeric=(m.objective(codes,plus)['loss']-m.objective(codes,minus)['loss'])/2e-6
                self.assertAlmostEqual(r['gradient'][name][index],numeric,places=8,msg=str((name,index)))

    def test_08_no_present_or_future_leak(self):
        p=m.initialize();a=np.arange(20)%16;b=a.copy();b[7:]=(b[7:]+2)%16
        np.testing.assert_array_equal(m.objective(a,p)['logits'][:8],m.objective(b,p)['logits'][:8])

    def test_09_exact_receptive_neighborhood(self):
        p=m.initialize();a=np.arange(24)%16;b=a.copy();b[5]=(b[5]+3)%16
        delta=np.max(abs(m.objective(a,p)['logits']-m.objective(b,p)['logits']),axis=1)
        np.testing.assert_array_equal(np.flatnonzero(delta>1e-12),np.arange(6,14))

    def test_10_first_output_start_value(self):
        p=m.initialize();a=m.objective([0],p);b=m.objective([15],p)
        np.testing.assert_array_equal(a['logits'],b['logits'])
        np.testing.assert_array_equal(a['logits'][0],p['b'])

    def test_11_actual_training(self):
        x=.7*np.sin(2*np.pi*np.arange(96)/8);r=m.fit(m.quantize(x))
        self.assertLess(r['history'][-1],r['history'][0]/2)
        self.assertGreater(np.linalg.norm(r['parameters']['f']-m.initialize()['f']),.1)

    def test_12_sampling(self):
        p=m.initialize();a=m.sample(p,count=10,seed=3);b=m.sample(p,count=10,seed=3)
        np.testing.assert_array_equal(a,b);self.assertTrue(np.all((a>=0)&(a<16)))
        self.assertFalse(np.array_equal(a,m.sample(p,count=10,seed=4)))

    def test_13_invalid_codec(self):
        for x in [[np.nan],[1.01],[np.iinfo(np.int64).min],[True],[]]:
            with self.subTest(x=x),self.assertRaises(ValueError):m.quantize(x)
        for codes in [[-1],[16],[1.5],[]]:
            with self.subTest(codes=codes),self.assertRaises(ValueError):m.decode(codes)

    def test_14_invalid_network(self):
        for c in [[],[16],[-1],[1.1],[[1]],np.zeros(513,int)]:
            with self.subTest(c=str(c)[:20]),self.assertRaises(ValueError):m.objective(c,m.initialize())
        p=m.initialize();p['f'][0,0]=np.nan
        with self.assertRaises(ValueError):m.objective([1],p)

    def test_15_bounds_and_zero_steps(self):
        for kw in [dict(count=0),dict(temperature=0),dict(seed=-1)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.sample(m.initialize(),**kw)
        r=m.fit([0,1],steps=0);self.assertEqual(len(r['history']),1)

    def test_16_demo(self):
        d=m.demo();self.assertEqual(d['causal']['maximum_change_at_or_before'],0.)
        self.assertEqual(d['causal']['changed_output_positions'],list(range(51,59)))


if __name__=='__main__':unittest.main()
