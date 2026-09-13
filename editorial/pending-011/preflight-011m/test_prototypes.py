"""Independent arithmetic, gradients, protocols and bounded-input checks."""
import copy
import importlib.util
import itertools
import json
from pathlib import Path
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parent

def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

codec=load('codec');metrics=load('metrics')

class CodecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.output=codec.demo()
    def test_01_blocks(self):
        np.testing.assert_array_equal(codec.blocks([1,.5,-1]),[[1,.5,-1,0]])
        for x in [[],[2],[float('nan')],[[0]],np.zeros(1025),[True]]:
            with self.assertRaises(ValueError):codec.blocks(x)
    def test_02_quantizer_hand(self):
        b=np.zeros((2,4,2));b[0,1]=[1,0];b[1,1]=[0,.5]
        q=codec.quantize([[1,.6]],b)
        np.testing.assert_array_equal(q['codes'],[[1,1]])
        np.testing.assert_allclose(q['values'],[[1,.5]])
        np.testing.assert_allclose(q['residual_mse'],[.68,.18,.005])
    def test_03_ties_and_zero(self):
        q=codec.quantize([[0,0],[1,1]],np.zeros((2,4,2)))
        np.testing.assert_array_equal(q['codes'],0)
        np.testing.assert_allclose(q['residual_mse'],[.5,.5,.5])
    def test_04_residual_bound(self):
        rng=np.random.default_rng(23)
        for _ in range(20):
            b=rng.uniform(-8,8,(2,4,2));b[:,0]=0
            errors=codec.quantize(rng.uniform(-64,64,(16,2)),b)['residual_mse']
            self.assertTrue(np.all(np.diff(errors)<=1e-12))
    def test_05_lloyd_bounds(self):
        b=np.zeros((2,4,2));b[:,1]=1;b[:,2]=-2;b[:,3]=3
        updated=codec.update_books([[64,64],[60,60]],b)
        np.testing.assert_array_equal(updated[:,0],0)
        self.assertLessEqual(abs(updated).max(),8)
        np.testing.assert_array_equal(updated[:,2],b[:,2])
        self.assertFalse(np.shares_memory(updated,b))
    def test_06_decoder_gradient(self):
        x=np.array([.1,.5,-.3,.2,.6,-.2,.1,-.5]);p=codec.initialize();r=codec.objective(x,p);eps=1e-6
        for index in np.ndindex(p['decoder'].shape):
            plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus['decoder'][index]+=eps;minus['decoder'][index]-=eps
            numerical=(codec.objective(x,plus)['loss']-codec.objective(x,minus)['loss'])/(2*eps)
            self.assertAlmostEqual(numerical,r['gradient']['decoder'][index],places=8)
    def test_07_encoder_surrogate_gradient(self):
        signal=np.array([.1,.5,-.3,.2,.6,-.2,.1,-.5]);p=codec.initialize();r=codec.objective(signal,p);x=codec.blocks(signal);eps=1e-6
        def surrogate(e):
            z=x@e;q=z+r['quantized']-r['latent']
            return np.mean((q@p['decoder']-x)**2)+.25*np.mean((z-r['quantized'])**2)
        for index in np.ndindex(p['encoder'].shape):
            plus=p['encoder'].copy();minus=plus.copy();plus[index]+=eps;minus[index]-=eps
            self.assertAlmostEqual((surrogate(plus)-surrogate(minus))/(2*eps),r['gradient']['encoder'][index],places=8)
    def test_08_surrogate_not_discrete_derivative(self):
        p=dict(encoder=np.eye(4,2),decoder=np.eye(2,4),books=np.zeros((2,4,2)));p['books'][:,1:]=4
        x=[.2,.1,0,0];r=codec.objective(x,p,beta=0);eps=1e-6
        plus=copy.deepcopy(p);minus=copy.deepcopy(p);plus['encoder'][0,0]+=eps;minus['encoder'][0,0]-=eps
        true=(codec.objective(x,plus,beta=0)['loss']-codec.objective(x,minus,beta=0)['loss'])/(2*eps)
        self.assertEqual(true,0);self.assertAlmostEqual(r['gradient']['encoder'][0,0],-.02)
    def test_09_packet_known_bits(self):
        packet=codec.pack(np.array([[0,1],[2,3]]),8,b'abcd')
        self.assertEqual(packet,b'AWC1\x00\x08\x02\x02abcd\x1b')
        np.testing.assert_array_equal(codec.unpack(packet,b'abcd')['codes'],[[0,1],[2,3]])
    def test_10_packet_padding_and_size(self):
        packet=codec.pack(np.array([[3]]),1,b'abcd');self.assertEqual(packet[-1],192)
        for bad in [packet[:-1],packet+b'\0',packet[:-1]+b'\xc1',b'BAD!'+packet[4:]]:
            with self.assertRaises(ValueError):codec.unpack(bad,b'abcd')
        with self.assertRaises(ValueError):codec.unpack(packet,b'xxxx')
    def test_11_packet_extremes(self):
        for n,active in itertools.product([1,3,4,5,1024],[1,2]):
            c=np.arange(((n+3)//4)*active).reshape(-1,active)%4;p=codec.pack(c,n,b'abcd');u=codec.unpack(p,b'abcd')
            np.testing.assert_array_equal(c,u['codes']);self.assertEqual(u['length'],n)
            self.assertEqual(len(p),12+(c.size*2+7)//8)
    def test_12_roundtrip_and_model(self):
        p=codec.initialize();x=np.linspace(-.5,.5,7)
        for active in [1,2]:
            packet=codec.encode(x,p,active);decoded=codec.decode(packet,p)
            np.testing.assert_allclose(decoded,codec.objective(x,p,active)['signal']);self.assertEqual(len(decoded),7)
        q=copy.deepcopy(p);q['decoder'][0,0]+=.01
        with self.assertRaises(ValueError):codec.decode(packet,q)
        q=copy.deepcopy(p);q['encoder']*=.5;self.assertEqual(codec.model_tag(p),codec.model_tag(q))
    def test_13_training(self):
        t=self.output['training'];self.assertLess(t['last'],t['first']);self.assertEqual(len(t['history']),26)
        self.assertGreater(t['history'][1],t['first'])
        self.assertAlmostEqual(t['last'],.0465890376549014,places=10)
        zero=codec.fit(np.zeros(8),steps=2);self.assertEqual(zero['history'],[0,0,0])
    def test_14_rate_accounting(self):
        self.assertEqual(self.output['protocol']['model_bytes'],192)
        for active,expected in [('1',(4000,20,10000)),('2',(8000,28,14000))]:
            r=self.output['rates'][active];self.assertEqual((r['nominal_bps'],r['packet_bytes'],r['packet_bps']),expected)
    def test_15_latent_not_waveform(self):
        v=self.output['latent_vs_decoded'];np.testing.assert_allclose(v['latent_mse'],[.5,.145]);np.testing.assert_allclose(v['decoded_mse'],[.5,12.52])
    def test_16_invalid_model_and_settings(self):
        p=codec.initialize()
        for bad in [dict(p,extra=1),dict(p,decoder=np.zeros((4,2))),dict(p,books=np.ones((2,4,2)))]:
            with self.assertRaises(ValueError):codec.parameters(bad)
        for active in [0,3,True,1.5]:
            with self.assertRaises(ValueError):codec.quantize([[0,0]],p['books'],active)
        for rate in [0,.2,float('nan'),True]:
            with self.assertRaises(ValueError):codec.fit([0],steps=0,rate=rate)

class MetricsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.output=metrics.demo()
    def test_01_edit_counts(self):
        r=metrics.align('a b c','a x c z');self.assertEqual(r['counts'],dict(H=2,S=1,D=0,I=1));self.assertEqual(r['wer'],2/3)
        self.assertEqual(metrics.align('a b c','a')['counts'],dict(H=1,S=0,D=2,I=0))
    def test_02_independent_distance_oracle(self):
        def distance(a,b):
            if not a:return len(b)
            if not b:return len(a)
            return min(distance(a[1:],b[1:])+(a[0]!=b[0]),1+distance(a[1:],b),1+distance(a,b[1:]))
        strings=['']+[' '.join(s) for n in [1,2,3] for s in itertools.product('ab',repeat=n)]
        for a,b in itertools.product(strings,repeat=2):
            r=metrics.align(a,b);self.assertEqual(r['edits'],distance(a.split(),b.split()))
            c=r['counts'];self.assertEqual(c['H']+c['S']+c['D'],len(a.split()));self.assertEqual(c['H']+c['S']+c['I'],len(b.split()))
    def test_03_tie_policy(self):self.assertEqual(metrics.align('a b','b a')['operations'],['S','S'])
    def test_04_empty_reference(self):
        for hypothesis,n in [('',0),('invented words',2)]:
            r=metrics.align('',hypothesis);self.assertIsNone(r['wer']);self.assertEqual(r['counts']['I'],n)
    def test_05_normalization_and_over_100(self):
        self.assertEqual(self.output['normalization']['wer'],.5);self.assertEqual(self.output['over_100_percent']['wer'],3)
        self.assertEqual(metrics.align('a\n b','a b')['wer'],0)
    def test_06_micro_macro_reversal(self):
        s=self.output['corpus']['summary'];self.assertEqual(s['a']['pooled_wer'],.1);self.assertEqual(s['b']['pooled_wer'],.3)
        self.assertEqual(s['a']['macro_wer'],.5);self.assertAlmostEqual(s['b']['macro_wer'],1/6)
        self.assertEqual(s['a']['sentence_error_rate'],.5)
    def test_07_mixed_empty_corpus(self):
        r=metrics.evaluate([dict(id='1',speaker='s',reference='',a='x',b=''),dict(id='2',speaker='s',reference='y',a='y',b='y')])
        self.assertEqual(r['summary']['a']['pooled_wer'],1);self.assertEqual(r['summary']['a']['macro_wer'],0);self.assertEqual(r['summary']['a']['empty_reference_insertions'],1)
    def test_08_bootstrap_exact(self):
        r=self.output['bootstrap'];self.assertEqual(r['replicates'],4);np.testing.assert_allclose(r['differences'],[1,-.2,-.2,-1/3])
        np.testing.assert_allclose(r['percentile_95'],[-.3233333333333333,.91]);self.assertAlmostEqual(r['observed_delta'],-.2)
    def test_09_cluster_pairing(self):
        rows=[dict(id=str(i),speaker=str(i//2),reference='a b',a='a',b='a b') for i in range(4)]
        r=metrics.paired_bootstrap(rows);np.testing.assert_allclose(r['differences'],.5)
        for row in rows:row['a'],row['b']=row['b'],row['a']
        np.testing.assert_allclose(metrics.paired_bootstrap(rows)['differences'],-.5)
    def test_10_bootstrap_invalid(self):
        for rows in [[dict(id='1',speaker='s',reference='a',a='a',b='a')],[dict(id='1',speaker='s',reference='',a='',b=''),dict(id='2',speaker='t',reference='a',a='a',b='a')]]:
            with self.assertRaises(ValueError):metrics.paired_bootstrap(rows)
    def test_11_envelope_correlations(self):
        cases=self.output['envelope_cases']
        for name,value in [('same',1),('gain',1),('reversed',-1)]:self.assertAlmostEqual(cases[name]['score'],value)
        self.assertEqual(cases['silent']['status'],'degenerate-energy');self.assertEqual(cases['constant']['status'],'constant-envelope')
    def test_12_envelope_clipping(self):
        x=np.array([0.,1,2,3]);y=np.array([8.,0,0,1]);r=metrics.envelope_component(x,y,beta=-1)
        alpha=np.sqrt(14/65);clipped=np.minimum(alpha*y,(1+10**(.05))*x)
        np.testing.assert_allclose(r['clipped'],clipped);self.assertEqual(r['clipped'][0],0)
        self.assertAlmostEqual(r['score'],np.corrcoef(x,clipped)[0,1])
    def test_13_ratings_dimensions(self):
        r=self.output['ratings'];self.assertEqual(r['dimensions'],['SIG','BAK','OVRL']);self.assertEqual(r['replicates'],27)
        np.testing.assert_allclose(r['paired_mean_delta'],[-2/3,1,-2/3])
        self.assertGreater(r['a'][1],r['b'][1]);self.assertLess(r['a'][2],r['b'][2])
    def test_14_ratings_identical_and_shift(self):
        x=np.full((2,2,3),3.);r=metrics.ratings_summary(x,x)
        np.testing.assert_array_equal(r['listener_bootstrap_95'],np.zeros((3,2)))
        np.testing.assert_allclose(metrics.ratings_summary(x+1,x)['listener_bootstrap_95'],np.ones((3,2)))
    def test_15_input_validation(self):
        for text in [None,3,'x'*65,' '.join(['a']*129)]:
            with self.assertRaises(ValueError):metrics.tokens(text)
        for x,y,beta in [([1,2],[-1,2],-15),([1,2],[1,np.nan],-15),([1],[1],-15),([1,2],[1,2],0),([True,False],[1,2],-15)]:
            with self.assertRaises(ValueError):metrics.envelope_component(x,y,beta)
        with self.assertRaises(ValueError):metrics.ratings_summary(np.zeros((2,1,3)),np.ones((2,1,3)))
    def test_16_records_and_json(self):
        row=dict(id='1',speaker='s',reference='',a='',b='')
        with self.assertRaises(ValueError):metrics.evaluate([row,row])
        r=metrics.evaluate([row]);self.assertIsNone(r['summary']['a']['pooled_wer']);self.assertIsNone(r['summary']['a']['macro_wer'])
        json.dumps(self.output,allow_nan=False)

if __name__=='__main__':unittest.main()
