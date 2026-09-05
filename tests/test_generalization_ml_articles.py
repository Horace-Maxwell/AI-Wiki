"""Read article code once; use equiprobable tickets as a separate reference."""
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from math import lcm
import contextlib,copy,io,itertools,re,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'generalization.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]
N={'__name__':'tested'};exec(CODE,N)
STATS=dict(reports=0,tickets=0)


def tickets_reference(rows,predictions,sample):
    denominator=lcm(*(F(row[3]).denominator for row in rows))
    tickets=[];groups=sorted({g for g,_,_,_ in rows})
    for g,x,y,p in rows:tickets.extend([(g,x,y)]*int(F(p)*denominator))
    assert len(tickets)==denominator
    STATS['reports']+=1;STATS['tickets']+=len(tickets)
    group_counts=Counter(g for g,_,_ in tickets)
    incorrect=[(g,x,y) for g,x,y in tickets if predictions[x]!=y]
    group_wrong=Counter(g for g,_,_ in incorrect)
    sample_counts=Counter(g for g,_,_ in sample)
    sample_wrong=Counter(g for g,x,y in sample if predictions[x]!=y)
    risk=F(len(incorrect),len(tickets))
    empirical=F(sum(sample_wrong.values()),len(sample)) if sample else None
    by_group={g:dict(mass=F(group_counts[g],len(tickets)),
                    risk=F(group_wrong[g],group_counts[g]) if group_counts[g] else None,
                    count=sample_counts[g],empirical_risk=F(sample_wrong[g],sample_counts[g]) if sample_counts[g] else None) for g in groups}
    return dict(risk=risk,worst_group_risk=max(v['risk'] for v in by_group.values() if v['risk'] is not None),
                sample_size=len(sample),empirical_risk=empirical,
                gap=None if empirical is None else risk-empirical,groups=by_group)


class GeneralizationChecks(unittest.TestCase):
    def test_main_example(self):
        P,h=N['font_example']();sample=(('plain','left',0),('plain','right',1))*10
        result=N['assess'](P,h,sample)
        self.assertEqual(result,tickets_reference(P,h,sample))
        self.assertEqual(result['risk'],F(39,1000));self.assertEqual(result['gap'],F(39,1000))
        self.assertEqual(result['groups']['ornate']['risk'],F(2,5))
        self.assertIsNone(result['groups']['ornate']['empirical_risk'])
        self.assertEqual(result['worst_group_risk'],F(2,5))
        Q=N['remix'](P,{'plain':F(1,2),'ornate':F(1,2)})
        self.assertEqual(N['assess'](Q,h)['risk'],F(21,100))
        self.assertAlmostEqual(float(F(19,20)**20),0.3584859224085422)

    def test_small_ticket_reference(self):
        P,_=N['font_example']()
        for q in [F(0),F(1,4),F(1,2),F(3,4),F(1)]:
            table=N['remix'](P,{'plain':1-q,'ornate':q})
            support=[row[:3] for row in table if row[3]>0]
            for outputs in itertools.product((0,1),repeat=2):
                h=dict(zip(('left','right'),outputs))
                for sample in [(),tuple(support[::2])*2]:
                    self.assertEqual(N['assess'](table,h,sample),tickets_reference(table,h,sample))

    def test_zero_mass_is_not_zero_error(self):
        P,h=N['font_example']();plain=N['remix'](P,{'plain':1,'ornate':0})
        a=N['assess'](plain,h)
        self.assertIsNone(a['groups']['ornate']['risk'])
        self.assertEqual(a['worst_group_risk'],F(1,50))
        with self.assertRaises(ValueError):N['remix'](plain,{'plain':F(1,2),'ornate':F(1,2)})
        with self.assertRaises(ValueError):N['assess'](plain,h,(('ornate','left',0),))

    def test_changed_conditionals_need_new_distribution(self):
        P,h=N['font_example']();changed=[]
        for g,x,y,p in P:
            if g=='ornate':p=F(1,40)*(F(4,5) if h[x]!=y else F(1,5))
            changed.append((g,x,y,p))
        actual=N['assess'](changed,h)
        self.assertEqual(actual,tickets_reference(changed,h,()))
        self.assertEqual(actual['risk'],F(59,1000))
        unchanged=N['remix'](P,{'plain':F(19,20),'ornate':F(1,20)})
        self.assertEqual(N['assess'](unchanged,h)['risk'],F(39,1000))
        with self.assertRaises(ValueError):N['remix'](P,{'plain':0,'ornate':0,'new-style':1})

    def test_sample_multiplicity_and_gap_sign(self):
        P,h=N['font_example']()
        sample=(('plain','left',1),)*2+(('plain','left',0),)
        result=N['assess'](P,h,sample)
        self.assertEqual(result,tickets_reference(P,h,sample))
        self.assertEqual(result['sample_size'],3);self.assertEqual(result['empirical_risk'],F(2,3))
        self.assertLess(result['gap'],0)
        empty=N['assess'](P,h)
        self.assertIsNone(empty['empirical_risk']);self.assertIsNone(empty['gap'])
        perfect=(('only','x',0,F(1)),)
        self.assertEqual(N['assess'](perfect,{'x':0})['risk'],0)

    def test_duplicates_reordering_and_input_preservation(self):
        P,h=N['font_example']();rows=list(P);before=copy.deepcopy((rows,h))
        original=N['assess'](rows,h)
        split=[(g,x,y,p/2) for g,x,y,p in rows]*2
        self.assertEqual(N['assess'](list(reversed(split)),h),original)
        N['remix'](rows,{'plain':1,'ornate':0})
        self.assertEqual((rows,h),before)
        self.assertEqual(N['distribution'](split),N['distribution'](P))

    def test_invalid_contracts(self):
        P,h=N['font_example']()
        for rows in [None,[],[['g','x',0,1]],[('g','x',0,0.5)],[('g','x',True,1)],
                     [('g','x',0,-1)],[('g','x',0,2)],[('','x',0,1)],[(1,'x',0,1)]]:
            with self.assertRaises(ValueError):N['assess'](rows,{'x':0})
        for pred in [None,{'left':0},{'left':0,'right':True},{'left':0,'right':1,'extra':0}]:
            with self.assertRaises(ValueError):N['assess'](P,pred)
        for sample in [None,[['plain','left',0]],[('plain','left',True)],[('unknown','left',0)]]:
            with self.assertRaises(ValueError):N['assess'](P,h,sample)
        for weights in [None,{'plain':1},{'plain':0.5,'ornate':0.5},{'plain':1,'ornate':1}]:
            with self.assertRaises(ValueError):N['remix'](P,weights)

    def test_bilingual_code_output_and_structure(self):
        docs=[article_text(lang) for lang in ('en','zh')]
        expected=re.search(r'```text\n(.*?)\n```',docs[0],re.S)[1]+'\n'
        output=io.StringIO()
        with contextlib.redirect_stdout(output):exec(CODE,{'__name__':'__main__'})
        self.assertEqual(output.getvalue(),expected)
        for text in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',text,re.S)[1],CODE)
            self.assertEqual(re.search(r'```text\n(.*?)\n```',text,re.S)[1]+'\n',expected)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))

if __name__=='__main__':unittest.main()
