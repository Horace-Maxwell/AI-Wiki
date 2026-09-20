"""Independent exact probabilities, search invariants, optimization checks and verifier attacks."""
import itertools,math,re,unittest
from fractions import Fraction
import numpy as np
import chains as ch
import consistency as sc
import thoughtsearch as ts
import budget as bu
import process as pr
import verifiable as ve


def finite_gradient(fn,x,h=1e-6):
    out=np.zeros_like(x)
    for i in range(len(x)):
        a=x.copy();b=x.copy();a[i]+=h;b[i]-=h;out[i]=(fn(a)-fn(b))/(2*h)
    return out


class Chains(unittest.TestCase):
    def test_joint_hand_calculation(self):
        d=ch.demo();np.testing.assert_allclose(d['joint'],[[.33,.22],[.045,.405]])
    def test_marginal_mass(self):
        d=ch.demo();np.testing.assert_allclose(d['answer_marginal'],[.375,.625]);self.assertAlmostEqual(sum(d['answer_marginal']),1)
    def test_greedy_not_joint_or_marginal_mode(self):
        d=ch.demo();self.assertEqual(d['greedy_trace'],[9,18]);self.assertEqual(d['maximum_joint_trace'],[8,16]);self.assertEqual(d['modal_answer'],16)
    def test_lucky_final_does_not_validate_steps(self):
        self.assertEqual(ch.check_trace(8,18),[False,False]);d=ch.demo();self.assertAlmostEqual(d['correct_answer_mass']-d['valid_trace_mass'],.045)
    def test_local_validity_not_global(self):
        self.assertEqual(ch.check_trace(8,16),[False,True]);self.assertEqual(ch.check_trace(9,16),[True,False])
    def test_deterministic_limit(self):
        np.testing.assert_array_equal(ch.joint([1,0],[[1,0],[0,1]]),[[1,0],[0,0]])
    def test_invalid_distributions(self):
        for first,cond in [([.5,.4],[[1,0],[0,1]]),([1],[[np.nan,0]]),([1],[[2,-1]]),([1],[[.2,.2]])]:
            with self.assertRaises(ValueError):ch.joint(first,cond)


class Consistency(unittest.TestCase):
    def test_exact_enumeration_independent(self):
        p=[.4,.35,.25];n=5;expected=0
        for row in itertools.product(range(3),repeat=n):
            if sc.vote([str([18,16,20][i]) for i in row])=='18':expected+=math.prod(p[i] for i in row)
        self.assertAlmostEqual(sc.plurality_accuracy(p,n),expected,places=13)
    def test_normalization_and_first_tie(self):
        self.assertEqual(sc.vote(['18','18.0','36/2','16','16']),'18');self.assertEqual(sc.vote(['16','18']),'16');self.assertEqual(sc.vote(['18','16']),'18')
    def test_one_draw_and_symmetry(self):
        self.assertAlmostEqual(sc.plurality_accuracy([.4,.35,.25],1),.4);self.assertAlmostEqual(sc.plurality_accuracy([1/3]*3,7),1/3)
    def test_binary_majority_limit(self):
        p=.7;expected=sum(math.comb(9,k)*p**k*(1-p)**(9-k) for k in range(5,10));self.assertAlmostEqual(sc.plurality_accuracy([p,1-p,0],9),expected)
    def test_common_shock_and_wrong_mode(self):
        p=[.4,.35,.25];self.assertEqual(sc.common_shock_accuracy(p,51,1),.4);self.assertAlmostEqual(sc.common_shock_accuracy(p,9,.4),.448018768);self.assertLess(sc.plurality_accuracy([.25,.5,.25],51),.02)
    def test_seeded_sampling_matches_exact(self):
        d=sc.demo();self.assertLess(abs(d['simulated_accuracy']-sc.plurality_accuracy(d['probabilities'],9)),.015)
    def test_parser_and_parameter_boundaries(self):
        for s in ['nan','1/0','x','__import__("os")']:
            with self.assertRaises(ValueError):sc.normalized_answer(s)
        for n in [0,-1,True,1.5,101]:
            with self.assertRaises(ValueError):sc.plurality_accuracy([.4,.35,.25],n)
        with self.assertRaises(ValueError):sc.vote([])


