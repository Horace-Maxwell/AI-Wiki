from pathlib import Path
from fractions import Fraction as F
import contextlib,copy,io,random,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'imbalanced-learning.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def expand(table):
    return tuple((F(s),1) for s,p,n in table for _ in range(p))+tuple((F(s),0) for s,p,n in table for _ in range(n))


def direct_report(observations,threshold):
    predictions=[int(threshold is not None and score>=threshold) for score,y in observations]
    truth=[label for score,label in observations]
    # Build a truth-by-prediction contingency matrix from individual items.
    cells=[[sum(y==actual and p==predicted for y,p in zip(truth,predictions))
            for predicted in (0,1)] for actual in (0,1)]
    per=[]
    for label in (1,0):
        actual=sum(y==label for y in truth);predicted=sum(p==label for p in predictions)
        correct=sum(y==label and p==label for y,p in zip(truth,predictions))
        per.append({'precision':F(correct,predicted) if predicted else None,
                    'recall':F(correct,actual) if actual else None,'support':actual})
    balanced=sum(v['recall'] for v in per)/2 if all(v['support'] for v in per) else None
    return {'confusion':(cells[1][1],cells[0][1],cells[1][0],cells[0][0]),
            'accuracy':F(sum(y==p for y,p in zip(truth,predictions)),len(truth)),
            'positive':per[0],'negative':per[1],
            'fpr':F(cells[0][1],per[1]['support']) if per[1]['support'] else None,
            'balanced_accuracy':balanced}


def direct_summary(table):
    items=expand(table)
    thresholds=[None]+sorted({s for s,y in items},reverse=True)
    curve=tuple((t,direct_report(items,t)) for t in thresholds)
    P=sum(y for s,y in items);Nn=len(items)-P
    # Integrate actual ROC trapezoids, rather than counting ordered pairs.
    if P and Nn:
        points=[(r['fpr'],r['positive']['recall']) for t,r in curve]
        auc=sum((b[0]-a[0])*(a[1]+b[1])/2 for a,b in zip(points,points[1:]))
    else:auc=None
    # AP equals the mean, over positive items, of precision after accepting
    # every item with score at least this item's score, including all ties.
    individual=[]
    for score,y in items:
        if y:
            selected=[label for s,label in items if s>=score]
            individual.append(F(sum(selected),len(selected)))
    ap=sum(individual,F())/P if P else None
    return {'curve':curve,'roc_auc':auc,'average_precision':ap,'prevalence':F(P,len(items))}


