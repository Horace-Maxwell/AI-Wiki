"""Independent integer-ranking and pre-retention checks for original CBR example."""
from pathlib import Path
from fractions import Fraction
from itertools import product,combinations,permutations
from copy import deepcopy
import runpy,random,unittest
import re
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'case-based-reasoning.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
N={'__name__':'checked_example'}
exec(CODE,N)


def verify(rows,query,radius,result):
    pages,color,flow=query
    keys={r[0]:(4*abs(pages-r[1])+100*int(color!=r[2]),r[0]) for r in rows if r[3]==flow}
    lookup={r[0]:r for r in rows}
    assert {v[1] for v in result['ranked']}==set(keys)
    assert len(result['ranked'])==len(keys)
    for at,(distance,cid,estimate,source) in enumerate(result['ranked']):
        r=lookup[cid]
        assert distance*400==keys[cid][0]
        assert estimate.numerator*r[1]==estimate.denominator*r[4]*pages
        assert source==r[5]
        assert all(keys[earlier[1]]<keys[cid] for earlier in result['ranked'][:at])
    best=[cid for cid,key in keys.items() if all(key<=other for other in keys.values())]
    if not best:assert result['status']=='no-compatible-case'
    else:
        cid=best[0]
        if keys[cid][0]>400*radius:assert result['status']=='outside-radius'
        else:
            assert result['status']=='proposed' and result['chosen']==cid
            assert result['estimate']==result['ranked'][0][2]
    if result['status']!='proposed':
        assert all(result[k] is None for k in ('estimate','chosen','distance','source'))


