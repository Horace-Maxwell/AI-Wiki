"""Exact game-state and fixed-tree audits for the evaluation-function chapter."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from pathlib import Path
import random
import re
import unittest


def article_example():
    draft = Path(__file__).parent/'en.mdx'
    if draft.exists():
        namespace = {}
        with redirect_stdout(StringIO()):
            exec(re.search(r'```python\n([\s\S]*?)```', draft.read_text())[1], namespace)
        return namespace
    from test_sample_articles import example
    return example('game-evaluation-functions')


def win_for_mover(n):
    # Independent Boolean reachability, with no utility signs or minimax calls.
    winning = [False]
    for pile in range(1,n+1):
        winning.append(any(not winning[pile-take] for take in (1,2) if take <= pile))
    return winning


def all_frontier(n, turn, depth):
    # Enumerate action strings directly, including terminal early exits.
    frontier = set()
    for sequence in product((1,2), repeat=depth):
        pile, player = n, turn
        for take in sequence:
            if pile == 0: break
            if take > pile: break
            pile, player = pile-take, -player
        else:
            frontier.add((pile,player))
        if pile == 0: frontier.add((pile,player))
    if depth == 0: frontier.add((n,turn))
    return frontier


class GameEvaluationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = article_example()

    def test_exact_table_against_independent_winning_reachability_and_residue(self):
        exact = self.ns['exact_values'](60)
        wins = win_for_mover(60)
        for n in range(61):
            self.assertEqual(wins[n], n % 3 != 0)
            for turn in (-1,1):
                self.assertEqual(exact[n,turn], turn*(1 if wins[n] else -1))
        # Fully expanded searches query no heuristic, even at zero-depth terminals.
        def forbidden(*_): raise AssertionError('heuristic queried at terminal')
        for n in range(13):
            for turn in (-1,1):
                self.assertEqual(self.ns['limited_value'](n,turn,n,forbidden),exact[n,turn])
        self.assertEqual(self.ns['limited_value'](0,1,0,forbidden),-1)

    def test_features_perspectives_clipping_and_terminal_precedence(self):
        run = self.ns['make_evaluator']
        for weights in product((Fraction(-3), Fraction(0), Fraction(1,2), Fraction(4)),repeat=2):
            evaluate = run(*weights)
            for n in range(30):
                self.assertEqual(evaluate(n,1),-evaluate(n,-1))
                self.assertLessEqual(abs(evaluate(n,1)),1)
                if n:
                    expected=max(-1,min(1,weights[0]*(1 if n%2 else -1)+weights[1]/(n+1)))
                    self.assertEqual(evaluate(n,1),expected)
                else:
                    self.assertEqual(evaluate(n,1),-1)
        self.assertEqual(run()(3,1),Fraction(9,16))
        self.assertEqual(run()(2,-1),Fraction(5,12))
        self.assertEqual(run()(15,1)-(-1),Fraction(97,64))

    def test_executed_horizon_scores_and_deeper_search_counterexample(self):
        choose, evaluate = self.ns['choose'], self.ns['evaluate']
        rows=[(1,2,{1:Fraction(-9,16),2:Fraction(5,12)}),
              (2,1,{1:Fraction(-5,12),2:Fraction(-1)}),
              (3,1,{1:Fraction(1),2:Fraction(-1)})]
        for depth,move,scores in rows:
            self.assertEqual(choose(4,1,depth,evaluate),(move,scores))
            mirrored,mirrored_scores=choose(4,-1,depth,evaluate)
            self.assertEqual(mirrored,move)
            self.assertEqual(mirrored_scores,{a:-v for a,v in scores.items()})
        exact=self.ns['exact_values'](8)
        move2=choose(8,1,2,evaluate)[0]
        move3=choose(8,1,3,evaluate)[0]
        self.assertEqual((move2,move3),(2,1))
        self.assertEqual((exact[8-move2,-1],exact[8-move3,-1]),(1,-1))

    def test_uniform_error_does_not_amplify_on_fixed_frontiers(self):
        rng=random.Random(8092605)
        exact=self.ns['exact_values'](16)
        for epsilon in (Fraction(0),Fraction(1,4),Fraction(3,4)):
            noise={(n,t):epsilon*Fraction(rng.randint(-8,8),8) for n in range(1,17) for t in(-1,1)}
            evaluate=lambda n,t:exact[n,t]+noise[n,t]
            for n in range(1,17):
                for turn in (-1,1):
                    for depth in range(5):
                        value=self.ns['limited_value'](n,turn,depth,evaluate)
                        frontier=all_frontier(n,turn,depth)
                        local_error=max((abs(evaluate(m,t)-exact[m,t]) for m,t in frontier if m),default=Fraction(0))
                        self.assertLessEqual(abs(value-exact[n,turn]),local_error)
                        self.assertLessEqual(local_error,epsilon)
                        if depth:
                            action,scores=self.ns['choose'](n,turn,depth,evaluate)
                            self.assertTrue(all(abs(v-exact[n-a,-turn])<=epsilon for a,v in scores.items()))
                            # True winning-versus-losing gap is2; epsilon<1 preserves it.
                            self.assertEqual(exact[n-action,-turn],exact[n,turn])

    def test_gap_strictness_and_scaling_all_leaves(self):
        # At the2epsilon boundary, an allowed tie can select a worse action.
        epsilon=Fraction(1,2)
        truth={'a':Fraction(0),'b':Fraction(1)}
        estimates={'a':Fraction(1,2),'b':Fraction(1,2)}
        picked=min(estimates,key=lambda a:(-estimates[a],a))
        self.assertEqual(picked,'a')
        self.assertTrue(all(abs(truth[a]-estimates[a])<=epsilon for a in truth))
        # Max/min commute with a common positive affine transform on every leaf.
        values=[Fraction(v,3) for v in range(-7,8)]
        for leaf in product(values[::4],repeat=4):
            baseline=max(min(leaf[0:2]),min(leaf[2:4]))
            for scale,offset in [(Fraction(2),Fraction(3)),(Fraction(1,5),Fraction(-4))]:
                changed=[scale*v+offset for v in leaf]
                self.assertEqual(max(min(changed[:2]),min(changed[2:])),scale*baseline+offset)
        # Scaling only a horizon heuristic can outrank a certain terminal win.
        choose=self.ns['choose']
        self.assertEqual(choose(2,1,1,lambda *_:Fraction(3,4))[0],2)
        self.assertEqual(choose(2,1,1,lambda *_:Fraction(3,2))[0],1)

    def test_reported_evaluation_slice_and_finite_scope(self):
        evaluate=self.ns['evaluate']; audit=self.ns['audit']
        for depth,blunders,regret in [(1,4,Fraction(2,3)),(2,4,Fraction(2,3)),(3,4,Fraction(2,3)),(18,0,Fraction(0))]:
            result=audit(range(13,19),depth,evaluate)
            self.assertEqual(result,{'states':12,'mean_abs_error':Fraction(38846497,39070080),
                                     'max_abs_error':Fraction(97,64),'blunders':blunders,'mean_regret':regret})
        self.assertEqual(self.ns['choose'](0,1,1,evaluate),(None,{}))
        self.assertEqual(self.ns['choose'](3,1,1,lambda *_:Fraction(0))[0],1)

    def test_invalid_inputs(self):
        ns=self.ns; evaluate=ns['evaluate']
        for pile,turn in [(-1,1),(True,1),(2.,1),(1,0),(1,True),(1,1.)]:
            with self.assertRaises(ValueError):ns['limited_value'](pile,turn,2,evaluate)
        for depth in [-1,False,2.5]:
            with self.assertRaises(ValueError):ns['limited_value'](2,1,depth,evaluate)
        for depth in [0,-1,True,1.5]:
            with self.assertRaises(ValueError):ns['choose'](2,1,depth,evaluate)
        for weights in [(True,0),(0.,1),(float('nan'),0)]:
            with self.assertRaises(ValueError):ns['make_evaluator'](*weights)
        for output in [True,0.,None]:
            with self.assertRaises(ValueError):ns['limited_value'](2,1,0,lambda *_:output)
            with self.assertRaises(ValueError):ns['audit']([2],2,lambda *_:output)
        for piles in [[],[0],[True],[1,1],[2.]]:
            with self.assertRaises(ValueError):ns['audit'](piles,1,evaluate)

    def test_bilingual_equations_program_and_anchors(self):
        draft=Path(__file__).parent/'en.mdx'
        paths=([draft,draft.with_name('zh.mdx')] if draft.exists() else
               [Path(__file__).resolve().parents[1]/f'src/content/articles/{lang}/game-evaluation-functions.mdx' for lang in ('en','zh')])
        en,zh=[p.read_text() for p in paths]
        for pattern in [r'\$\$([\s\S]*?)\$\$',r'```python\n([\s\S]*?)```']:
            self.assertEqual(re.findall(pattern,en),re.findall(pattern,zh))
        for body in(en,zh):
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',body),['intuition','theory','implementation','limitations','exercises','research'])


if __name__=='__main__':
    unittest.main()
