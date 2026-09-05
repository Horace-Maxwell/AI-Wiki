"""Independent separator certificates, scalar derivatives and exact moment checks."""
from fractions import Fraction as F
import itertools
import math
import unittest

from test_sample_articles import example


def integrate_simpson(function,a,b,panels=2000):
    width=(b-a)/panels
    return width/3*(function(a)+function(b)+sum((4 if i%2 else 2)*function(a+i*width)
                                              for i in range(1,panels)))


class NeuralBasicsChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.perceptron=example('perceptron')
        cls.functions=example('activation-functions')

    def test_perceptron_all_boolean_separating_certificates_and_orders(self):
        fit=self.perceptron['perceptron']
        points=[(0,0),(0,1),(1,0),(1,1)]
        certified=0; checked=0
        for labels in itertools.product((-1,1),repeat=4):
            certificate=None
            # Independent strict-inequality feasibility search, not an update algorithm.
            for q in itertools.product(range(-3,4),repeat=3):
                scores=[label*(q[0]+q[1]*x+q[2]*y) for (x,y),label in zip(points,labels)]
                if min(scores)>0:
                    certificate=q,min(scores)
                    break
            if certificate is None:
                # A missing finite-search certificate alone is not a proof of infeasibility.
                self.assertIn(labels,((-1,1,1,-1),(1,-1,-1,1)))
                continue
            q,minimum=certificate
            # R^2=3 in augmented space; gamma^2=minimum^2/||q||^2.
            bound=F(3*sum(v*v for v in q),minimum*minimum)
            for order in itertools.permutations(range(4)):
                theta,updates,_,success=fit([points[i] for i in order],[labels[i] for i in order],200)
                self.assertTrue(success)
                self.assertLessEqual(updates,bound)
                self.assertTrue(all(label*(theta[0]+theta[1]*x+theta[2]*y)>0
                                    for (x,y),label in zip(points,labels)))
                checked+=1
            certified+=1
        self.assertEqual((certified,checked),(14,336))

    def test_perceptron_boundary_events_and_final_cap_check(self):
        fit=self.perceptron['perceptron'];predict=self.perceptron['predict']
        # A positive zero-score prediction is correct under the tie rule but still updates.
        self.assertEqual(predict([0,0],(1,)),1)
        theta,updates,_,success=fit([(1,)],[1],1)
        self.assertEqual(theta,[1,1]);self.assertEqual(updates,1);self.assertTrue(success)
        theta,updates,_,success=fit([(-1,),(1,)],[-1,1],1)
        self.assertEqual(theta,[0,2]);self.assertEqual(updates,2);self.assertTrue(success)
        # The bias alone separates a zero feature vector; omitting augmentation would fail.
        self.assertEqual(fit([(0,)],[-1],1),([-1,0],1,1,True))
        points=[(0,0),(0,1),(1,0),(1,1)]
        and_result=fit(points,[-1,-1,-1,1],8)
        self.assertTrue(and_result[3])
        self.assertEqual(and_result[0],[-4,3,2])

    def test_perceptron_xor_contradiction_cycle_and_input_domains(self):
        fit=self.perceptron['perceptron']
        points=[(0,0),(0,1),(1,0),(1,1)]
        self.assertEqual(fit(points,[-1,1,1,-1],20),([0,0,0],80,20,False))
        # Positive-point and negative-point augmented sums coincide exactly.
        positive=[(1,0,1),(1,1,0)];negative=[(1,0,0),(1,1,1)]
        self.assertEqual([sum(v[j] for v in positive) for j in range(3)],
                         [sum(v[j] for v in negative) for j in range(3)])
        for points,labels in (([],[]),([()],[-1]),([(1,)],[]),([(1,),(1,2)],[-1,1]),
                              ([(1.,)],[-1]),([(1,)],[0]),([(1,)],[True])):
            with self.assertRaises(ValueError):fit(points,labels)
        with self.assertRaises(ValueError):fit([(1,)],[1],0)
        theta,_,_,success=fit([(-F(1,3),),(F(2,3),)],[-1,1],20)
        self.assertTrue(success)
        self.assertLess(theta[0]-theta[1]/3,0)
        self.assertGreater(theta[0]+2*theta[1]/3,0)

    def test_activation_derivatives_by_noncorner_finite_differences(self):
        activation=self.functions['activation'];step=1e-5
        for name in ('relu','leaky','sigmoid','tanh','silu','gelu'):
            for x in (-5,-2,-1,-.3,.2,1,2,5):
                _,derivative=activation(x,name)
                numeric=(activation(x+step,name)[0]-activation(x-step,name)[0])/(2*step)
                self.assertAlmostEqual(derivative,numeric,places=8)

    def test_gelu_against_gaussian_integrals_and_named_approximation(self):
        activation=self.functions['activation']
        density=lambda t:math.exp(-t*t/2)/math.sqrt(2*math.pi)
        for x in (-4,-2,-1,0,1,2,4):
            cdf=.5+integrate_simpson(density,0,x)
            self.assertAlmostEqual(activation(x,'gelu')[0],x*cdf,places=12)
        differences=[]
        for i in range(-2000,2001):
            x=i/200
            approximate=.5*x*(1+math.tanh(math.sqrt(2/math.pi)*(x+.044715*x**3)))
            differences.append(abs(activation(x,'gelu')[0]-approximate))
        # A finite grid check, not a proof of a uniform error bound on all real x.
        self.assertGreater(max(differences),.00047)
        self.assertLess(max(differences),.00048)
        self.assertNotAlmostEqual(activation(1,'gelu')[0],activation(1,'silu')[0],places=3)

    def test_corner_conventions_and_constructed_xor_representation(self):
        activation=self.functions['activation'];step=1e-6
        self.assertEqual(activation(0,'relu'),(0,0))
        self.assertEqual(activation(0,'leaky'),(0,.1))
        self.assertEqual((activation(0,'relu')[0]-activation(-step,'relu')[0])/step,0)
        self.assertEqual((activation(step,'relu')[0]-activation(0,'relu')[0])/step,1)
        symmetric=(activation(step,'relu')[0]-activation(-step,'relu')[0])/(2*step)
        self.assertEqual(symmetric,.5)
        # A component backward convention need not equal the derivative after cancellation.
        identity=lambda x:activation(x,'relu')[0]-activation(-x,'relu')[0]
        self.assertEqual((identity(step)-identity(-step))/(2*step),1)
        self.assertEqual(activation(0,'relu')[1]+activation(0,'relu')[1],0)
        for x1,x2 in itertools.product((0,1),repeat=2):
            h1=activation(x1+x2,'relu')[0];h2=activation(x1+x2-1,'relu')[0]
            self.assertEqual(h1-2*h2,x1^x2)

    def test_saturation_nonmonotonicity_and_extreme_input_ranges(self):
        activation=self.functions['activation']
        for name in ('relu','leaky','sigmoid','tanh','silu','gelu'):
            for x in (-1000,1000):self.assertTrue(all(map(math.isfinite,activation(x,name))))
        self.assertGreater(activation(40,'sigmoid')[1],0)
        self.assertGreater(activation(40,'tanh')[1],0)
        for name in ('gelu','silu'):self.assertLess(activation(-2,name)[1],0)
        self.assertGreater(activation(1,'gelu')[1],1)
        self.assertGreater(activation(2,'silu')[1],1)
        x=0.;chain=1.
        for depth in range(1,13):
            x,slope=activation(x,'sigmoid');chain*=slope
            self.assertLessEqual(chain,4.**(-depth))
        for x in (math.inf,-math.inf,math.nan):
            with self.assertRaises(ValueError):activation(x,'gelu')
        with self.assertRaises(ValueError):activation(0,'missing')
        for alpha in (0,1,-1,math.nan):
            with self.assertRaises(ValueError):activation(0,'leaky',alpha)

    def test_exact_rectifier_second_moment_and_variance(self):
        values=[-3,-2,-1,1,2,3]
        second=sum(F(v*v,6) for v in values)
        for alpha in (F(0),F(1,10),F(1,2)):
            transformed=[v if v>0 else alpha*v for v in values]
            mean=sum(transformed)/6
            moment=sum(v*v for v in transformed)/6
            self.assertEqual(moment,(1+alpha*alpha)*second/2)
            if alpha==0:
                self.assertEqual(mean,1);self.assertEqual(moment,F(7,3))
                self.assertEqual(moment-mean*mean,F(4,3))

    def test_initial_weight_moments_by_independent_joint_enumeration(self):
        # Two inputs: explicit independent weight distributions realize the claimed variances.
        values=[F(v) for v in (-3,-2,-1,1,2,3)]
        for alpha,weight_distribution in ((F(0),[(-1,F(1,2)),(1,F(1,2))]),
                                          (F(1,2),[(-1,F(2,5)),(0,F(1,5)),(1,F(2,5))])):
            moment=F(0);mean=F(0);mass=F(0)
            for a,b in itertools.product(values,repeat=2):
                h1=a if a>0 else alpha*a;h2=b if b>0 else alpha*b
                for (w1,p1),(w2,p2) in itertools.product(weight_distribution,repeat=2):
                    probability=p1*p2/36
                    output=w1*h1+w2*h2
                    mean+=probability*output;moment+=probability*output*output;mass+=probability
            self.assertEqual(mass,1);self.assertEqual(mean,0)
            self.assertEqual(moment,F(14,3))
            weight_variance=sum(p*w*w for w,p in weight_distribution)
            self.assertEqual(weight_variance,1/(1+alpha*alpha))


if __name__=='__main__':
    unittest.main()