class ImbalancedLearningTests(unittest.TestCase):
    def fixture(self):return ((90,3,1),(70,1,4),(40,1,15),(10,0,75))

    def test_known_table_and_denominators(self):
        table=self.fixture();r=N['audit'](table,70)
        self.assertEqual(r['confusion'],(4,5,1,90))
        self.assertEqual(r['positive'],{'precision':F(4,9),'recall':F(4,5),'support':5})
        self.assertEqual(r['negative'],{'precision':F(90,91),'recall':F(18,19),'support':95})
        self.assertEqual(r['balanced_accuracy'],F(83,95))
        self.assertEqual(N['audit'](table,None)['accuracy'],F(19,20))
        summary=N['sweep'](table)
        self.assertEqual(summary['roc_auc'],F(458,475));self.assertEqual(summary['average_precision'],F(521,900))

    def test_individual_item_and_trapezoid_reference(self):
        cases=[self.fixture(),((0,1,1),),((0,1,0),),((0,0,1),)]
        rng=random.Random(551)
        for _ in range(40):
            # Repeated scores, both label polarities, and occasional absent classes.
            cases.append(tuple((rng.randrange(-1,2),label,1-label)
                               for label in [rng.randrange(2) for _ in range(rng.randrange(1,9))]))
        self.assertEqual(len(cases),44)
        for table in cases:
            self.assertEqual(N['sweep'](table),direct_summary(table))
            for t in (None,F(-3,2),F(1,2),2):
                self.assertEqual(N['audit'](table,t),direct_report(expand(table),t))

    def test_ties_and_duplicate_bin_splitting(self):
        tied=((7,5,95),)
        s=N['sweep'](tied)
        self.assertEqual(s['roc_auc'],F(1,2));self.assertEqual(s['average_precision'],F(1,20))
        self.assertEqual(len(s['curve']),2)
        self.assertEqual(N['audit'](tied,7)['confusion'],(5,95,0,0))
        self.assertEqual(s,N['sweep'](((7,2,40),(7,3,55))))
        table=self.fixture();self.assertEqual(N['sweep'](table),N['sweep'](table[::-1]))

    def test_class_replication_and_prevalence_precision(self):
        table=self.fixture();balanced=tuple((s,19*p,n) for s,p,n in table)
        original=N['sweep'](table);changed=N['sweep'](balanced)
        self.assertEqual(changed['prevalence'],F(1,2))
        self.assertEqual(original['roc_auc'],changed['roc_auc'])
        for (_,a),(_,b) in zip(original['curve'],changed['curve']):
            self.assertEqual((a['fpr'],a['positive']['recall']),(b['fpr'],b['positive']['recall']))
        self.assertEqual(N['audit'](balanced,70)['positive']['precision'],F(76,81))
        for prior,answer in ((F(1,20),F(4,9)),(F(1,2),F(76,81)),(F(1,100),F(76,571))):
            r=N['prevalence_precision'](F(4,5),F(1,19),prior)
            self.assertEqual(r['precision'],answer)
            self.assertEqual(r['predicted_positive_mass'],prior*F(4,5)+(1-prior)*F(1,19))

    def test_weighted_objective_and_count_replication(self):
        table=self.fixture();items=expand(table)
        for threshold in (None,70):
            wrong=[(label, int(threshold is not None and score>=threshold)!=label) for score,label in items]
            weighted=sum((F(10) if label else F(10,19))*error for label,error in wrong)/100
            self.assertEqual(weighted,1-N['audit'](table,threshold)['balanced_accuracy'])
            copies=tuple((s,19*p,n) for s,p,n in table)
            self.assertEqual(weighted,1-N['audit'](copies,threshold)['accuracy'])
        self.assertEqual(1-N['audit'](table,70)['balanced_accuracy'],F(12,95))

    def test_undefined_and_endpoint_rates(self):
        positive=N['sweep'](((1,3,0),));negative=N['sweep'](((1,0,3),))
        self.assertIsNone(positive['roc_auc']);self.assertEqual(positive['average_precision'],1)
        self.assertIsNone(negative['roc_auc']);self.assertIsNone(negative['average_precision'])
        self.assertIsNone(positive['curve'][0][1]['positive']['precision'])
        self.assertIsNone(negative['curve'][0][1]['positive']['recall'])
        self.assertIsNone(negative['curve'][0][1]['balanced_accuracy'])
        self.assertEqual(N['prevalence_precision'](1,1,0),{'precision':0,'predicted_positive_mass':1})
        self.assertEqual(N['prevalence_precision'](1,1,1),{'precision':1,'predicted_positive_mass':1})
        for t,f,p in ((0,0,F(1,2)),(1,0,0),(0,1,1)):
            self.assertEqual(N['prevalence_precision'](t,f,p),{'precision':None,'predicted_positive_mass':0})

    def test_no_mutation_monotone_transform_and_large_counts(self):
        table=[list(row) for row in self.fixture()];before=copy.deepcopy(table)
        summary=N['sweep'](table);self.assertEqual(table,before)
        transformed=tuple((3*s+2,p,n) for s,p,n in table)
        other=N['sweep'](transformed)
        self.assertEqual((summary['roc_auc'],summary['average_precision']),(other['roc_auc'],other['average_precision']))
        self.assertEqual(N['audit'](table,70),N['audit'](transformed,212))
        huge=N['sweep'](((0,10**80,19*10**80),))
        self.assertEqual((huge['roc_auc'],huge['average_precision']),(F(1,2),F(1,20)))

    def test_invalid_contract(self):
        for table in ((),((1,0,0),),((1,1),),((1,1,1,1),),((True,1,1),),
                      ((1.,1,1),),((1,-1,1),),((1,True,1),),((1,1,1.),),'bad'):
            with self.assertRaises(ValueError):N['sweep'](table)
            with self.assertRaises(ValueError):N['audit'](table,None)
        for threshold in (True,1.,'1'):
            with self.assertRaises(ValueError):N['audit'](self.fixture(),threshold)
        for args in ((-1,0,1),(0,2,1),(1,0,F(3,2)),(True,0,1),(1.,0,1),(1,0,'1')):
            with self.assertRaises(ValueError):N['prevalence_precision'](*args)

    def test_bilingual_code_math_and_stdout(self):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(out.getvalue(),fence('en','text')+'\n')
        self.assertEqual(fence('en','text'),fence('zh','text'))
        self.assertEqual(CODE,fence('zh','python'))
        docs=[article_text(lang) for lang in ('en','zh')]
        for d in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))


if __name__=='__main__':unittest.main()
