from pathlib import Path
from fractions import Fraction as F
from itertools import product
from decimal import Decimal as D,localcontext
import contextlib,copy,io,math,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'online-learning.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def prefix_oracle(rows,K,q):
    # Recompute posterior odds from complete prefix column sums; no recursive weights.
    beta=F(q-1,q);history=[]
    for t,row in enumerate(rows):
        counts=tuple(sum(previous[i] for previous in rows[:t]) for i in range(K))
        odds=tuple(beta**loss for loss in counts)
        probabilities=tuple(w/sum(odds) for w in odds)
        loss=sum(p*x for p,x in zip(probabilities,row))
        history.append((probabilities,loss))
    totals=tuple(sum(row[i] for row in rows) for i in range(K))
    cumulative=sum((loss for probabilities,loss in history),F())
    return {'history':tuple(history),'loss':cumulative,'expert_losses':totals,
            'best_experts':tuple(i for i,x in enumerate(totals) if x==min(totals)),
            'regret':cumulative-min(totals)}


class OnlineLearningTests(unittest.TestCase):
    def test_small_sequences_against_prefix_powers(self):
        for K,max_T in ((2,4),(3,2)):
            losses=tuple(product((0,1),repeat=K))
            for T in range(max_T+1):
                for rows in product(losses,repeat=T):
                    for q in (2,5):
                        self.assertEqual(N['hedge'](rows,K,q),prefix_oracle(rows,K,q))

    def test_predictions_precede_current_and_future_feedback(self):
        a=N['hedge'](((0,1),(1,0),(1,1)),2)
        b=N['hedge'](((0,1),(0,1),(0,0)),2)
        self.assertEqual(a['history'][0][0],(F(1,2),)*2)
        self.assertEqual(a['history'][1][0],b['history'][1][0])
        self.assertEqual(a['history'][1][0],(F(2,3),F(1,3)))
        self.assertNotEqual(a['history'][2][0],b['history'][2][0])
        self.assertEqual(a['history'][0][1],F(1,2))
        # Updating with the current (0,1) first would falsely charge 1/3.
        self.assertNotEqual(a['history'][0][1],F(1,3))

    def test_alternating_sequence_linear_regret_and_tuning(self):
        for T in (2,12,40):
            rows=((0,1),(1,0))*(T//2)
            got=N['hedge'](rows,2,2)
            self.assertEqual(got['regret'],F(T,12))
            self.assertEqual(min(got['expert_losses']),T//2)
            self.assertEqual(sum(min(row) for row in rows),0)
        rows=((0,1),(1,0))*6
        self.assertEqual(N['horizon_q'](12),5)
        self.assertEqual(N['hedge'](rows,2,5)['regret'],F(1,3))

    def test_bound_with_high_precision_and_potential(self):
        with localcontext() as c:
            c.prec=65
            for rows in (((0,1),(1,0))*6,((0,1,1),(1,0,1),(1,1,0))*3,((1,1),)*4):
                K,T=len(rows[0]),len(rows)
                for q in (2,3,10):
                    result=N['hedge'](rows,K,q)
                    eta=(D(q)/D(q-1)).ln()
                    regret=D(result['regret'].numerator)/D(result['regret'].denominator)
                    self.assertLessEqual(regret,D(K).ln()/eta+eta*T/8)
                    beta=D(q-1)/D(q)
                    log_potential=(sum(beta**x for x in result['expert_losses'])/D(K)).ln()
                    cumulative=D(result['loss'].numerator)/D(result['loss'].denominator)
                    self.assertGreaterEqual(log_potential,-eta*min(result['expert_losses'])-D(K).ln()-D('1e-60'))
                    self.assertLessEqual(log_potential,-eta*cumulative+eta*eta*T/8+D('1e-60'))

    def test_exact_sampled_expectation_and_observing_draw_counterexample(self):
        rows=((0,1),(1,0),(0,1));result=N['hedge'](rows,2)
        expected=F();mass=F()
        for choices in product(range(2),repeat=3):
            p=math.prod(result['history'][t][0][i] for t,i in enumerate(choices))
            expected+=p*sum(rows[t][i] for t,i in enumerate(choices));mass+=p
        self.assertEqual(mass,1);self.assertEqual(expected,result['loss'])
        # An adversary observing I assigns loss one only to I: actual=1 but p·loss=1/2.
        actual=sum(F(1,2)*1 for i in range(2))
        mixture=sum(F(1,2)*F(1,2) for i in range(2))
        self.assertEqual(actual,1);self.assertEqual(mixture,F(1,2))

    def test_empty_single_expert_and_shared_losses(self):
        empty=N['hedge']((),3)
        self.assertEqual(empty['loss'],0);self.assertEqual(empty['regret'],0)
        self.assertEqual(empty['best_experts'],(0,1,2));self.assertEqual(empty['history'],())
        self.assertEqual(N['hedge'](((0,),(1,),(1,)),1)['regret'],0)
        for bit in (0,1):
            got=N['hedge'](((bit,)*3,)*4,3)
            self.assertEqual(got['loss'],4*bit);self.assertEqual(got['regret'],0)
            self.assertTrue(all(probs==(F(1,3),)*3 for probs,loss in got['history']))

    def test_horizon_choice_permutations_and_input_preservation(self):
        for T,q in ((1,2),(2,3),(4,3),(9,4),(12,5),(16,5)):
            self.assertEqual(N['horizon_q'](T),q)
        rows=[[1,0,1],[0,1,1],[0,0,1]];before=copy.deepcopy(rows)
        original=N['hedge'](rows,3,7);permutation=(2,0,1)
        other=N['hedge']([[row[j] for j in permutation] for row in rows],3,7)
        self.assertEqual(original['loss'],other['loss'])
        self.assertEqual(original['regret'],other['regret'])
        for (a,x),(b,y) in zip(original['history'],other['history']):
            self.assertEqual(tuple(a[j] for j in permutation),b);self.assertEqual(x,y)
        self.assertEqual(rows,before)

    def test_invalid_inputs(self):
        for experts in (0,-1,True,2.0):
            with self.assertRaises(ValueError):N['hedge']((),experts)
        for q in (0,1,-1,True,2.0):
            with self.assertRaises(ValueError):N['hedge']((),2,q)
        for rows in ('01',(None,),((0,),),((0,1,0),),((True,0),),((0.,1),),((-1,0),),((0,2),)):
            with self.assertRaises(ValueError):N['hedge'](rows,2)
        for rounds in (0,-1,True,1.0):
            with self.assertRaises(ValueError):N['horizon_q'](rounds)

    def test_complete_bilingual_fences_and_output(self):
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(output.getvalue(),fence('en','text')+'\n')
        self.assertEqual(fence('en','text'),fence('zh','text'))
        self.assertEqual(CODE,fence('zh','python'))
        docs=[article_text(lang) for lang in ('en','zh')]
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
