"""Independent calculations and real sampling tests; works on MDX-extracted programs."""
import importlib.util
import json
import math
import os
from pathlib import Path
import random
import unittest
from collections import deque, Counter

ROOT = Path(__file__).parent

def load(topic):
    spec = importlib.util.spec_from_file_location(topic, ROOT/'program-templates-015d'/f'{topic}.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

M, D = load('model-based-rl'), load('dyna')

class ModelTests(unittest.TestCase):
    def test_exact_solution(self):
        result = M.plan(M.TRUE_MODEL)
        self.assertEqual(result['policy'], [1, 1, 0])
        self.assertAlmostEqual(result['values'][0], 79/91, places=9)
        self.assertEqual(result['values'][1:], [1, 0])
        self.assertLessEqual(abs(result['values'][0]-79/91), result['value_error_bound'])

    def test_all_policies_linear_solve(self):
        for a in (0, 1):
            for b in (0, 1):
                policy = [a, b, 0]; values = M.evaluate_two_state(policy)
                q = M.backup(M.TRUE_MODEL, values, M.GAMMA)
                for s in range(3): self.assertAlmostEqual(values[s], q[s][policy[s]])
                self.assertLessEqual(values[0], 79/91 + 1e-12)

    def test_zero_discount(self):
        r = M.plan(M.TRUE_MODEL, gamma=0)
        self.assertEqual(r['policy'], [0, 1, 0]); self.assertEqual(r['values'], [.05, 1, 0])

    def test_invalid_models(self):
        for model in ([], [[]], [[(1, [-1])]], [[(float('nan'), [1])]], [[(1, [.5])]]):
            with self.assertRaises(ValueError): M.plan(model)
        for gamma in (-.1, 1, float('nan')):
            with self.assertRaises(ValueError): M.plan(M.TRUE_MODEL, gamma)
        for n in (0, -1, .5):
            with self.assertRaises(ValueError): M.fit_model(n, 0)

    def test_iteration_budget_and_tolerance(self):
        with self.assertRaises(RuntimeError): M.plan(M.TRUE_MODEL, max_iterations=1)
        for tol in (0, -1, float('nan'), float('inf')):
            with self.assertRaises(ValueError): M.plan(M.TRUE_MODEL, tolerance=tol)

    def test_counts_and_rewards(self):
        for n in (1, 10, 100):
            model, counts = M.fit_model(n, 1)
            for s in range(2):
                for a in range(2):
                    self.assertEqual(sum(counts[s][a]), n)
                    self.assertEqual(model[s][a][1], [c/n for c in counts[s][a]])
                    self.assertAlmostEqual(model[s][a][0], M.TRUE_MODEL[s][a][0])
            self.assertEqual(model[2], M.TRUE_MODEL[2])

    def test_repeatability(self):
        self.assertEqual(M.fit_model(10, 4), M.fit_model(10, 4))
        self.assertNotEqual(M.fit_model(10, 4), M.fit_model(10, 5))

    def test_fixed_policy_perturbation_bound(self):
        gamma = .99; true = 1/(1-gamma*.99); estimated = 1/(1-gamma)
        direct = sum((gamma*.99)**i for i in range(20000))
        self.assertAlmostEqual(true, direct)
        self.assertAlmostEqual(estimated-true, 9900/199)
        bound = gamma*.02/(1-gamma)**2
        self.assertLess(estimated-true, bound); self.assertAlmostEqual(bound, 198)

    def test_uncovered_action_counterexample(self):
        true = [.5, 0]; model = [.5, 1]; observed = [(0, .5)]*20
        self.assertEqual(sum((model[a]-r)**2 for a,r in observed), 0)
        selected = max(range(2), key=model.__getitem__)
        self.assertEqual(true[selected], 0); self.assertEqual(max(true)-true[selected], .5)

    def test_all_model_seeds(self):
        report = M.experiment(); RESULTS['model'] = report
        self.assertEqual(len(report['rows']), 24)
        for row in report['rows']:
            self.assertEqual(row['real_queries'], 4*row['n'])
            self.assertGreaterEqual(row['regret'], -1e-10)
            self.assertLessEqual(row['planning_residual'], 1e-11)
        self.assertTrue(any(r['regret'] > .1 for r in report['rows'] if r['n'] == 2))
        self.assertTrue(all(abs(r['regret']) < 1e-10 for r in report['rows'] if r['n'] == 100))

class DynaTests(unittest.TestCase):
    def test_maze_shortest_path_independently(self):
        queue=deque([(D.START,0)]); seen={D.START}; answer=None
        while queue:
            (x,y),distance=queue.popleft()
            if (x,y)==D.GOAL: answer=distance; break
            for dx,dy in ((0,1),(1,0),(0,-1),(-1,0)):
                p=(x+dx,y+dy)
                if 0<=p[0]<5 and 0<=p[1]<4 and p not in D.WALLS and p not in seen:
                    seen.add(p); queue.append((p,distance+1))
        self.assertEqual(answer,10)

    def test_environment_and_absorption(self):
        self.assertEqual(D.transition((1,0),0),(0,(1,0),False))
        self.assertEqual(D.transition((0,0),2),(0,(0,0),False))
        self.assertEqual(D.transition((4,1),3),(1,D.GOAL,True))
        self.assertEqual(D.transition(D.GOAL,0),(0,D.GOAL,True))

    def test_terminal_ignores_corrupt_goal(self):
        q={D.GOAL:[99]*4}
        target=D.update(q,(4,1),3,1,D.GOAL,True)
        self.assertEqual(target,1); self.assertEqual(q[(4,1)][3],.5)

    def test_external_reset_is_not_terminal(self):
        q={(0,1):[2]*4}; D.update(q,D.START,1,0,(0,1),False)
        self.assertAlmostEqual(q[D.START][1],.95)

    def test_reverse_model_propagation(self):
        q={3:[99]*4}
        for s in range(3): D.update(q,s,0,int(s==2),s+1,s==2,alpha=1,gamma=.9)
        self.assertEqual([q[s][0] for s in range(3)],[0,0,1])
        for s in (1,0): D.update(q,s,0,0,s+1,False,alpha=1,gamma=.9)
        for v,w in zip([q[s][0] for s in range(3)],[.81,.9,1]): self.assertAlmostEqual(v,w)

    def test_hierarchical_sampling_distribution(self):
        model={0:{0:(0,0,False),1:(0,0,False)},1:{0:(0,0,False)}}
        rng=random.Random(19); counts=Counter(D.simulated_pair(model,rng)[:2] for _ in range(40000))
        for pair,p in [((0,0),.25),((0,1),.25),((1,0),.5)]:
            self.assertLess(abs(counts[pair]/40000-p),.012)

    def test_rng_stream_independence(self):
        e1,e2=random.Random(5),random.Random(5); p=random.Random(1000008)
        model={0:{0:(0,0,False)}}
        for _ in range(100): D.simulated_pair(model,p)
        self.assertEqual([e1.random() for _ in range(20)],[e2.random() for _ in range(20)])

    def test_changed_wall_and_last_observation(self):
        state=(1,0); old=D.transition(state,0)
        model={state:{0:old}}
        new=D.transition(state,0,walls=D.WALLS-{(2,0)})
        self.assertEqual(model[state][0][1],state); self.assertNotEqual(old,new)
        # Model samples cannot reveal the opening; a real observation overwrites it.
        self.assertEqual(D.simulated_pair(model,random.Random(1))[2],old)
        model[state][0]=new; self.assertEqual(model[state][0][1],(2,0))

    def test_zero_budget_and_bad_parameters(self):
        r=D.train(5,0,real_budget=0)
        self.assertEqual(r['model_backups'],0); self.assertEqual(r['successes'],0)
        for kwargs in ({'planning_steps':-1},{'planning_steps':.5},{'real_budget':-1},{'epsilon':1.1},{'episode_limit':0}):
            params=dict(planning_steps=0,seed=0); params.update(kwargs)
            with self.assertRaises(ValueError): D.train(**params)

    def test_training_repeatability(self):
        self.assertEqual(D.train(5,2,500),D.train(5,2,500))

    def test_all_training_seeds_and_budgets(self):
        results=D.experiment(); RESULTS['dyna']=results
        self.assertEqual(len(results),24)
        for r in results:
            self.assertEqual(r['real_steps'],3000)
            self.assertEqual(r['model_backups'],3000*r['planning_steps'])
            self.assertEqual(r['final_route']['steps'],10)
            route=r['final_route']['route']
            self.assertEqual(route[0],D.START); self.assertEqual(route[-1],D.GOAL)
            self.assertTrue(all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip(route,route[1:])))
        for seed in range(8):
            rows=[r for r in results if r['seed']==seed]
            self.assertEqual(len({r['first_success_step'] for r in rows}),1)
        # No assertion that every increase in planning improves every seed.

RESULTS={}
if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromModule(__import__(__name__))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    output=Path(os.environ['AIWIKI_015D_SEED_REPORT'])
    with output.open('x') as f: json.dump(RESULTS,f,indent=2); f.write('\n')
    raise SystemExit(not result.wasSuccessful())
