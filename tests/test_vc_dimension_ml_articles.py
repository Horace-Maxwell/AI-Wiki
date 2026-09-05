from pathlib import Path
from itertools import combinations, product
from math import comb
import contextlib, copy, io, re, unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'vc-dimension.mdx').read_text()


def fence(lang,kind):
    return re.findall(r'```'+kind+r'\n(.*?)\n```',article_text(lang),re.S)[0]


CODE=fence('en','python');N={'__name__':'article'};exec(CODE,N)


def bitset_oracle(rows):
    n=len(rows[0]);all_ids=(1<<len(rows))-1
    compatible={(x,b):sum(1<<j for j,row in enumerate(rows) if row[x]==b)
                for x in range(n) for b in (0,1)}
    growth=[0]*(n+1);shattered=[]
    for m in range(n+1):
        for points in combinations(range(n),m):
            realized=0
            for labels in product((0,1),repeat=m):
                support=all_ids
                for x,b in zip(points,labels):support&=compatible[x,b]
                realized+=bool(support)
            growth[m]=max(growth[m],realized)
            if realized==2**m:shattered.append(points)
    return tuple(growth),max(map(len,shattered))


def check_certificate(case,rows,result):
    n=len(rows[0]);d=result['dimension'];points,witness=result['witness']
    case.assertEqual(len(points),d)
    case.assertEqual(tuple(labels for labels,j in witness),tuple(product((0,1),repeat=d)))
    for labels,j in witness:
        case.assertEqual(tuple(rows[j][x] for x in points),labels)
        case.assertFalse(any(tuple(rows[k][x] for x in points)==labels for k in range(j)))
    case.assertEqual(tuple(S for S,labels in result['blockers']),tuple(combinations(range(n),d+1)))
    for S,labels in result['blockers']:
        case.assertIsNotNone(labels)
        case.assertFalse(any(all(row[x]==b for x,b in zip(S,labels)) for row in rows))


class VCDimensionTests(unittest.TestCase):
    def test_all_three_point_classes_with_bitset_oracle(self):
        universe=tuple(product((0,1),repeat=3))
        for mask in range(1,1<<len(universe)):
            rows=tuple(row for j,row in enumerate(universe) if mask>>j&1)
            got=N['inspect'](rows);growth,dimension=bitset_oracle(rows)
            self.assertEqual((got['growth'],got['dimension']),(growth,dimension))
            check_certificate(self,rows,got)
            for m,g in enumerate(growth):
                self.assertLessEqual(g,sum(comb(m,k) for k in range(min(m,dimension)+1)))

    def test_threshold_and_interval_growth(self):
        for n in range(6):
            for name,dimension,formula in (
                ('thresholds',min(1,n),lambda m:m+1),
                ('intervals',min(2,n),lambda m:1+m*(m+1)//2)):
                rows=N[name](n);got=N['inspect'](rows)
                self.assertEqual(got['dimension'],dimension)
                self.assertEqual(got['growth'],tuple(formula(m) for m in range(n+1)))
                check_certificate(self,rows,got)

    def test_duplicates_and_original_row_ids(self):
        rows=[[0,0],[0,0],[0,1],[1,0],[1,1],[1,0]];before=copy.deepcopy(rows)
        result=N['inspect'](rows)
        self.assertEqual(result['distinct_hypotheses'],4)
        self.assertEqual(result['witness'],((0,1),(((0,0),0),((0,1),2),((1,0),3),((1,1),4))))
        self.assertEqual(result['dimension'],2)
        self.assertEqual(rows,before)
        permuted=list(reversed(rows));other=N['inspect'](permuted)
        self.assertEqual(other['growth'],result['growth'])
        check_certificate(self,permuted,other)

    def test_empty_domain_and_single_function(self):
        result=N['inspect'](((),()))
        self.assertEqual(result['dimension'],0)
        self.assertEqual(result['growth'],(1,))
        self.assertEqual(result['witness'],((),(((),0),)))
        self.assertEqual(result['blockers'],())
        self.assertEqual(result['distinct_hypotheses'],1)
        rows=((0,1,0,1),)*10;result=N['inspect'](rows)
        self.assertEqual(result['dimension'],0)
        self.assertEqual(result['growth'],(1,)*5)
        check_certificate(self,rows,result)

    def test_geometric_witnesses_and_convexity_obstructions(self):
        points=((0,0),(2,0),(0,2))
        for labels in product((0,1),repeat=3):
            # Solve values at the three vertices directly: no coefficient search.
            c=2*labels[0]-1;a=labels[1]-labels[0];b=labels[2]-labels[0]
            scores=tuple(a*x+b*y+c for x,y in points)
            self.assertEqual(scores,tuple(2*y-1 for y in labels))
        # Every affine score respects midpoint averaging, including exact boundary zero.
        for a,b,c in product(range(-2,3),repeat=3):
            line=(c,a+c,2*a+c)
            self.assertEqual(2*line[1],line[0]+line[2])
            self.assertNotEqual(tuple(int(v>=0) for v in line),(1,0,1))
            square=(c,a+c,a+b+c,b+c)
            self.assertEqual(square[0]+square[2],square[1]+square[3])
            self.assertNotEqual(tuple(int(v>=0) for v in square),(1,0,1,0))

    def test_parameter_count_encoding_and_monotonicity(self):
        for n in range(5):
            rows=tuple(tuple((q>>x)&1 for x in range(n)) for q in range(1<<n))
            self.assertEqual(N['inspect'](rows)['dimension'],n)
        small=N['inspect'](N['thresholds'](4));large=N['inspect'](N['intervals'](4))
        self.assertLessEqual(small['dimension'],large['dimension'])
        self.assertTrue(all(a<=b for a,b in zip(small['growth'],large['growth'])))

    def test_missing_label_and_wrong_quantifiers(self):
        result=N['inspect'](N['thresholds'](2))
        self.assertEqual(result['blockers'],(((0,1),(1,0)),))
        # Correlated/repeated columns cannot carry arbitrary independent labels.
        result=N['inspect'](((0,0),(1,1)))
        self.assertEqual(result['dimension'],1)
        self.assertEqual(result['blockers'],(((0,1),(0,1)),))

    def test_invalid_inputs(self):
        for raw in ((),[],((0,),()),((0,2),),((True,0),),((0.,1),),'01',(None,),((0,None),)):
            with self.assertRaises(ValueError):N['inspect'](raw)
        for value in (-1,True,2.0,'2'):
            for name in ('thresholds','intervals'):
                with self.assertRaises(ValueError):N[name](value)

    def test_bilingual_code_equations_and_output(self):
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
