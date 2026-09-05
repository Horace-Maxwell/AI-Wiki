import contextlib
import io
import random
import re
import unittest
from fractions import Fraction
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'dataframes.mdx').read_text()


def code():
    return re.search(r'```python\n(.*?)\n```', article_text('en'), re.S)[1]


def frames(rows=(), lookup=()):
    return (pd.DataFrame({
        'scan_id': pd.array([r[0] for r in rows], dtype='string'),
        'station': pd.array([r[1] for r in rows], dtype='string'),
        'pages': pd.array([r[2] for r in rows], dtype='Int64')}),
        pd.DataFrame({
        'station': pd.array([r[0] for r in lookup], dtype='string'),
        'zone': pd.array([r[1] for r in lookup], dtype='string')}))


def plain_rows(frame):
    return [tuple(None if pd.isna(v) else v for v in row)
            for row in frame.itertuples(index=False, name=None)]


def scalar_report(rows, lookup):
    # Python records and exact rational means: no pandas join or aggregation.
    zones = dict(lookup)
    accepted, rejected, buckets = [], [], {}
    for scan_id, station, pages in rows:
        if station in zones:
            zone = zones[station]
            accepted.append((scan_id, station, pages, zone))
            buckets.setdefault(zone, []).append(pages)
        else:
            reason = 'missing_station' if station is None else 'unknown_station'
            rejected.append((scan_id, station, pages, reason))
    summary = []
    for zone, values in sorted(buckets.items()):
        known = [v for v in values if v is not None]
        total = sum(known) if known else None
        mean = float(Fraction(total, len(known))) if known else None
        summary.append((zone, len(values), len(known), total, mean))
    return {'accepted': accepted, 'rejected': rejected, 'summary': summary}


class DataframeArticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = {'__name__': 'article_example'}
        exec(code(), cls.ns)

    def compare(self, rows, lookup):
        result = self.ns['summarize_scans'](*frames(rows, lookup))
        expected = scalar_report(rows, lookup)
        self.assertEqual(set(result), set(expected))
        for name in result:
            self.assertEqual(plain_rows(result[name]), expected[name])
            self.assertEqual(result[name].index.tolist(), list(range(len(result[name]))))
        self.assertEqual(result['accepted'].columns.tolist(), ['scan_id','station','pages','zone'])
        self.assertEqual(result['rejected'].columns.tolist(), ['scan_id','station','pages','reason'])
        self.assertEqual(result['summary'].columns.tolist(), ['zone','jobs','measured','observed_pages','mean_pages'])
        self.assertEqual(str(result['accepted']['pages'].dtype), 'Int64')
        self.assertEqual(str(result['rejected']['pages'].dtype), 'Int64')
        self.assertEqual(str(result['summary']['observed_pages'].dtype), 'Int64')
        self.assertEqual(str(result['summary']['mean_pages'].dtype), 'Float64')
        self.assertEqual(len(result['accepted'])+len(result['rejected']), len(rows))
        self.assertEqual(sum(result['summary']['jobs']), len(result['accepted']))
        self.assertTrue((result['summary']['measured'] <= result['summary']['jobs']).all())
        return result

    def test_scalar_records_reference(self):
        rng = random.Random(206)
        for trial in range(24):
            rows = [(f's{i}', rng.choice(['n','s','e','gone',None]),
                     rng.choice([None,0,1,7,1000000])) for i in range(trial % 10)]
            lookup = [('n','A'),('s','B'),('e','A' if trial % 2 else 'C')]
            self.compare(rows, lookup)

    def test_missing_zero_empty_and_unused_zones(self):
        for values in ([None,None],[0,None],[0,0],[1,2]):
            self.compare([(f's{i}','n',v) for i,v in enumerate(values)], [('n','A'),('unused','Z')])
        self.compare([], [])
        self.compare([], [('n','A')])
        self.compare([('s1','n',10),('s2',None,None)], [])
        self.compare([('s1','n',10),('s2','s',20)], [('n','A'),('s','A')])

    def test_order_labels_and_input_ownership(self):
        rows = [('s1','s',3),('s2','n',None),('s3',None,7),('s4','gone',0)]
        lookup = [('n','B'),('s','A')]
        a,b=frames(rows,lookup)
        a.index=['duplicate']*4; b.index=[17,17]
        ac,bc=a.copy(deep=True),b.copy(deep=True)
        out=self.ns['summarize_scans'](a,b)
        self.assertEqual({k:plain_rows(v) for k,v in out.items()},scalar_report(rows,lookup))
        assert_frame_equal(a,ac); assert_frame_equal(b,bc)
        out['accepted'].loc[0,'pages']=123
        out['rejected'].loc[0,'station']='changed'
        assert_frame_equal(a,ac); assert_frame_equal(b,bc)
        reversed_result=self.compare(rows[::-1],lookup[::-1])
        self.assertEqual(plain_rows(reversed_result['summary']),scalar_report(rows,lookup)['summary'])

    def test_schema_and_value_validation(self):
        a,b=frames([('s','n',1)],[('n','A')])
        invalid=[None,[],a.assign(extra=1),a.drop(columns='pages'),a.rename(columns={'pages':'station'}),
                 a.assign(pages=a.pages.astype('int64')),a.assign(pages=a.pages.astype('Float64')),
                 a.assign(scan_id=a.scan_id.astype(object))]
        for bad in invalid:
            with self.assertRaises(ValueError): self.ns['summarize_scans'](bad,b)
        for rows in ([('s','n',-1)],[('s','n',1000001)],[('', 'n',1)],
                     [(None,'n',1)],[('s','n',1),('s','s',2)]):
            bad,_=frames(rows,[])
            with self.assertRaises(ValueError): self.ns['summarize_scans'](bad,b)
        for lookup in ([(None,'A')],[('','A')],[('n',None)],[('n','')]):
            _,bad=frames([],lookup)
            with self.assertRaises(ValueError): self.ns['summarize_scans'](a,bad)
        for side in (0,1):
            aa,bb=frames([(str(i),'n',1) for i in range(10001)] if side==0 else [],
                         [(str(i),'A') for i in range(10001)] if side==1 else [])
            with self.assertRaises(ValueError): self.ns['summarize_scans'](aa,bb)

    def test_cardinality_and_null_keys(self):
        a,b=frames([('s1','n',1),('s2','n',2)],[('n','A'),('n','B')])
        self.assertEqual(len(a.merge(b,on='station')),4)
        with self.assertRaises(pd.errors.MergeError): self.ns['summarize_scans'](a,b)
        # Right uniqueness is checked even when neither duplicate is used.
        _,b=frames([], [('unused','A'),('unused','B')])
        with self.assertRaises(pd.errors.MergeError): self.ns['summarize_scans'](a,b)
        na,nb=frames([('s',None,1)],[(None,'A')])
        self.assertEqual(len(na.merge(nb,on='station')),1)
        with self.assertRaises(ValueError): self.ns['summarize_scans'](na,nb)

    def test_labels_and_three_valued_comparison(self):
        left=pd.Series([10,20],index=['a','b'],dtype='Int64')
        right=pd.Series([1,2],index=['b','a'],dtype='Int64')
        self.assertEqual((left+right).to_dict(),{'a':12,'b':21})
        self.assertEqual((left.to_numpy()+right.to_numpy()).tolist(),[11,22])
        values=pd.Series([0,None,2],dtype='Int64')
        self.assertEqual(values.gt(0).fillna(False).tolist(),[False,False,True])
        self.assertEqual(values.isna().tolist(),[False,True,False])
        self.assertTrue(values.eq(pd.NA).isna().all())
        with self.assertRaises(TypeError): bool(pd.NA)

    def test_subtotal_bound(self):
        rows=[(str(i),'n',1000000) for i in range(10000)]
        result=self.ns['summarize_scans'](*frames(rows,[('n','A')]))
        self.assertEqual(plain_rows(result['summary']),[('A',10000,10000,10000000000,1000000.0)])

    def test_bilingual_code_output_and_structure(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(code(),re.search(r'```python\n(.*?)\n```',zh,re.S)[1])
        output=io.StringIO()
        with contextlib.redirect_stdout(output): exec(code(),{'__name__':'__main__'})
        self.assertEqual(len(output.getvalue().splitlines()),9)
        for lang,text in [('en',en),('zh',zh)]:
            expected=re.search(r'```text\n(.*?)\n```',text,re.S)[1]+'\n'
            self.assertEqual(output.getvalue(),expected)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<strong>Answer:</strong>' if lang=='en' else '<strong>答案：</strong>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':
    unittest.main()
