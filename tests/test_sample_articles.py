"""Independent numerical checks for the original sample articles' teaching code."""
import contextlib
from fractions import Fraction
import io
import itertools
import math
from pathlib import Path
import random
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

def example(topic):
    text = (ROOT/f'src/content/articles/en/{topic}.mdx').read_text()
    namespace = {}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(re.search(r'```python\n([\s\S]*?)```', text)[1], namespace)
    return namespace

class SampleArticleChecks(unittest.TestCase):
    def test_astar_against_exhaustive_simple_paths(self):
        search = example('a-star')['astar']
        rng = random.Random(260905)
        for _ in range(100):
            n = 6
            graph = {i: [(j, rng.randrange(6)) for j in range(n)
                         if j != i and rng.random() < .35] for i in range(n)}
            def distances(start):
                costs = []
                def walk(node, seen, cost):
                    if node == n-1:
                        costs.append(cost)
                        return
                    for target, weight in graph[node]:
                        if target not in seen:
                            walk(target, seen | {target}, cost+weight)
                walk(start, {start}, 0)
                return min(costs, default=math.inf)
            exact = [distances(i) for i in range(n)]
            h = [rng.randrange(int(d)+1) if math.isfinite(d) else 0 for d in exact]
            result = search(graph, 0, n-1, h.__getitem__)
            if math.isinf(exact[0]):
                self.assertIsNone(result)
            else:
                self.assertEqual(result[0], exact[0])
                self.assertEqual(result[1][0], 0)
                self.assertEqual(result[1][-1], n-1)
                self.assertEqual(sum(dict(graph[a])[b] for a,b in zip(result[1], result[1][1:])), result[0])

    def test_bayes_rational_joint_counts(self):
        ns = example('bayes-theorem')
        posterior = ns['posterior_alarm']
        for prior, sensitivity, false_positive in itertools.product(range(11), repeat=3):
            p,s,f = (Fraction(v,10) for v in (prior,sensitivity,false_positive))
            evidence = p*s+(1-p)*f
            if evidence:
                self.assertAlmostEqual(posterior(float(p),float(s),float(f)), float(p*s/evidence), places=12)

    def test_tree_all_small_multiclass_labelings(self):
        split = example('decision-trees')['best_split']
        def impurity(labels):
            return 1-sum(Fraction(labels.count(c),len(labels))**2 for c in set(labels))
        for labels in itertools.product(range(3), repeat=5):
            gains = [impurity(labels)-Fraction(i,5)*impurity(labels[:i])
                     -Fraction(5-i,5)*impurity(labels[i:]) for i in range(1,5)]
            threshold, gain = split(list(range(5)), list(labels))
            self.assertAlmostEqual(gain, float(max(gains)), places=12)
            i = sum(x <= threshold for x in range(5))
            self.assertAlmostEqual(gain, float(gains[i-1]), places=12)

    def test_affine_and_shared_path_gradients(self):
        ns = example('backpropagation')
        for w,x,y in ((-.8,1.3,-.2),(0.,0.,1.),(.7,-1.2,.3)):
            p = math.tanh(w*x)
            expected = (p-y)*(1-p*p)*x
            eps = 1e-5
            numeric = (ns['loss'](w+eps,x,y)-ns['loss'](w-eps,x,y))/(2*eps)
            self.assertAlmostEqual(expected,numeric,places=8)
            shared = lambda a: (a*x)**2+3*a*x
            self.assertAlmostEqual((2*w*x+3)*x,(shared(w+eps)-shared(w-eps))/(2*eps),places=8)
        # Column-vector convention: finite-difference every entry of W, b and h.
        w=[[.2,-.7,.9],[.3,.4,-.1]]; h=[.8,-.2,.5]; b=[.1,-.3]; target=[.6,-.4]
        def loss():
            z=[sum(a*v for a,v in zip(row,h))+bias for row,bias in zip(w,b)]
            return sum((a-t)**2/2 for a,t in zip(z,target))
        g=[sum(a*v for a,v in zip(row,h))+bias-t for row,bias,t in zip(w,b,target)]
        expected=[(row,j,g[i]*h[j]) for i,row in enumerate(w) for j in range(3)]
        expected += [(b,i,g[i]) for i in range(2)]
        expected += [(h,j,sum(w[i][j]*g[i] for i in range(2))) for j in range(3)]
        for array,j,gradient in expected:
            old=array[j];array[j]=old+1e-5;plus=loss();array[j]=old-1e-5;minus=loss();array[j]=old
            self.assertAlmostEqual(gradient,(plus-minus)/2e-5,places=8)

    def test_convolution_shapes_by_enumerating_valid_starts(self):
        ns=example('convolution')
        for length,kernel,pad,stride,dilation in itertools.product(range(1,7),range(1,5),range(3),range(1,4),range(1,4)):
            starts=[i for i in range(0,length+2*pad,stride) if i+dilation*(kernel-1)<length+2*pad]
            if starts:
                self.assertEqual(ns['output_size'](length,kernel,pad,stride,dilation),len(starts))
            else:
                with self.assertRaises(ValueError): ns['output_size'](length,kernel,pad,stride,dilation)
        x=[[1,2,0,3],[-1,4,2,1],[2,0,1,-2]]; k=[[2,1],[0,-1]]
        self.assertEqual(ns['correlate2d'](x,k),[[0,2,2],[2,9,7]])

    def test_attention_permutation_and_independent_softmax(self):
        attention=example('transformer')['attention']
        x=[[1.,0.],[0.,1.],[1.,1.]]; order=[2,0,1]
        out,weights=attention(x,x,x)
        permuted,_=attention([x[i] for i in order],[x[i] for i in order],[x[i] for i in order])
        for i,row in enumerate(permuted):
            for a,b in zip(row,out[order[i]]): self.assertAlmostEqual(a,b,places=12)
        q=[[.2,-.1],[.5,.4]];k=[[1.,0.],[-.5,.3],[.1,.7]];v=[[1.,3.],[2.,-.2],[.4,.5]]
        out,_=attention(q,k,v)
        for qi,row in zip(q,out):
            e=[math.exp(sum(a*b for a,b in zip(qi,ki))/math.sqrt(2)) for ki in k]
            for c in range(2): self.assertAlmostEqual(row[c],sum(ej*vj[c] for ej,vj in zip(e,v))/sum(e),places=12)

    def test_q_learning_known_deterministic_mdp(self):
        update=example('q-learning')['update']; q={0:[0.]}
        # Constant step size is checked on this deterministic contraction only.
        for _ in range(600): update(q,0,0,1.,0,False,alpha=.5,gamma=.9)
        self.assertAlmostEqual(q[0][0],10.,places=10)
        q={0:[8.]}
        self.assertEqual(update(q,0,0,-2.,None,True,alpha=.25),5.5)

    def test_diffusion_moments_and_inversion_boundaries(self):
        ns=example('diffusion-models'); variance=0.; product=1.
        for beta in [.1,.2,.3,.4]:
            variance=(1-beta)*variance+beta; product*=1-beta
            self.assertAlmostEqual(variance,1-product,places=14)
        x=[1.,-2.];noise=[-.3,.4]
        xt=ns['noising'](x,noise,.7)
        estimate=ns['clean_estimate'](xt,noise,.7)
        for a,b in zip(x,estimate): self.assertAlmostEqual(a,b,places=12)
        # An incorrect predicted noise has the analytically expected amplified error.
        wrong=ns['clean_estimate'](xt,[e+.1 for e in noise],.7)
        for a,b in zip(x,wrong): self.assertAlmostEqual(b-a,-.1*math.sqrt(.3/.7),places=12)
        with self.assertRaises(ValueError): ns['clean_estimate'](x,noise,0)

    def test_metrics_all_four_sample_binary_outcomes(self):
        metrics=example('model-evaluation')['binary_metrics']
        for truth,pred in itertools.product(itertools.product([0,1],repeat=4),repeat=2):
            result=metrics(list(truth),list(pred)); pairs=list(zip(truth,pred))
            self.assertEqual(result['tp'],pairs.count((1,1)))
            self.assertEqual(result['fp'],pairs.count((0,1)))
            self.assertEqual(result['fn'],pairs.count((1,0)))
            self.assertEqual(result['tn'],pairs.count((0,0)))
            denom=sum(truth)+sum(pred)
            self.assertAlmostEqual(result['f1'],2*pairs.count((1,1))/denom if denom else 0)

if __name__ == '__main__': unittest.main()