class CaseBasedArticleTests(unittest.TestCase):
    def test_main_example_and_tied_alternative(self):
        r=N['propose'](N['CASES'],N['QUERY']);verify(N['CASES'],N['QUERY'],Fraction(1,2),r)
        self.assertEqual([(x[0],x[1],x[2]) for x in r['ranked']],[(Fraction(2,5),'A',36),(Fraction(2,5),'C',33),(Fraction(9,20),'B',60)])
        self.assertEqual(r['chosen'],'A');self.assertEqual(r['estimate'],36)
        new,audit=N['record_observation'](N['CASES'],N['QUERY'],'E',38,'log-E')
        self.assertEqual(audit['absolute_error'],2);self.assertEqual(len(new),5)
        self.assertEqual(N['propose'](new,N['QUERY'])['estimate'],38)

    def test_small_inputs_against_integer_order_constraints(self):
        profiles=list(product((1,50,100),(False,True),('flatbed','sheet-fed')))
        self.runs=0
        for a,b in combinations(profiles,2):
            rows=(('A',*a,17,'x'),('B',*b,31,'y'))
            for query in profiles:
                for radius in (0,Fraction(1,4),Fraction(1,2),1,2,100):
                    verify(rows,query,radius,N['propose'](rows,query,radius));self.runs+=1
        self.assertEqual(self.runs,4752)

    def test_order_input_copy_and_exact_large_numbers(self):
        for rows in permutations(N['CASES']):self.assertEqual(N['propose'](rows,N['QUERY']),N['propose'](N['CASES'],N['QUERY']))
        rows=[list(r) for r in N['CASES']];query=list(N['QUERY']);saved=deepcopy((rows,query))
        r=N['propose'](rows,query);self.assertEqual((rows,query),saved)
        big=10**200;row=('big',big,False,'flatbed',big+1,'exact');q=(big+1,False,'flatbed')
        result=N['propose']([row],q);verify([row],q,1,result)
        self.assertEqual(result['estimate'],Fraction((big+1)**2,big))

    def test_radius_is_inclusive_and_context_is_hard(self):
        rows=N['CASES'];q=N['QUERY']
        self.assertEqual(N['propose'](rows,q,Fraction(2,5))['status'],'proposed')
        self.assertEqual(N['propose'](rows,q,Fraction(39,100))['status'],'outside-radius')
        self.assertEqual(N['propose'](rows,(120,False,'drum'))['status'],'no-compatible-case')
        self.assertEqual(N['propose']([],q)['ranked'],())
        self.assertEqual(N['propose'](rows,(120,False,'sheet-fed'))['estimate'],8)

    def test_retention_uses_actual_outcome_and_previous_memory(self):
        rng=random.Random(902);rows=();audits=[]
        for i in range(100):
            q=(rng.randrange(1,201),bool(rng.randrange(2)),rng.choice(('flatbed','sheet-fed')))
            actual=rng.randrange(1,101);before=N['propose'](rows,q)
            new,audit=N['record_observation'](rows,q,f'case-{i:03d}',actual,f'log-{i}')
            self.assertEqual(audit['proposal'],before);self.assertEqual(new[:-1],rows)
            self.assertEqual(new[-1][4],actual);self.assertEqual(audit['source'],f'log-{i}')
            self.assertEqual(audit['absolute_error'],None if before['estimate'] is None else abs(before['estimate']-actual))
            audits.append(audit);rows=new
        self.assertEqual(len(rows),100);self.assertIsNone(audits[0]['absolute_error'])

    def test_retaining_after_abstention_does_not_impute_zero_error(self):
        new,a=N['record_observation']((),(10,False,'new-flow'),'first',7,'observed')
        self.assertEqual(a['proposal']['status'],'no-compatible-case');self.assertIsNone(a['absolute_error'])
        self.assertEqual(N['propose'](new,(10,False,'new-flow'),0)['estimate'],7)
        r=N['propose'](new,(1000,False,'new-flow'),0);self.assertEqual(r['status'],'outside-radius')
        newer,a=N['record_observation'](new,(1000,False,'new-flow'),'far',25,'far-log',0)
        self.assertIsNone(a['absolute_error']);self.assertEqual(newer[-1][4],25)

    def test_invalid_and_duplicate_inputs_are_not_silently_skipped(self):
        valid=('A',20,False,'flatbed',5,'log')
        failures=[lambda:N['propose'](set(),(1,False,'f')),lambda:N['propose']([valid,valid],(1,False,'f')),
                  lambda:N['propose']([valid,('X',-1,False,'ignored',4,'log')],(20,False,'flatbed'))]
        for i,v in [(0,''),(1,True),(1,0),(2,1),(3,None),(4,0),(4,1.2),(5,'')]:
            row=list(valid);row[i]=v;failures.append(lambda row=row:N['propose']([row],(20,False,'flatbed')))
        for q in [(0,False,'f'),(1,0,'f'),(1,False,''),(1,False),None]:failures.append(lambda q=q:N['propose']([],q))
        for radius in (True,-1,.5,'1/2',None):failures.append(lambda radius=radius:N['propose']([],(1,False,'f'),radius))
        failures.extend([lambda:N['record_observation']([valid],(20,False,'flatbed'),'A',6,'log2'),lambda:N['record_observation']([],(20,False,'flatbed'),'B',6,'')])
        for f in failures:
            with self.assertRaises(ValueError):f()

    def test_similarity_and_memorization_do_not_prove_accuracy(self):
        # Constant setup overhead breaks the proportional-time adaptation.
        rows=(('A',50,False,'flatbed',20,'fixed-overhead'),)
        predicted=N['propose'](rows,(100,False,'flatbed'))['estimate']
        self.assertEqual(predicted,40);self.assertNotEqual(predicted,10+100//5)
        # Conflicting outcomes at distance zero are not resolved by provenance alone.
        new,audit=N['record_observation'](rows,(50,False,'flatbed'),'B',50,'repeat')
        self.assertEqual(audit['absolute_error'],30)
        self.assertEqual(N['propose'](new,(50,False,'flatbed'))['estimate'],20)
        self.assertEqual(new[-1][4],50)

    def test_bilingual_code_formulas_and_sections(self):
        import re,json
        docs=DOCS
        for d in docs:
            self.assertEqual(json.loads(d.split('---',2)[1])['review'],'checked')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',d),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',d)),4)
            self.assertEqual(re.search(r'```python\n(.*?)\n```',d,re.S)[1],CODE.rstrip())
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        self.assertEqual(re.findall(r'```[^\n]*\n(.*?)\n```',docs[0],re.S),re.findall(r'```[^\n]*\n(.*?)\n```',docs[1],re.S))

if __name__=='__main__':unittest.main()
