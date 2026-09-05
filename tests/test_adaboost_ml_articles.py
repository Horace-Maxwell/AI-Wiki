from pathlib import Path
from fractions import Fraction as Q
from decimal import Decimal, localcontext
from itertools import product
import contextlib
import copy
import io
import re
import unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'adaboost.mdx').read_text()


def authored():
    code = re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
    ns = {'__name__':'article'}
    exec(compile(code,'adaboost-article','exec'),ns)
    return ns,code


def sign_at(tree,x):
    t,p=tree
    return p*(1-2*int(t is not None and x>t))


def prefix_choice(rows,weights):
    # Weighted correlation from signed feature-group prefix sums.
    mass={}
    for (x,y),w in zip(rows,weights):
        mass[Q(x)]=mass.get(Q(x),Q(0))+y*w
    xs=sorted(mass)
    total=sum(mass.values(),Q(0))
    choices=[((1+total)/2,(None,-1)),((1-total)/2,(None,1))]
    prefix=Q(0)
    for k in range(len(xs)-1):
        prefix+=mass[xs[k]]
        threshold=(xs[k]+xs[k+1])/2
        correlation=2*prefix-total
        choices.extend((((1+correlation)/2,(threshold,-1)),
                        ((1-correlation)/2,(threshold,1))))
    position=min(range(len(choices)),key=lambda i:(choices[i][0],i))
    error,tree=choices[position]
    return tree,error


def history_weights(rows,history):
    # Reconstruct from all past mistake sets; no correct-case beta updates.
    values=[]
    for x,y in rows:
        mass=Q(1)
        for tree,error in history:
            if sign_at(tree,x)!=y:mass*=(1-error)/error
        values.append(mass)
    total=sum(values,Q(0))
    return tuple(v/total for v in values)


def reference(rows,cap):
    history,trace=[],[]
    weights=history_weights(rows,history)
    status,attempts,perfect='round-limit',0,None
    for _ in range(cap):
        tree,error=prefix_choice(rows,weights)
        attempts+=1
        if not error:
            perfect,status=tree,'perfect'
            break
        if error>=Q(1,2):
            status='no-edge'
            break
        before=weights
        history.append((tree,error))
        weights=history_weights(rows,history)
        trace.append({'stump':tree,'error':error,'beta':error/(1-error),
                      'before':before,'after':weights})
    return {'status':status,'attempts':attempts,'rounds':tuple(trace),
            'weights':weights,'perfect':perfect}


def dec(q):
    q=Q(q)
    return Decimal(q.numerator)/Decimal(q.denominator)


class AdaBoostArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.api,cls.code=authored()

    def test_complete_reference(self):
        datasets=[tuple(enumerate(ys)) for ys in product((-1,1),repeat=3)]
        datasets += [((0,-1),(0,1),(2,1)), ((0,-1),(1,-1),(2,1),(3,-1),(4,-1)),
                     ((Q(-1,3),1),(Q(2,7),-1),(Q(8,5),1),(3,-1))]
        for rows in datasets:
            for cap in (0,1,2,3,5):
                self.assertEqual(self.api['fit_adaboost'](rows,cap),reference(rows,cap))

    def test_exponential_loss_and_margin_reference(self):
        datasets=[((0,-1),(1,1),(2,-1)),
                  ((0,-1),(1,-1),(2,1),(3,-1),(4,-1)),
                  ((0,-1),(0,1),(1,1),(2,-1))]
        with localcontext() as context:
            context.prec=80
            for rows in datasets:
                for cap in (1,2,3,5):
                    model=self.api['fit_adaboost'](rows,cap)
                    self.assertIsNone(model['perfect'])
                    scores=[]
                    loss_squared=Q(1)
                    for stage in model['rounds']:
                        e=stage['error'];loss_squared*=4*e*(1-e)
                    for x,y in rows:
                        score=sum(((dec((1-s['error'])/s['error']).ln()/2)
                                   *sign_at(s['stump'],x) for s in model['rounds']),Decimal(0))
                        scores.append(score)
                    losses=[(-y*s).exp() for (x,y),s in zip(rows,scores)]
                    loss=sum(losses)/len(rows)
                    self.assertLess(abs(loss*loss-dec(loss_squared)),Decimal('1e-70'))
                    for actual,raw in zip(model['weights'],losses):
                        self.assertLess(abs(dec(actual)-raw/sum(losses)),Decimal('1e-70'))
                    self.assertTrue(all(abs(s)>Decimal('1e-60') for s in scores))
                    labels=tuple(1 if s>0 else -1 for s in scores)
                    self.assertEqual(self.api['predict'](model,tuple(x for x,y in rows)),labels)
                    training_error=Q(sum(p!=y for p,(x,y) in zip(labels,rows)),len(rows))
                    self.assertLessEqual(dec(training_error),loss)

    def test_main_exact_trace(self):
        rows=((0,-1),(1,1),(2,-1))
        m=self.api['fit_adaboost'](rows,3)
        self.assertEqual(tuple(s['error'] for s in m['rounds']),(Q(1,3),Q(1,4),Q(1,6)))
        self.assertEqual(tuple(s['beta'] for s in m['rounds']),(Q(1,2),Q(1,3),Q(1,5)))
        self.assertEqual(m['weights'],(Q(1,2),Q(1,5),Q(3,10)))
        self.assertEqual(self.api['predict'](m,(0,1,2)),(-1,1,-1))
        self.assertEqual(m['status'],'round-limit')
        for stage in m['rounds']:
            wrong=sum(w for (x,y),w in zip(rows,stage['after'])
                      if sign_at(stage['stump'],x)!=y)
            self.assertEqual(wrong,Q(1,2))
            self.assertTrue(all(w>0 for w in stage['after']))
            self.assertEqual(sum(stage['after']),Q(1))

    def test_zero_error_and_no_edge(self):
        m=self.api['fit_adaboost'](((0,-1),(1,1)),5)
        self.assertEqual((m['status'],m['attempts'],m['rounds']),('perfect',1,()))
        self.assertEqual(m['perfect'],(Q(1,2),-1))
        self.assertEqual(self.api['predict'](m,(0,Q(1,2),1)),(-1,-1,1))
        one=self.api['fit_adaboost'](((3,1),),2)
        self.assertEqual(one['perfect'],(None,1))
        bad=self.api['fit_adaboost'](((0,-1),(0,1)),5)
        self.assertEqual((bad['status'],bad['attempts'],bad['rounds']),('no-edge',1,()))
        self.assertEqual(bad['weights'],(Q(1,2),Q(1,2)))
        self.assertEqual(self.api['predict'](bad,(-10,0,10)),(-1,-1,-1))

    def test_round_cap_and_ties(self):
        rows=((0,-1),(1,1),(2,-1))
        zero=self.api['fit_adaboost'](rows,0)
        self.assertEqual((zero['status'],zero['attempts']),('round-limit',0))
        self.assertEqual(self.api['predict'](zero,(0,1,2)),(-1,-1,-1))
        # Three candidates attain error 1/3; the constant appears first.
        self.assertEqual(self.api['fit_adaboost'](rows,1)['rounds'][0]['stump'],(None,-1))
        full=self.api['fit_adaboost'](rows,5)
        for cap in (1,2,3):
            shorter=self.api['fit_adaboost'](rows,cap)
            self.assertEqual(shorter['rounds'],full['rounds'][:cap])

    def test_zero_one_error_can_increase(self):
        rows=((0,-1),(1,-1),(2,1),(3,-1),(4,-1))
        errors=[];products=[]
        for cap in (3,4):
            m=self.api['fit_adaboost'](rows,cap)
            errors.append(sum(p!=y for p,(x,y) in zip(self.api['predict'](m,(0,1,2,3,4)),rows)))
            z=Q(1)
            for s in m['rounds']:z*=4*s['error']*(1-s['error'])
            products.append(z)
        self.assertEqual(errors,[0,1])
        self.assertLess(products[1],products[0])

    def test_reordering_duplicates_and_immutability(self):
        rows=[[0,-1],[1,1],[2,-1],[2,-1]]
        saved=copy.deepcopy(rows)
        m=self.api['fit_adaboost'](rows,4)
        reverse=self.api['fit_adaboost'](list(reversed(rows)),4)
        self.assertEqual(m['weights'],tuple(reversed(reverse['weights'])))
        self.assertEqual(self.api['predict'](m,(-2,0,1,2,4)),
                         self.api['predict'](reverse,(-2,0,1,2,4)))
        doubled=self.api['fit_adaboost'](rows+rows,4)
        self.assertEqual(tuple((s['stump'],s['error']) for s in m['rounds']),
                         tuple((s['stump'],s['error']) for s in doubled['rounds']))
        self.assertEqual(rows,saved)
        self.assertEqual(self.api['predict'](m,()),())

    def test_invalid_and_exact_large_coordinates(self):
        for rows in ([],None,[(0,)],[(0,True)],[(0,Q(1))],[(0,0)],[(0,2)],
                     [(False,1)],[(0.1,1)],[(0,1),(1,'-1')]):
            with self.assertRaises(ValueError):self.api['fit_adaboost'](rows,3)
        for cap in (-1,True,1.0,Q(2),None):
            with self.assertRaises(ValueError):self.api['fit_adaboost'](((0,1),),cap)
        m=self.api['fit_adaboost'](((0,-1),(1,1)),1)
        for xs in (None,'1',[True],[0,1.0],[0,object()]):
            with self.assertRaises(ValueError):self.api['predict'](m,xs)
        huge=10**100
        m=self.api['fit_adaboost'](((huge,-1),(huge+1,1)),1)
        self.assertEqual(m['perfect'][0],Q(2*huge+1,2))
        self.assertEqual(self.api['predict'](m,(huge,huge+1)),(-1,1))

    def test_bilingual_code_and_stdout(self):
        texts=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',texts[1],re.S).group(1))
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(self.code,{'__name__':'__main__'})
        for text in texts:
            self.assertEqual(output.getvalue().strip(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$',texts[0]),
                         re.findall(r'\$\$([\s\S]*?)\$\$',texts[1]))


if __name__=='__main__':unittest.main()