class ThoughtSearch(unittest.TestCase):
    def test_fraction_solution(self):
        self.assertEqual(Fraction(6)/(1-Fraction(3,4)),24)
        self.assertEqual(ts.reachable([1,3,4,6])['solution'],'(6/(1-(3/4)))')
    def test_two_card_operation_set(self):
        out=ts.successors(((Fraction(1),'1'),(Fraction(3),'3')));self.assertEqual({x[0][0] for x in out},{Fraction(4),Fraction(3),Fraction(-2),Fraction(2),Fraction(1,3)})
    def test_zero_division_skipped(self):
        out=ts.successors(((Fraction(0),'0'),(Fraction(2),'2')));self.assertEqual({x[0][0] for x in out},{Fraction(0),Fraction(2),Fraction(-2)})
    def test_cards_conserved(self):
        root=tuple((Fraction(n),str(n)) for n in [1,3,4,6])
        for child in ts.successors(root):
            self.assertEqual(len(child),3);self.assertEqual(sorted(int(x) for _,s in child for x in re.findall(r'\d+',s)),[1,3,4,6])
    def test_narrow_pruning_loses_solution(self):
        d=ts.demo();self.assertFalse(d['runs'][0]['success']);self.assertFalse(d['runs'][2]['success']);self.assertTrue(d['runs'][3]['success']);self.assertGreater(d['runs'][3]['generated'],d['runs'][0]['generated'])
    def test_unsolvable_and_frontier_budget(self):
        self.assertIsNone(ts.reachable([1,1,1,1])['solution'])
        for row in ts.beam([1,3,4,6],5)['trace']:self.assertLessEqual(row['retained'],5)
    def test_invalid_width_and_cards(self):
        for cards,width in [([1],5),([1,3,4,6],0),([True,3],1),([1,3],1.5)]:
            with self.assertRaises(ValueError):ts.beam(cards,width)


class Budget(unittest.TestCase):
    def test_dp_matches_exhaustive(self):
        p=[.8,.6,.2,.05];B=12
        all_counts=[c for c in itertools.product(range(1,B),repeat=4) if sum(c)==B]
        best=max(bu.evaluate(p,c) for c in all_counts);counts,value=bu.allocate(p,B)
        self.assertEqual(sum(counts),B);self.assertAlmostEqual(value,best);self.assertAlmostEqual(value,2.683856)
    def test_uniform_and_estimation_cost(self):
        a=bu.demo()['allocations'];self.assertGreater(a[1]['expected_correct'],a[0]['expected_correct']);self.assertLess(a[2]['expected_correct'],a[0]['expected_correct']);self.assertLess(a[3]['expected_correct'],a[0]['expected_correct']);self.assertEqual(sum(a[3]['counts']),8)
    def test_independent_success_endpoints(self):
        self.assertEqual(bu.success(0,10),0);self.assertEqual(bu.success(1,10),1);self.assertEqual(bu.success(.4,0),0)
    def test_revision_markov_closed_form(self):
        p,r,d=.3,.4,.05;stationary=r/(r+d)
        for k in range(8):self.assertAlmostEqual(bu.revision_accuracy(p,r,d,k),stationary+(p-stationary)*(1-r-d)**k)
    def test_more_revision_can_hurt(self):
        self.assertLess(bu.revision_accuracy(.8,.05,.3,7),.2)
    def test_more_budget_monotonic(self):
        values=[bu.allocate([.8,.6,.2,.05],b)[1] for b in range(4,15)];self.assertTrue(np.all(np.diff(values)>0))
    def test_invalid_budget_and_probabilities(self):
        for p,b in [([.8,.2],1),([np.nan],1),([1.1],2),([],2)]:
            with self.assertRaises(ValueError):bu.allocate(p,b)
        with self.assertRaises(ValueError):bu.revision_accuracy(.5,.5,.5,-1)


