from pathlib import Path
from decimal import Decimal, localcontext
from itertools import product
import contextlib,copy,io,random,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'id3-c45.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def decimal_mi(values,labels):
    # Independent joint-distribution KL form, not parent-minus-child entropy.
    with localcontext() as ctx:
        ctx.prec=65;n=Decimal(len(labels));ln2=Decimal(2).ln()
        cats=sorted(set(values));classes=sorted(set(labels))
        px={x:sum(v==x for v in values) for x in cats}
        py={y:sum(v==y for v in labels) for y in classes}
        gain=Decimal(0)
        for x,y in product(cats,classes):
            count=sum(v==x and z==y for v,z in zip(values,labels))
            if count:
                gain+=Decimal(count)/n*(Decimal(count)*n/(px[x]*py[y])).ln()/ln2
        split=sum(Decimal(c)/n*(n/Decimal(c)).ln()/ln2 for c in px.values())
        return float(gain),float(split),float(gain/split) if split else None


class ID3C45Tests(unittest.TestCase):
    def test_independent_joint_kl_scores(self):
        rng=random.Random(1986)
        checked=0
        for n in (1,4,9,20):
            for repetition in range(3):
                labels=tuple(str(rng.randrange(3)) for _ in range(n))
                columns=tuple(('f'+str(j),tuple(str(rng.randrange(j+1)) for _ in range(n))) for j in range(4))
                result=N['audit'](columns,labels)
                for (_,values),score in zip(columns,result['scores']):
                    reference=decimal_mi(values,labels)
                    for field,want in zip(('gain','split_info','ratio'),reference):
                        if want is None:self.assertIsNone(score[field])
                        else:self.assertAlmostEqual(score[field],want,places=12)
                    self.assertGreaterEqual(score['gain'],0)
                    if score['ratio'] is not None:self.assertLessEqual(score['ratio'],1+1e-12)
                    checked+=1
        self.assertEqual(checked,48)

    def test_identifier_and_gate_counterexamples(self):
        labels=('ok',)*10+('fault',)*10
        serial=('serial',tuple(str(i) for i in range(20)))
        signal=('signal',tuple('a' if i<9 or i==10 else 'b' for i in range(20)))
        rare=('rare',tuple('a' if i==0 else 'b' for i in range(20)))
        cols=(serial,signal,rare);out=N['audit'](cols,labels)
        self.assertEqual((out['id3_gain'],out['gated_ratio'],out['eligible']),('serial','signal',('serial','signal')))
        self.assertAlmostEqual(out['average_gain'],sum(decimal_mi(v,labels)[0] for _,v in cols)/3,places=12)
        self.assertEqual(N['audit'](cols[:2],labels)['gated_ratio'],'serial')
        self.assertEqual(N['audit'](cols,labels,2)['eligible'],('signal',))
        weak=('weak',tuple('a' if i<7 or 10<=i<13 else 'b' for i in range(20)))
        other=N['audit']((weak,rare),labels)
        self.assertEqual((other['raw_ratio'],other['gated_ratio']),('rare','weak'))

    def test_minimum_means_two_branches_not_all(self):
        values=('a',)*8+('b',)*2+('c',);labels=('x',)*8+('y',)*3
        self.assertTrue(N['audit']((('test',values),),labels,2)['scores'][0]['admissible'])
        self.assertEqual(N['audit']((('test',values),),labels,3)['status'],'no-admissible-test')
        self.assertEqual(N['audit']((('test',values),),labels,100)['eligible'],())

    def test_constants_empty_and_zero_gain(self):
        empty=N['audit']((),('x','y'))
        self.assertIsNone(empty['average_gain']);self.assertEqual(empty['status'],'no-admissible-test')
        fixed=N['audit']((('fixed',('a','a')),),('x','y'))
        self.assertIsNone(fixed['scores'][0]['ratio']);self.assertEqual(fixed['eligible'],())
        pure=N['audit']((('varied',('a','b')),),('x','x'))
        self.assertEqual(pure['status'],'no-positive-gain');self.assertEqual(pure['average_gain'],0)
        out=N['audit']((('useful',('a','a','b','b')),('independent',('a','b','a','b'))),('x','x','y','y'))
        self.assertEqual(out['average_gain'],0.5);self.assertEqual(out['eligible'],('useful',))

    def test_order_duplication_and_no_mutation(self):
        cols=[['first',['a','a','b','b']],['second',['left','left','right','right']]];labels=['x','x','y','y'];before=copy.deepcopy(cols)
        out=N['audit'](cols,labels);self.assertEqual(cols,before)
        self.assertEqual(out['gated_ratio'],'first')
        self.assertEqual(N['audit'](cols[::-1],labels)['gated_ratio'],'second')
        reverse=[(name,list(reversed(values))) for name,values in cols]
        self.assertEqual(N['audit'](reverse,labels[::-1]),out)
        repeated=[(name,values*3) for name,values in cols]
        repeated_out=N['audit'](repeated,labels*3,3)
        for field in ('entropy','average_gain','eligible','id3_gain','raw_ratio','gated_ratio','status'):
            self.assertEqual(repeated_out[field],out[field])
        cols[0][1][0]='mutated';self.assertEqual(out['scores'][0]['branches'][0][1],2)

    def test_refinement_monotonicity(self):
        rng=random.Random(42)
        for _ in range(16):
            fine=tuple(str(rng.randrange(4)) for _ in range(12));coarse=tuple(str(int(v)//2) for v in fine)
            labels=tuple(str(rng.randrange(3)) for _ in range(12))
            scores=N['audit']((('coarse',coarse),('fine',fine)),labels)['scores']
            self.assertLessEqual(scores[0]['gain'],scores[1]['gain']+1e-12)
        # Equal class distributions in every subdivision give equal gain zero.
        scores=N['audit']((('coarse',('a',)*4),('fine',('a','a','b','b'))),('x','y','x','y'))['scores']
        self.assertEqual(tuple(s['gain'] for s in scores),(0,0))

    def test_invalid_inputs(self):
        bad=[((),()),((),[True]),((),['?']),((),[None]),((),[1]),('bad',['x']),((('a',('x',)),('a',('y',))),['x']),((('a',('x','y')),),['x']),((('a',('?',)),),['x']),((('a',('',)),),['x']),((('a',(1,)),),['x']),((('a',),),['x']),((('',('x',)),),['x'])]
        for cols,labels in bad:
            with self.assertRaises(ValueError):N['audit'](cols,labels)
        for value in (0,-1,True,2.0,'2'):
            with self.assertRaises(ValueError):N['audit']((),['x'],value)

    def test_bilingual_structure_and_output(self):
        self.assertEqual(CODE,fence('zh','python'))
        actual=io.StringIO()
        with contextlib.redirect_stdout(actual):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(actual.getvalue(),fence('en','text')+'\n')
        self.assertEqual(fence('en','text'),fence('zh','text'))
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for s in docs:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',s)),4)


if __name__=='__main__':unittest.main()
