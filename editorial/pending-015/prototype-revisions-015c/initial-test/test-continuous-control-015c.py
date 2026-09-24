"""Independent mathematical and actual-training checks for original 015c lessons."""
import importlib.util
import json
import math
from pathlib import Path
import random
import unittest

ROOT = Path(__file__).parent


def load(name):
    path = ROOT/'program-templates-015c'/f'{name}.py'
    spec = importlib.util.spec_from_file_location(name.replace('-','_'),path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


D,T,M,S = map(load, ('ddpg','td3','maximum-entropy-rl','sac'))


def fd(f, x, i, eps=1e-6):
    a,b = x[:],x[:]
    a[i]+=eps; b[i]-=eps
    return (f(a)-f(b))/(2*eps)


class DeterministicControlTests(unittest.TestCase):
    def test_action_derivative(self):
        rng=random.Random(11)
        for _ in range(30):
            w=[rng.uniform(-1,1) for _ in range(6)]
            x,a=rng.uniform(-1,1),rng.uniform(-1,1)
            self.assertAlmostEqual(D.action_gradient(w,x,a),fd(lambda z:D.value(w,x,z[0]),[a],0),places=8)

    def test_actor_chain_rule(self):
        w=[0.3,0.2,-0.5,0.7,0.1,-0.6]; actor=[0.4,-0.2];x=0.7
        a=D.policy(actor,x);g=D.action_gradient(w,x,a)*(1-a*a)
        for i,expected in enumerate((g*x,g)):
            self.assertAlmostEqual(expected,fd(lambda z:D.value(w,x,D.policy(z,x)),actor,i),places=8)

    def test_terminal_and_external_truncation(self):
        for m in (D,T,S):
            self.assertEqual(m.bootstrap(2,10,True),2)
            self.assertEqual(m.bootstrap(2,10,True,True),2)
            self.assertEqual(m.bootstrap(2,10,False,True),11)
            self.assertEqual(m.bootstrap(2,10,False,False),11)
            self.assertEqual(m.bootstrap(2,10,False,gamma=0),2)

    def test_environment_optimal_return(self):
        for i in range(41):
            x=-1+i/20
            r,x,done=D.transition(0,x,0.5*x)
            self.assertFalse(done)
            rr,_,done=D.transition(1,x,0.5*x)
            self.assertTrue(done)
            self.assertAlmostEqual(r+0.9*rr,1.9)
        with self.assertRaises(ValueError):D.transition(0,0,1.01)
        with self.assertRaises(ValueError):D.transition(2,0,0)

    def test_double_clipping(self):
        self.assertAlmostEqual(T.smooth_action(0.95,0.8),1.0)
        self.assertAlmostEqual(T.smooth_action(-0.95,-0.8),-1.0)
        self.assertAlmostEqual(T.smooth_action(0.1,0.8),0.3)
        self.assertAlmostEqual(T.smooth_action(0.1,-0.8),-0.1)
        self.assertEqual(T.smooth_action(0.4,0.8,0),0.4)
        with self.assertRaises(ValueError):T.smooth_action(0,0,-1)

    def test_min_is_not_true_lower_bound(self):
        self.assertGreater(min(1.1,1.2),1.0)
        independent=sum(min(a,b) for a in (-0.2,0.2) for b in (-0.2,0.2))/4
        correlated=sum(min(a,a) for a in (-0.2,0.2))/2
        self.assertAlmostEqual(independent,-0.1)
        self.assertAlmostEqual(correlated,0)

    def test_persistent_delay_clock(self):
        self.assertEqual([n for n in range(11) if T.actor_due(n,3)],[3,6,9])
        for bad in (0,-1,1.5,True):
            with self.assertRaises(ValueError):T.actor_due(2,bad)
        r=T.train(0,202,3)
        self.assertEqual(r['critic_updates'],2)
        self.assertEqual(r['actor_updates'],0)
        self.assertEqual(r['actor'],[[0,0],[0,0]])
        self.assertEqual(r['target_actor'],[[0,0],[0,0]])
        r=T.train(0,203,3)
        self.assertEqual(r['actor_updates'],1)
        for a,target in zip(r['actor'],r['target_actor']):
            for w,v in zip(a,target):self.assertAlmostEqual(v,0.01*w,places=14)

    def test_ddpg_first_target_update(self):
        r=D.train(0,201)
        self.assertEqual(r['actor_updates'],1)
        for a,target in zip(r['actor'],r['target_actor']):
            for w,v in zip(a,target):self.assertAlmostEqual(v,0.01*w,places=14)


class MaximumEntropyTests(unittest.TestCase):
    def test_softmax_variational_identity(self):
        q=[-0.3,0.7,1.0];a=0.4;p=M.policy(q,a)
        self.assertAlmostEqual(sum(x*y for x,y in zip(p,q))+a*M.entropy(p),M.soft_value(q,a),places=13)
        other=[0.2,0.3,0.5]
        gap=M.soft_value(q,a)-sum(x*y for x,y in zip(other,q))-a*M.entropy(other)
        kl=sum(x*math.log(x/y) for x,y in zip(other,p))
        self.assertAlmostEqual(gap,a*kl,places=13)

    def test_log_sum_exp_bounds(self):
        rng=random.Random(14)
        for n in (1,2,5,20):
            q=[rng.uniform(-5,5) for _ in range(n)]
            for a in (1e-5,0.2,10):
                v=M.soft_value(q,a)
                self.assertGreaterEqual(v,max(q)-1e-13)
                self.assertLessEqual(v,max(q)+a*math.log(n)+1e-13)

    def test_shift_and_low_temperature(self):
        q=[1,2,3]
        self.assertAlmostEqual(M.soft_value([x+10000 for x in q],0.2)-10000,M.soft_value(q,0.2),places=10)
        for p,z in zip(M.policy(q,0.2),M.policy([x+10000 for x in q],0.2)):
            self.assertAlmostEqual(p,z,places=13)
        self.assertAlmostEqual(M.policy(q,1e-4)[2],1.0)
        self.assertEqual(M.policy([2,2],1e-4),[0.5,0.5])

    def test_value_derivative_is_policy(self):
        q=[0.3,-0.1,0.7]
        for i,p in enumerate(M.policy(q,0.3)):
            self.assertAlmostEqual(p,fd(lambda z:M.soft_value(z,0.3),q,i),places=8)

    def test_bellman_contraction(self):
        rng=random.Random(34)
        for _ in range(30):
            v=[rng.uniform(-3,3) for _ in range(2)]
            w=[rng.uniform(-3,3) for _ in range(2)]
            tv,_=M.backup(v,0.3);tw,_=M.backup(w,0.3)
            self.assertLessEqual(max(abs(a-b) for a,b in zip(tv,tw)),0.9*max(abs(a-b) for a,b in zip(v,w))+1e-12)

    def test_fixed_point_via_independent_linear_solve(self):
        for alpha in (0.01,0.1,0.5,1):
            result=M.solve(alpha);p=result['policy'];v=result['value']
            # Policy evaluation: (I-gamma P)v = expected reward + alpha H.
            r0=0.2*p[0][0]+alpha*M.entropy(p[0]);r1=0.4+alpha*M.entropy(p[1])
            a,b,c,d=1-0.9*p[0][0],-0.9*p[0][1],-0.9,1
            det=a*d-b*c
            exact=[(r0*d-b*r1)/det,(a*r1-c*r0)/det]
            for x,y in zip(v,exact):self.assertAlmostEqual(x,y,places=8)
            # Hard optimal values: always enter state 1, then return.
            hard=[0.36/(1-0.81),0.4+0.9*0.36/(1-0.81)]
            # Verify the candidate hard optimum actually prefers staying at s0:
            # .2/(1-.9)=2 exceeds .36/.19. Use this correct optimum.
            hard=[2.0,2.2]
            for x,y in zip(v,hard):
                self.assertGreaterEqual(x,y-1e-9)
                self.assertLessEqual(x-y,alpha*math.log(2)/0.1+1e-8)

    def test_entropy_and_invalid_inputs(self):
        self.assertEqual(M.entropy([1,0]),0)
        self.assertAlmostEqual(M.entropy([0.5,0.5]),math.log(2))
        for q,a in [([],1),([1],0),([1],-1),([math.inf],1),([1],math.nan)]:
            with self.assertRaises(ValueError):M.soft_value(q,a)
        for p in ([],[-0.1,1.1],[0.2,0.2],[math.nan]):
            with self.assertRaises(ValueError):M.entropy(p)
        for gamma in (-0.1,1):
            with self.assertRaises(ValueError):M.solve(1,gamma)

    def test_log_of_unbiased_estimate_is_biased(self):
        # X is 1 or 3 with equal probability: E[X]=2, E[log X]<log 2.
        self.assertLess(0.5*math.log(3),math.log(2))


class SACTests(unittest.TestCase):
    def test_squashed_density_matches_change_of_variables(self):
        actor=[0.3,0.1,-0.2,-0.6];x=0.4;eps=-0.7
        a,lp,_=S.sample(actor,x,eps,-2,4)
        z=(a-1)/3;u=math.atanh(z)
        mu=actor[0]*x+actor[1];ls=actor[2]*x+actor[3]
        independent=-0.5*((u-mu)/math.exp(ls))**2-ls-0.5*math.log(2*math.pi)-math.log(3*(1-z*z))
        self.assertAlmostEqual(lp,independent,places=12)

    def test_jacobian_and_finite_extremes(self):
        for u in (-1000,-20,-2,0,2,20,1000):
            a,lp,_=S.sample([0,u,0,-0.7],0,0)
            self.assertTrue(math.isfinite(lp))
            self.assertLessEqual(abs(a),1)
            if abs(u)<10:
                j=fd(lambda z:math.tanh(z[0]),[u],0)
                self.assertAlmostEqual(math.log(j),2*(math.log(2)-u-S.softplus(-2*u)),places=7)
        with self.assertRaises(ValueError):S.sample([0,0,0,0],0,0,1,1)

    def test_actor_pathwise_gradient(self):
        actor=[0.2,0.1,0.05,-0.5];q1=[0.7,0.1,0.5,-0.25,1,-1];q2=[1.7,0.1,0.5,-0.25,1,-1]
        for x in (-0.7,0,0.6):
            for eps in (-1.2,0,0.8):
                _,g,_=S.actor_loss_gradient(actor,q1,q2,x,eps)
                for i in range(4):
                    numerical=fd(lambda p:S.actor_loss_gradient(p,q1,q2,x,eps)[0],actor,i)
                    self.assertAlmostEqual(g[i],numerical,places=7)

    def test_std_clip_has_zero_derivative_outside(self):
        for ls in (-4,2):
            actor=[0.2,0.1,0,ls];q1=[0]*6;q2=[1]*6
            _,g,_=S.actor_loss_gradient(actor,q1,q2,0.4,0.7)
            self.assertEqual(g[2:], [0,0])
            self.assertAlmostEqual(fd(lambda p:S.actor_loss_gradient(p,q1,q2,0.4,0.7)[0],actor,3),0)

    def test_sac_uses_smaller_critic_in_actor(self):
        actor=[0.1,0.1,0,-0.5];x=0.4;eps=0.3
        q1=[2,0,1,0,0,0];q2=[-2,0,-1,0,0,0]
        loss,g,lp=S.actor_loss_gradient(actor,q1,q2,x,eps)
        a,_,_=S.sample(actor,x,eps)
        self.assertAlmostEqual(loss,0.1*lp-S.value(q2,x,a))
        for i in range(4):
            self.assertAlmostEqual(g[i],fd(lambda p:S.actor_loss_gradient(p,q1,q2,x,eps)[0],actor,i),places=7)

    def test_density_normalization_by_quadrature(self):
        # Transform density evaluated independently at midpoint action bins.
        n=20000;total=0.0;mu,sd=0.3,0.7
        for i in range(n):
            a=-1+(i+0.5)*2/n;u=math.atanh(a)
            density=math.exp(-0.5*((u-mu)/sd)**2)/(sd*math.sqrt(2*math.pi)*(1-a*a))
            total+=density*2/n
        self.assertAlmostEqual(total,1,places=6)

    def test_scale_changes_entropy_coordinate(self):
        a=[0.2,0.1,0,-0.7]
        _,lp,_=S.sample(a,0.3,0.8)
        _,scaled,_=S.sample(a,0.3,0.8,-2,4)
        self.assertAlmostEqual(scaled,lp-math.log(3),places=13)

    def test_temperature_direction_and_parameterization(self):
        la=math.log(0.2)
        self.assertGreater(S.temperature_step(la,-0.5,-0.2),la)
        self.assertLess(S.temperature_step(la,0.1,-0.2),la)
        self.assertEqual(S.temperature_step(la,-0.2,-0.2),la)
        h,t=-0.5,-0.2
        exact_gradient=math.exp(la)*(h-t)
        self.assertAlmostEqual(fd(lambda z:math.exp(z[0])*(h-t),[la],0),exact_gradient,places=9)
        self.assertNotAlmostEqual(exact_gradient,h-t)

    def test_squashed_mean_is_not_mean(self):
        rng=random.Random(5);mu=1;sd=1
        sampled=sum(math.tanh(mu+sd*rng.gauss(0,1)) for _ in range(30000))/30000
        self.assertGreater(math.tanh(mu)-sampled,0.1)


class ActualTrainingTests(unittest.TestCase):
    def test_multiple_seeds_and_all_results_retained(self):
        rows=[]
        for seed in range(8):
            d,t,s=D.train(seed),T.train(seed),S.train(seed)
            rows.append({'seed':seed,'ddpg':d,'td3':t,'sac':s})
        out=ROOT/'preflight-015c'/'all-seeds-initial.json'
        with out.open('x') as f:json.dump(rows,f,indent=2);f.write('\n')
        for row in rows:
            for name in ('ddpg','td3'):
                r=row[name]
                self.assertGreater(r['final'],1.88,(row['seed'],name))
                self.assertLessEqual(r['final'],1.9+1e-12)
            self.assertGreater(row['sac']['deterministic_final'],1.88,row['seed'])
            self.assertEqual(row['td3']['actor_updates'],2900)
            self.assertEqual(row['ddpg']['actor_updates'],5800)
            self.assertEqual(row['sac']['actor_updates'],5800)
            self.assertTrue(math.isfinite(row['sac']['stochastic_soft_return']))


if __name__=='__main__':unittest.main(verbosity=2)
