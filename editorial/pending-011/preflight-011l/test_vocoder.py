import unittest
import numpy as np
import vocoder as m


class VocoderChecks(unittest.TestCase):
    def test_01_roundtrip(self):
        x=np.random.default_rng(3).normal(size=64)
        for length,hop in [(8,1),(16,4),(32,16)]:
            np.testing.assert_allclose(m.istft(m.stft(x,length,hop),64,hop),x,atol=1e-14)

    def test_02_exact_window_denominator(self):
        ids,w=m.geometry(32,16,4);den=np.zeros(32)
        np.add.at(den,ids.ravel(),np.broadcast_to(w*w,ids.shape).ravel())
        np.testing.assert_allclose(den,2.,atol=1e-14)

    def test_03_analysis_basis_lstsq(self):
        rng=np.random.default_rng(2);raw=rng.normal(size=(8,8));s=np.fft.fft(raw,axis=1,norm='ortho')
        # Construct the whole real analysis operator independently from impulses.
        basis=np.column_stack([m.stft(row,8,4).ravel() for row in np.eye(32)])
        expected=np.linalg.lstsq(np.vstack([basis.real,basis.imag]),np.r_[s.real.ravel(),s.imag.ravel()],rcond=None)[0]
        np.testing.assert_allclose(m.istft(s,32,4),expected,atol=1e-13)

    def test_04_projection_idempotence_and_orthogonality(self):
        rng=np.random.default_rng(4);s=np.fft.fft(rng.normal(size=(8,16)),axis=1,norm='ortho')
        projected=m.stft(m.istft(s,64,8),16,8)
        np.testing.assert_allclose(m.stft(m.istft(projected,64,8),16,8),projected,atol=1e-14)
        valid=m.stft(rng.normal(size=64),16,8)
        self.assertAlmostEqual(float(np.vdot(s-projected,valid).real),0.,places=12)

    def test_05_gl_nonincreasing(self):
        x=np.sin(2*np.pi*np.arange(64)/16);mag=abs(m.stft(x,16,4))
        r=m.reconstruct(mag,64,4,30)
        self.assertTrue(np.all(np.diff(r['history'])<=1e-12));self.assertLess(r['history'][-1],r['history'][0]/10)

    def test_06_zero_magnitude(self):
        r=m.reconstruct(np.zeros((8,16)),64,8,2)
        np.testing.assert_array_equal(r['signal'],np.zeros(64));self.assertEqual(r['history'][-1],0.)

    def test_07_phase_ambiguity(self):
        x=np.linspace(-1,1,64)
        np.testing.assert_allclose(abs(m.stft(x,16,4)),abs(m.stft(-x,16,4)),atol=1e-14,rtol=0)
        self.assertGreater(np.mean((x-(-x))**2),1)

    def test_08_seed_reproducibility(self):
        mag=abs(m.stft(np.sin(np.arange(64)),16,8));a=m.reconstruct(mag,64,8,5,7);b=m.reconstruct(mag,64,8,5,7)
        np.testing.assert_allclose(a['signal'],b['signal'],atol=1e-13,rtol=0)
        self.assertFalse(np.allclose(a['signal'],m.reconstruct(mag,64,8,5,8)['signal']))

    def test_09_invalid_geometry(self):
        for args in [(15,8,4),(64,7,1),(64,16,3),(64,16,16),(64,128,4),(64,16,True)]:
            with self.subTest(args=args),self.assertRaises(ValueError):m.geometry(*args)

    def test_10_invalid_spectrum(self):
        a=np.zeros((8,16),complex);a[0,1]=1j
        with self.assertRaises(ValueError):m.istft(a,64,8)
        for a in [np.full((8,16),np.nan),np.ones((7,16)),np.ones((8,16))*10001]:
            with self.subTest(shape=a.shape),self.assertRaises(ValueError):m.istft(a,64,8)

    def test_11_invalid_reconstruction(self):
        for a in [-np.ones((8,16)),np.ones((8,16))*33,np.zeros((7,16))]:
            with self.subTest(shape=a.shape),self.assertRaises(ValueError):m.reconstruct(a,64)
        for kw in [dict(iterations=-1),dict(seed=-1),dict(iterations=True)]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.reconstruct(np.zeros((8,16)),64,**kw)

    def test_12_stable_source_filter(self):
        r=m.source_filter();self.assertTrue(all(0<x<1 for x in r['pole_radii']))
        np.testing.assert_allclose(r['pole_radii'],np.exp(-np.pi*np.array([100,120,180])/8000))
        self.assertAlmostEqual(float(np.max(abs(r['signal']))),1.)

    def test_13_pitch_not_formants(self):
        a=m.source_filter();b=m.source_filter(f0=250)
        np.testing.assert_array_equal(a['formants'],b['formants']);self.assertEqual(a['pole_radii'],b['pole_radii'])
        np.testing.assert_allclose(a['excitation'][:-64],a['excitation'][64:],atol=1e-13)
        np.testing.assert_allclose(b['excitation'][:-32],b['excitation'][32:],atol=1e-13)
        self.assertFalse(np.allclose(a['signal'],b['signal']))

    def test_14_noise_and_seed(self):
        a=m.source_filter(noise=.5);b=m.source_filter(noise=.5)
        np.testing.assert_allclose(a['signal'],b['signal'],atol=1e-13,rtol=0)
        self.assertFalse(np.allclose(a['signal'],m.source_filter(noise=0)['signal']))

    def test_15_source_filter_boundaries(self):
        for kw in [dict(f0=0),dict(fs=0),dict(formants=[4000]),dict(bandwidths=[0,0,0]),dict(n=0),dict(noise=np.nan),dict(formants=[np.iinfo(np.int64).min])]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):m.source_filter(**kw)

    def test_16_demo(self):
        d=m.demo();self.assertLess(d['roundtrip_error'],1e-14)
        self.assertLess(d['recovery']['sign_flipped_magnitude_error'],1e-14)
        self.assertGreater(d['recovery']['waveform_mse'],d['recovery']['history'][-1])


if __name__=='__main__':unittest.main()
