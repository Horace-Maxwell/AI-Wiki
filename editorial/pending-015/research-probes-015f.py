"""Independent original checks of the three probabilistic/return derivations."""
import json,math,unittest
import numpy as np
RESULTS={}
class DerivationTests(unittest.TestCase):
 def test_gaussian_kl_against_numerical_log_density_integral(self):
  x=np.linspace(-10,10,200001);dx=x[1]-x[0]
  values=[]
  for mq,vq,mp,vp in [(1.,.25,0.,1.),(0.,1.,1.,.25)]:
   logq=-.5*(np.log(2*np.pi*vq)+(x-mq)**2/vq)
   logp=-.5*(np.log(2*np.pi*vp)+(x-mp)**2/vp)
   numeric=float(np.sum(np.exp(logq)*(logq-logp))*dx)
   formula=.5*(math.log(vp/vq)+(vq+(mq-mp)**2)/vp-1)
   self.assertAlmostEqual(numeric,formula,places=9);values.append(formula)
  self.assertAlmostEqual(values[0],.8181471805599453);self.assertAlmostEqual(values[1],2.8068528194400546)
  RESULTS['gaussian_kl']=dict(forward=values[0],reverse=values[1])
 def test_negative_elbo_bound_and_posterior_equality(self):
  prior=np.array([.4,.6]);likelihood=np.array([.2,.8]);evidence=float(prior@likelihood)
  out=[]
  for posterior in (np.array([.5,.5]),prior*likelihood/evidence):
   bound=float(posterior@np.log(likelihood)-posterior@np.log(posterior/prior))
   gap=math.log(evidence)-bound;self.assertGreaterEqual(gap,-1e-14);out.append(gap)
  self.assertAlmostEqual(out[1],0);RESULTS['elbo']=dict(log_evidence=math.log(evidence),gaps=out)
 def test_finite_lambda_boundary_and_termination(self):
  def backward(rewards,values,cont,lam,gamma=.9):
   g=values[-1];out=[]
   for r,v,c in zip(rewards[::-1],values[1:][::-1],cont[::-1]):
    g=r+gamma*c*((1-lam)*v+lam*g);out.append(g)
   return out[::-1]
  r=np.array([1.,2.]);v=np.array([0.,3.,4.]);c=np.ones(2)
  for lam in (0,.2,.5,.8,1):
   explicit=(1-lam)*(1+.9*3)+lam*(1+.9*2+.9**2*4)
   self.assertAlmostEqual(backward(r,v,c,lam)[0],explicit)
  half=backward(r,v,c,.5);full=backward(r,v,c,1);terminal=backward(r,v,np.array([1.,0.]),1)
  self.assertAlmostEqual(half[0],4.87);self.assertAlmostEqual(full[0],6.04);self.assertAlmostEqual(terminal[0],2.8)
  RESULTS['lambda']=dict(half=half,full=full,terminal=terminal)
if __name__=='__main__':
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(DerivationTests))
 print(json.dumps(RESULTS,indent=2));raise SystemExit(not result.wasSuccessful())
