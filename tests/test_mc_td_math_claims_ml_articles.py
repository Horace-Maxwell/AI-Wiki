"""Independent arithmetic for newly derived manuscript claims; not a convergence proof."""
import itertools
import unittest
from fractions import Fraction as F

P=((F(0),F(1),F(0)),(F(2,5),F(2,5),F(1,5)),(F(0),F(0),F(1)))
REWARD=(F(0),F(8,5),F(0));G=F(9,10);EXACT=(F(360,79),F(400,79),F(0))


class ManuscriptMath(unittest.TestCase):
    def test_unbiased_td_can_have_greater_variance(self):
        targets=[G*100,G*(-100)];mean=sum(targets)/2
        variance=sum((x-mean)**2 for x in targets)/2
        self.assertEqual(mean,0);self.assertEqual(variance,8100)
        self.assertEqual(sum((F(0)-0)**2 for _ in targets)/2,0)

    def test_fixed_table_conditional_bias_identity(self):
        for w in [(F(0),F(0),F(0)),(F(1),F(2),F(0)),(F(-9),F(8),F(0))]:
            for s in (0,1):
                target_mean=REWARD[s]+G*sum(P[s][j]*w[j] for j in range(3))
                propagated=G*sum(P[s][j]*(w[j]-EXACT[j]) for j in range(3))
                self.assertEqual(target_mean-EXACT[s],propagated)

    def test_n_step_bound_by_exhaustive_paths(self):
        # Enumerate every length-n path, including zero-reward terminal self-loops.
        # No sample averages or learner implementation are used as an oracle.
        for n in range(1,7):
            for start in (0,1):
                for w in [(F(1),F(2),F(0)),(F(-4),F(9),F(0))]:
                    expected=F(0);propagated=F(0);mass=F(0)
                    for future in itertools.product(range(3),repeat=n):
                        states=(start,)+future;prob=F(1)
                        for a,b in zip(states,states[1:]):prob*=P[a][b]
                        if not prob:continue
                        ret=sum(G**k*REWARD[states[k]] for k in range(n))+G**n*w[states[-1]]
                        expected+=prob*ret;propagated+=prob*G**n*(w[states[-1]]-EXACT[states[-1]]);mass+=prob
                    self.assertEqual(mass,1);self.assertEqual(expected-EXACT[start],propagated)
                    self.assertLessEqual(abs(expected-EXACT[start]),G**n*max(abs(a-b) for a,b in zip(w,EXACT)))


if __name__=='__main__':unittest.main()
