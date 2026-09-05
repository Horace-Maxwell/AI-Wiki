from pathlib import Path
from fractions import Fraction as F
from itertools import product
import contextlib,copy,io,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'gradient-boosting.mdx').read_text()


def authored():
    code=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
    ns={'__name__':'article'};exec(compile(code,'gradient-boosting-article','exec'),ns)
    return ns,code


def projection_family(rows):
    n=len(rows)
    xs=sorted(set(F(x) for x,y in rows))
    thresholds=[None]+[(a+b)/2 for a,b in zip(xs,xs[1:])]
    family=[]
    for t in thresholds:
        sides=[0 if t is None or x<=t else 1 for x,y in rows]
        matrix=tuple(tuple(F(int(a==b),sides.count(a)) for b in sides) for a in sides)
        family.append((t,sides,matrix))
    return family


def matvec(matrix,vector):
    return tuple(sum((a*b for a,b in zip(row,vector)),F(0)) for row in matrix)


def reference(rows,cap,rate):
    n=len(rows);target=tuple(F(y) for x,y in rows)
    initial=sum(target)/n
    values=(initial,)*n;trees=[];attempts=0;status='round-limit'
    curve=[sum((a-b)**2 for a,b in zip(target,values))/n]
    family=projection_family(rows)
    for _ in range(cap):
        residual=tuple(y-f for y,f in zip(target,values))
        proposals=[]
        for t,sides,matrix in family:
            update=matvec(matrix,residual)
            error=sum((a-b)**2 for a,b in zip(residual,update))
            proposals.append((error,t,sides,matrix,update))
        j=min(range(len(proposals)),key=lambda j:(proposals[j][0],j))
        error,t,sides,matrix,update=proposals[j];attempts+=1
        if not any(update):status='zero-update';break
        left=update[sides.index(0)]
        right=update[sides.index(1)] if 1 in sides else left
        trees.append((t,left,right))
        # Affine projection recurrence, rather than incremental residual fitting.
        transition=tuple(tuple(F(int(i==j))-rate*matrix[i][j] for j in range(n))
                         for i in range(n))
        values=tuple(a+rate*b for a,b in zip(matvec(transition,values),matvec(matrix,target)))
        curve.append(sum((a-b)**2 for a,b in zip(target,values))/n)
    return {'initial':initial,'learning_rate':rate,'trees':tuple(trees),
            'train_mse':tuple(curve),'train_predictions':values,
            'attempts':attempts,'status':status}


def step_sum(model,x,stage):
    total=model['initial']
    for t,left,right in model['trees'][:stage]:
        total+=model['learning_rate']*(left+(right-left)*int(t is not None and x>t))
    return total


class GradientBoostingArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.api,cls.code=authored()

    def test_projection_recurrence_full_reports(self):
        datasets=[tuple(enumerate(y)) for y in product((-1,0,1),repeat=3)]
        datasets += [((0,0),(0,2),(1,3)),((0,0),(1,1),(2,3),(3,4))]
        for rows in datasets:
            for rate in (F(1,3),F(1)):
                for cap in (0,1,3):
                    self.assertEqual(self.api['fit_gradient_boosting'](rows,cap,rate),reference(rows,cap,rate))

    def test_projection_and_descent_identity(self):
        for rows in [((0,0),(1,1),(2,3),(3,4)),((0,2),(0,-1),(1,4),(2,0))]:
            for rate in (F(1,4),F(1,2),F(1)):
                model=self.api['fit_gradient_boosting'](rows,4,rate)
                before=(model['initial'],)*len(rows)
                for k,(t,a,b) in enumerate(model['trees']):
                    h=tuple(a+(b-a)*int(t is not None and x>t) for x,y in rows)
                    r=tuple(y-f for (x,y),f in zip(rows,before))
                    norm=sum(x*x for x in h)
                    self.assertEqual(sum(x*y for x,y in zip(r,h)),norm)
                    self.assertEqual(model['train_mse'][k]-model['train_mse'][k+1],rate*(2-rate)*norm/len(rows))
                    self.assertGreater(model['train_mse'][k],model['train_mse'][k+1])
                    before=tuple(f+rate*v for f,v in zip(before,h))

        # Direct loss calculation at the excluded endpoint and overshoot.
        for rate,expected in ((F(2),F(1)),(F(3),F(4))):
            values=(1-rate,1+rate)
            self.assertEqual(sum((y-v)**2 for y,v in zip((0,2),values))/2,expected)

    def test_validation_all_prefixes(self):
        rows=((0,0),(1,1),(2,3),(3,4));validation=((F(1,4),1),(F(11,4),3))
        model=self.api['fit_gradient_boosting'](rows,4,F(1,2))
        saved=copy.deepcopy(model)
        result=self.api['validation_curve'](model,validation)
        expected=tuple(sum((y-step_sum(model,x,k))**2 for x,y in validation)/len(validation)
                       for k in range(len(model['trees'])+1))
        self.assertEqual(result,{'mse':expected,'best_stage':2})
        self.assertEqual(expected,(F(1),F(1,16),F(1,64),F(449,2304),F(36149,82944)))
        self.assertEqual(self.api['predict'](model,(F(1,4),F(11,4)),2),(F(7,8),F(25,8)))
        self.assertNotEqual(self.api['predict'](model,(F(1,4),F(11,4))),
                            self.api['predict'](model,(F(1,4),F(11,4)),2))
        self.assertEqual(self.api['validation_curve'](model,((0,2),(3,2)))['best_stage'],0)
        self.assertEqual(model,saved)

    def test_shrinkage_is_not_posthoc_scaling(self):
        rows=((0,0),(1,1),(2,3),(3,4))
        slow=self.api['fit_gradient_boosting'](rows,3,F(1,2))
        fast=self.api['fit_gradient_boosting'](rows,3,F(1))
        scaled=tuple(fast['initial']+F(1,2)*(y-fast['initial'])
                     for y in fast['train_predictions'])
        self.assertNotEqual(slow['train_predictions'],scaled)
        self.assertNotEqual(slow['trees'],fast['trees'])

    def test_stalled_constant_and_zero_rounds(self):
        m=self.api['fit_gradient_boosting'](((0,0),(0,2)),5)
        self.assertEqual((m['status'],m['attempts'],m['trees']),('zero-update',1,()))
        self.assertEqual(m['train_mse'],(F(1),))
        for rows in (((3,7),),((0,4),(1,4),(2,4))):
            m=self.api['fit_gradient_boosting'](rows,5)
            self.assertEqual(m['train_mse'],(F(0),))
            self.assertEqual(m['status'],'zero-update')
        zero=self.api['fit_gradient_boosting'](((0,0),(1,2)),0)
        self.assertEqual((zero['status'],zero['attempts'],zero['trees']),('round-limit',0,()))
        self.assertEqual(self.api['predict'](zero,(0,1)),(F(1),F(1)))

    def test_ties_empty_queries_and_stage_bounds(self):
        rows=((0,0),(1,2),(2,0))
        m=self.api['fit_gradient_boosting'](rows,1,F(1))
        self.assertEqual(m['trees'][0][0],F(1,2))
        self.assertEqual(self.api['predict'](m,(F(1,2),)),(F(0),))
        tie=self.api['fit_gradient_boosting'](((0,0),(1,2)),2,F(1,2))
        report=self.api['validation_curve'](tie,((0,F(3,4)),))
        self.assertEqual(report['mse'][:2],(F(1,16),F(1,16)))
        self.assertEqual(report['best_stage'],0)
        self.assertEqual(self.api['predict'](m,()),())
        for stage in (-1,2,True,F(1),1.0):
            with self.assertRaises(ValueError):self.api['predict'](m,(),stage)

    def test_permutation_translation_and_duplicates(self):
        rows=[[0,0],[1,1],[2,3],[3,4]];saved=copy.deepcopy(rows)
        m=self.api['fit_gradient_boosting'](rows,4)
        reverse=self.api['fit_gradient_boosting'](list(reversed(rows)),4)
        self.assertEqual(m['trees'],reverse['trees'])
        self.assertEqual(m['train_predictions'],tuple(reversed(reverse['train_predictions'])))
        duplicate=self.api['fit_gradient_boosting'](rows+rows,4)
        self.assertEqual(m['trees'],duplicate['trees'])
        shifted=self.api['fit_gradient_boosting']([(x,y+F(5,7)) for x,y in rows],4)
        self.assertEqual(m['trees'],shifted['trees'])
        self.assertEqual(shifted['initial'],m['initial']+F(5,7))
        self.assertEqual(rows,saved)

    def test_invalid_and_large_exact_values(self):
        for rows in ([],None,[(0,)],[(True,2)],[(0,1.0)],[(0,2),(1,'x')]):
            with self.assertRaises(ValueError):self.api['fit_gradient_boosting'](rows,2)
        for cap in (-1,True,1.0,F(1),None):
            with self.assertRaises(ValueError):self.api['fit_gradient_boosting'](((0,1),),cap)
        for rate in (0,-1,F(3,2),True,0.5,'1/2'):
            with self.assertRaises(ValueError):self.api['fit_gradient_boosting'](((0,1),),2,rate)
        m=self.api['fit_gradient_boosting'](((0,0),(1,2)),1)
        for query in (None,'1',[True],[0,1.5]):
            with self.assertRaises(ValueError):self.api['predict'](m,query)
        for validation in ([],[(0,)],[(0,1),(2,False)]):
            with self.assertRaises(ValueError):self.api['validation_curve'](m,validation)
        huge=10**90
        large=self.api['fit_gradient_boosting'](((huge,huge),(huge+1,huge+2)),1,F(1))
        self.assertEqual(large['train_predictions'],(F(huge),F(huge+2)))
        self.assertEqual(large['train_mse'][-1],F(0))

    def test_bilingual_code_and_stdout(self):
        texts=[article_text(lang) for lang in ('en','zh')]
        self.assertEqual(self.code,re.search(r'```python\n(.*?)\n```',texts[1],re.S).group(1))
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(self.code,{'__name__':'__main__'})
        for text in texts:
            self.assertEqual(output.getvalue().strip(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1))
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),
                             ['intuition','theory','implementation','limitations','exercises','research'])
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$',texts[0]),re.findall(r'\$\$([\s\S]*?)\$\$',texts[1]))


if __name__=='__main__':unittest.main()
