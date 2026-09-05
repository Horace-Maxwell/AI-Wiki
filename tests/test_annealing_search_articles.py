"""Independent transition matrices, barriers and finite-run checks for annealing."""
from itertools import product
from math import exp, inf, isclose
from pathlib import Path
import json
import unittest
from test_sample_articles import example


def proposal_matrix(n, valid_only=False):
    result=[[0.0]*n for _ in range(n)]
    for i in range(n):
        choices=[j for j in (i-1,i+1) if 0<=j<n] if valid_only else [min(n-1,max(0,i-1)),min(n-1,max(0,i+1))]
        for j in choices or [i]:result[i][j]+=1/len(choices or [i])
    return result


def transition(energies, temperature, proposal, acceptance):
    n=len(energies); result=[[0.0]*n for _ in range(n)]
    for i,j in product(range(n),repeat=2):
        if i!=j:result[i][j]=proposal[i][j]*acceptance(energies[j]-energies[i],temperature)
    for i in range(n):result[i][i]=1-sum(result[i])
    return result


class AnnealingChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.m=example('simulated-annealing')

    def test_fixed_temperature_detailed_balance_and_stationarity(self):
        accept=self.m['acceptance']
        for energies in product(range(3),repeat=3):
            for temperature in (.25,1,4):
                q=proposal_matrix(3);p=transition(energies,temperature,q,accept)
                w=[exp(-e/temperature) for e in energies]; pi=[v/sum(w) for v in w]
                for i in range(3):
                    self.assertAlmostEqual(sum(p[i]),1)
                    self.assertTrue(all(v>=0 for v in p[i]))
                    self.assertAlmostEqual(sum(pi[j]*p[j][i] for j in range(3)),pi[i])
                    for j in range(3):self.assertAlmostEqual(pi[i]*p[i][j],pi[j]*p[j][i])

    def test_boundary_degree_changes_uncorrected_stationary_distribution(self):
        energies=(0,0,0);q=proposal_matrix(3,True)
        p=transition(energies,1,q,self.m['acceptance'])
        uniform=[1/3]*3; next_uniform=[sum(uniform[i]*p[i][j] for i in range(3)) for j in range(3)]
        self.assertEqual(next_uniform,[1/6,2/3,1/6])
        weighted=[.25,.5,.25]
        self.assertEqual([sum(weighted[i]*p[i][j] for i in range(3)) for j in range(3)],weighted)
        self.assertEqual(proposal_matrix(1),[[1.]])

    def test_acceptance_numbers_scaling_and_boundaries(self):
        accept=self.m['acceptance']
        self.assertEqual(accept(-2,2),1)
        self.assertEqual(accept(0,.01),1)
        self.assertAlmostEqual(accept(2,2),.36787944117144233)
        self.assertAlmostEqual(accept(2,.5),.01831563888873418)
        self.assertEqual(accept(10000,1),0) # actual floating-point underflow
        for delta,temp in product((-.5,0,1,7),(.25,1,8)):
            self.assertAlmostEqual(accept(delta,temp),accept(60*delta,60*temp))
        for delta,temp in [(0,0),(0,-1),(inf,1),(0,inf),(True,1),(0,True)]:
            with self.assertRaises(ValueError):accept(delta,temp)

    def test_barrier_by_minimax_floyd_and_illustration_values(self):
        m=self.m;energy=m['ENERGIES'];n=len(energy)
        cost=[[inf]*n for _ in range(n)]
        for i in range(n):
            cost[i][i]=energy[i]
            for j in (i-1,i+1):
                if 0<=j<n:cost[i][j]=max(energy[i],energy[j])
        for k,i,j in product(range(n),repeat=3):cost[i][j]=min(cost[i][j],max(cost[i][k],cost[k][j]))
        depths=[]
        for i in range(n):
            lower=[j for j in range(n) if energy[j]<energy[i]]
            if lower:depths.append(min(cost[i][j] for j in lower)-energy[i])
        self.assertEqual(max(depths),7)
        self.assertEqual(min(energy),0)
        self.assertEqual([i for i,e in enumerate(energy) if e==0],[10])
        data=json.loads((Path(__file__).resolve().parents[1]/'src/data/annealing-illustration.json').read_text())
        self.assertEqual(tuple(data['energies']),energy)
        delta=energy[data['proposal']]-energy[data['start']]
        self.assertEqual(delta,1)
        self.assertEqual([round(100*m['acceptance'](delta,t),1) for t in data['temperatures']],[77.9,36.8,1.8])

    def test_every_trace_best_budget_and_empirical_counts(self):
        m=self.m;f=m['anneal'];energy=m['ENERGIES']
        counts=[]
        for rate in (.9,.98,1):
            runs=[f(energy,2,cooling=rate,seed=s) for s in range(100)]
            counts.append((sum(r['best']==10 for r in runs),sum(r['state']==10 for r in runs)))
            for result in runs:
                trace=result['trace'];self.assertEqual(len(trace),401)
                best=inf
                for k,(state,value,recorded,temp) in enumerate(trace):
                    best=min(best,energy[state]);self.assertEqual(value,energy[state]);self.assertEqual(recorded,best)
                    self.assertGreaterEqual(temp,.001)
                    if k:self.assertLessEqual(abs(state-trace[k-1][0]),1)
                self.assertEqual(energy[result['best']],best)
                self.assertEqual(result['state'],trace[-1][0])
        self.assertEqual(counts,[(5,5),(33,31),(98,15)])
        default=f(energy,2)
        self.assertEqual(default['best'],10)
        self.assertEqual(sum(b[1]>a[1] for a,b in zip(default['trace'],default['trace'][1:])),37)
        constant=f(energy,2,cooling=1,seed=0)
        self.assertEqual((constant['best'],constant['state']),(10,11))
        self.assertEqual(default,f(energy,2))

    def test_zero_budget_single_state_floor_and_input_validation(self):
        f=self.m['anneal'];energy=self.m['ENERGIES']
        self.assertEqual(f(energy,2,steps=0),{'state':2,'best':2,'trace':[(2,2.,2.,8.)]})
        self.assertEqual(f([4],0,steps=5)['best'],0)
        self.assertTrue(all(row[3]>=.01 for row in f(energy,2,steps=10,temperature=.1,cooling=.000001,minimum_temperature=.01)['trace']))
        for bad in ([],[inf],[True],['1'],[-1e308,1e308],[10**10000]):
            with self.assertRaises(ValueError):f(bad,0)
        for params in [dict(start=True),dict(start=-1),dict(start=13),dict(start=0,steps=-1),dict(start=0,steps=True),dict(start=0,seed=True),dict(start=0,temperature=0),dict(start=0,cooling=0),dict(start=0,cooling=1.1),dict(start=0,minimum_temperature=9)]:
            with self.assertRaises(ValueError):f(energy,**params)


if __name__=='__main__':unittest.main()
