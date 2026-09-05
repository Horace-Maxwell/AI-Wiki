from pathlib import Path
from fractions import Fraction as F
from itertools import product
from collections import Counter
import contextlib, copy, io, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'overfitting.mdx').read_text()


def fence(lang, kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python')
N={'__name__':'article'}
exec(CODE,N)


class OverfittingTests(unittest.TestCase):
    def test_distribution_from_raw_bits(self):
        # Directly count full sheets, with no binomial coefficients or tail powers.
        for n,M in ((1,1),(1,4),(2,2),(2,3),(3,2),(3,3)):
            frequency=Counter()
            for bits in product((0,1),repeat=n*M):
                frequency[min(sum(bits[j*n:(j+1)*n]) for j in range(M))]+=1
            denominator=sum(frequency.values())
            expected=tuple(F(frequency[k],denominator) for k in range(n+1))
            got=N['minimum_noise'](n,M)
            self.assertEqual(got['mass'],expected)
            self.assertEqual(got['mean_error'],sum(k*p for k,p in enumerate(expected))/n)

    def test_two_stage_raw_sheets(self):
        totals=[0,0,0];second=0
        for bits in product((0,1),repeat=12):
            rows=tuple(bits[j:j+3] for j in range(0,12,3))
            # One item per split: first zero training bit wins, otherwise first row.
            a=0 if rows[0][0]==0 or rows[1][0]==1 else 1
            b=2 if rows[2][0]==0 or rows[3][0]==1 else 3
            chosen=a if rows[a][1]==0 or rows[b][1]==1 else b
            result=N['select']((rows[:2],rows[2:]),(1,1,1))
            self.assertEqual(result['within_group'],(a,b-2))
            self.assertEqual(result['selected'],(chosen//2,chosen%2))
            self.assertEqual(result['errors'],rows[chosen])
            for j in range(3):totals[j]+=rows[chosen][j]
            second+=rows[chosen][2]**2
        expectation=tuple(F(v,4096) for v in totals)
        got=N['expected_errors'](1,1,1,2,2)
        self.assertEqual(expectation,(F(1,4),F(1,4),F(1,2)))
        self.assertEqual(expectation,tuple(got[k] for k in ('train','validation','test')))
        self.assertEqual(F(second,4096)-expectation[2]**2,got['test_variance'])

    def test_perfect_probability_monotonicity_and_one_candidate(self):
        for n in (1,2,4,8):
            previous=F(1)
            for M in (1,2,4,16):
                result=N['minimum_noise'](n,M)
                self.assertEqual(sum(result['mass']),1)
                self.assertTrue(all(p>=0 for p in result['mass']))
                self.assertEqual(result['mass'][0],1-(1-F(1,2**n))**M)
                self.assertLessEqual(result['mean_error'],previous)
                previous=result['mean_error']
                if M==1:self.assertEqual(previous,F(1,2))

    def test_test_counts_do_not_select_and_ties_are_stable(self):
        original=(((0,2,4),(1,0,0)),((0,0,4),(1,1,0)))
        before=copy.deepcopy(original)
        baseline=N['select'](original,(2,2,4))
        self.assertEqual(baseline['selected'],(1,0))
        self.assertEqual(baseline['errors'],(0,0,1))
        for test in (0,2,4):
            changed=tuple(tuple((a,b,test) for a,b,c in g) for g in original)
            result=N['select'](changed,(2,2,4))
            self.assertEqual(result['selected'],baseline['selected'])
            self.assertEqual(result['errors'][2],F(test,4))
        tied=(((0,0,1),(0,0,0)),((0,0,0),(0,0,0)))
        self.assertEqual(N['select'](tied,(1,1,1))['selected'],(0,0))
        self.assertEqual(original,before)

    def test_identical_candidates_break_independence_formula(self):
        totals=[0,0,0]
        for row in product((0,1),repeat=3):
            got=N['select'](((row,row),(row,row)),(1,1,1))
            for j,x in enumerate(got['errors']):totals[j]+=x
        means=tuple(x/8 for x in totals)
        self.assertEqual(means,(F(1,2),)*3)
        self.assertNotEqual(means[1],N['expected_errors'](1,1,1,2,2)['validation'])

    def test_test_size_and_independent_fluctuation(self):
        small=N['expected_errors'](4,4,8,4,16)
        large=N['expected_errors'](4,4,32,4,16)
        self.assertEqual(small['test_variance'],F(1,32))
        self.assertEqual(large['test_variance'],F(1,128))
        for key in ('train','validation','test','perfect_validation'):
            self.assertEqual(small[key],large[key])
        self.assertAlmostEqual(float(small['validation']),.089641,6)
        self.assertAlmostEqual(float(small['perfect_validation']),.643926,6)

    def test_underfitting_counterexample(self):
        # Separate noiseless XOR task; no claim that pure noise is underfitting.
        data=[((a,b),a^b) for a,b in product((0,1),repeat=2)]
        self.assertEqual(tuple(F(sum(y!=c for x,y in data),4) for c in (0,1)),(F(1,2),F(1,2)))
        self.assertEqual(sum((x[0]^x[1])!=y for x,y in data),0)

    def test_invalid_inputs(self):
        for bad in (0,-1,True,1.0,'2',None):
            with self.assertRaises(ValueError):N['minimum_noise'](bad,2)
            with self.assertRaises(ValueError):N['minimum_noise'](2,bad)
            with self.assertRaises(ValueError):N['expected_errors'](1,1,bad,1,1)
        for groups in ((),((),),(((0,0,0),),()),(((0,0),),),(((0,0,0,0),),),(((False,0,0),),),(((0,0,2),),),(((-1,0,0),),),(((0.,0,0),),),(((0,0,0),),((0,0,0),(0,0,0)))):
            with self.assertRaises(ValueError):N['select'](groups,(1,1,1))
        for sizes in ((),(1,1),(1,1,1,1),(1,0,1),(1,True,1),'111'):
            with self.assertRaises(ValueError):N['select']((((0,0,0),),),sizes)

    def test_complete_bilingual_program_and_output(self):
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