class Process(unittest.TestCase):
    def test_logistic_gradient_with_regularization(self):
        x=np.array([[1.,0],[1.,1],[1.,2]]);y=np.array([1.,0,0]);w=np.array([.2,-.4])
        np.testing.assert_allclose(pr.loss_grad(w,x,y)[1],finite_gradient(lambda a:pr.loss_grad(a,x,y)[0],w),atol=2e-10)
    def test_censor_at_first_error(self):
        r=pr.inspect(2,3,2,6,10);self.assertEqual(r['labels'],[0,0]);self.assertEqual(r['mask'],[1,0]);self.assertEqual(r['outcome_label'],1)
    def test_exact_dataset_counts(self):
        px,py,ox,oy,records=pr.dataset();self.assertEqual(len(records),72);self.assertEqual(len(py),108);self.assertEqual(sum(py),54);self.assertEqual(len(oy),72)
    def test_fit_stationarity(self):
        px,py,ox,oy,_=pr.dataset()
        for x,y in [(px,py),(ox,oy)]:self.assertLess(np.linalg.norm(pr.loss_grad(pr.fit(x,y),x,y)[1]),1e-10)
    def test_lucky_final_separates_targets(self):
        r=pr.demo()['cases'];self.assertEqual(r[0]['outcome_probability'],r[1]['outcome_probability']);self.assertLess(r[1]['process_product'],.001);self.assertGreater(r[0]['process_product'],.65)
    def test_product_length_penalty(self):
        values=pr.demo()['length_product'];np.testing.assert_allclose(values,[.9,.81,.59049,.3486784401]);self.assertTrue(np.all(np.diff(values)<0))
    def test_invalid_training_inputs(self):
        with self.assertRaises(ValueError):pr.loss_grad(np.zeros(2),np.array([[1.,0]]),np.array([2.]))
        with self.assertRaises(ValueError):pr.loss_grad(np.zeros(2),np.array([[1.,0]]),np.array([1.]),float('nan'))


class Verifiable(unittest.TestCase):
    def test_exact_fraction_and_card_use(self):
        value,used=ve.evaluate('6/(1-3/4)');self.assertEqual(value,24);self.assertEqual(sorted(used.elements()),[1,3,4,6]);self.assertTrue(ve.verify('6/(1-3/4)'))
    def test_reward_shortcuts_rejected(self):
        for s in ['24','6*4','6/(1-3/4)+0']:
            self.assertTrue(ve.verify(s,strict=False));self.assertFalse(ve.verify(s))
    def test_ast_attack_surface(self):
        for s in ['__import__("os").system("echo bad")','True+23','24.0','2**3','[24][0]','6/(3-3)','-24','x','9'*121]:self.assertFalse(ve.verify(s,strict=False))
    def test_policy_gradient(self):
        z=np.array([.4,-.2,.1]);r=np.array([1.,0,0]);np.testing.assert_allclose(ve.objective_grad(z,r)[1],finite_gradient(lambda x:ve.objective_grad(x,r)[0],z),atol=1e-10)
    def test_oracle_and_actual_constraint_success(self):
        runs=ve.demo()['runs'];self.assertLess(runs[0]['valid_probability'],.34);self.assertGreater(runs[1]['valid_probability'],.97)
        for r in runs:self.assertLess(r['oracle_error'],.001)
    def test_group_relative_degenerate_case(self):
        np.testing.assert_array_equal(ve.standardized([1,0,0,1]),[1,-1,-1,1]);np.testing.assert_array_equal(ve.standardized([0,0,0]),[0,0,0])
        with self.assertRaises(ValueError):ve.standardized([np.nan])
    def test_constant_reward_has_zero_initial_gradient(self):
        _,g=ve.objective_grad(np.zeros(4),np.ones(4));np.testing.assert_allclose(g,0,atol=1e-15)


if __name__=='__main__':unittest.main()
