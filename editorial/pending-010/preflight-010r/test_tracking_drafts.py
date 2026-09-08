"""Run existing independent calculations against the complete manuscript code."""
from pathlib import Path
import json,re,sys,types,unittest
import numpy as np
import test_tracking as numerical

ROOT=Path(__file__).resolve().parents[3]
FOLDER=ROOT/'editorial/pending-010/object-tracking'

def read(locale):return (FOLDER/f'{locale}.mdx').read_text()
def blocks(text,kind):return re.findall(r'```'+kind+r'\n(.*?)\n```',text,re.S)
api=types.ModuleType('tracking_draft_example');sys.modules[api.__name__]=api
exec(blocks(read('en'),'python')[0],api.__dict__)
numerical.m=api

class DraftTests(unittest.TestCase):
    def test_full_bilingual_technical_contract(self):
        en,zh=read('en'),read('zh')
        for kind in ['python','text']:
            self.assertEqual(len(blocks(en,kind)),1)
            self.assertEqual(blocks(en,kind),blocks(zh,kind))
        for pattern in [r'\$\$(.*?)\$\$',r'^\[([a-z0-9-]+)\]: (https://\S+)$',r'\]\[([a-z0-9-]+)\]']:
            self.assertEqual(re.findall(pattern,en,re.S|re.M),re.findall(pattern,zh,re.S|re.M))
        for text in [en,zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z0-9-]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$',text,re.S)),12)
            exercise=text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ',exercise,re.M)),4)
            self.assertEqual(exercise.count('<strong>'),4)
            refs=dict(re.findall(r'^\[([a-z0-9-]+)\]: (https://\S+)$',text,re.M))
            self.assertEqual(len(refs),22)
            used=set(re.findall(r'\]\[([a-z0-9-]+)\]',re.sub(r'```.*?```','',text,flags=re.S)))
            self.assertEqual(used,set(refs))
            self.assertNotIn('@@',text)

    def test_printed_output_and_preflight_program_are_exact(self):
        text=read('en')
        self.assertEqual(blocks(text,'python')[0],(Path(__file__).parent/'tracking.py').read_text().rstrip())
        actual=api.demo();expected=json.loads(blocks(text,'text')[0])
        def compare(a,b):
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys())
                for k in a:compare(a[k],b[k])
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b))
                for x,y in zip(a,b):compare(x,y)
            elif a is None or isinstance(a,(str,bool)):self.assertEqual(a,b)
            else:np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
        compare(actual,expected)
        self.assertEqual(expected,json.loads((Path(__file__).parent/'output.json').read_text()))

    def test_computed_diagrams_and_responsive_bindings(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/vision/object-tracking'
        data=json.loads((folder/'data.json').read_text());actual=api.demo()
        def compare(a,b):
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys())
                for key in a:compare(a[key],b[key])
            elif isinstance(a,(list,tuple)):
                self.assertEqual(len(a),len(b))
                for x,y in zip(a,b):compare(x,y)
            elif a is None:self.assertIsNone(b)
            else:np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
        for key,value in actual.items():compare(data[key],value)
        self.assertEqual(data['identity_rows'],[[1,1,2,2],[2,2,1,1]])
        np.testing.assert_allclose(data['cyclic_search'],np.roll(data['cyclic_template'],2))
        np.testing.assert_allclose(data['cyclic_response'],api.kernel_shift_response(data['cyclic_template'],data['cyclic_search'],np.eye(8)[0]))
        for locale in ['en','zh']:
            self.assertIn(f'/{locale}-mobile.svg',read(locale));self.assertIn(f'/{locale}.svg',read(locale))
            for suffix,w,h in [('',960,760),('-mobile',320,1150)]:
                path=folder/(locale+suffix+'.svg');tree=ET.parse(path).getroot()
                self.assertEqual(tree.attrib['viewBox'],f'0 0 {w} {h}')
                strings=' '.join(tree.itertext())
                for value in ['0.7500','0.5000','0.5774','0.9020','6']:
                    self.assertIn(value,strings)

    def test_metadata_sources_objectives_and_aliases(self):
        data=json.loads((FOLDER/'metadata.json').read_text())['object-tracking']
        registry=json.loads((FOLDER/'sources.json').read_text())
        sources={s['id']:s for s in data['sources']}
        self.assertEqual(len(sources),22)
        self.assertEqual(sources,{s['id']:s for s in registry.values()})
        self.assertEqual(set(sources),{s['source'] for s in data['sourceChecks']})
        catalogue={r.split('|')[0] for r in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in r}
        self.assertTrue(set(data['prerequisites']+data['related'])<=catalogue)
        self.assertNotIn('object-tracking',data['prerequisites'])
        self.assertEqual(len(data['objectives']),4)
        self.assertEqual(data['quiz']['answer'],0)
        self.assertIn('HOTA',data['aliases'])
        for locale in ['en','zh']:
            header=json.loads(read(locale).split('---',2)[1])
            self.assertEqual(header['topic'],'object-tracking');self.assertEqual(header['locale'],locale)
            self.assertEqual(header['review'],'written')
            self.assertEqual(set(header['sources']),set(sources))
        existing=(ROOT/'src/data/sources.ts').read_text()
        self.assertTrue(all(('"'+s+'"') not in existing for s in sources))

    def test_events_unique_and_within_cutoff(self):
        data=json.loads((FOLDER/'metadata.json').read_text())['object-tracking'];events=data['timeline']
        self.assertEqual(len(events),7);self.assertEqual(len({row[1] for row in events}),7)
        sources={s['id'] for s in data['sources']}
        for row in events:
            self.assertEqual(row[0],int(row[9][:4]));self.assertLessEqual(row[9],'2026-09-04')
            self.assertEqual(row[6],['object-tracking']);self.assertTrue(set(row[7])<=sources)
            self.assertNotIn('"'+row[1]+'"',(ROOT/'src/data/timeline.ts').read_text())

    def test_protocol_limits_and_failures_remain_explicit(self):
        en,zh=read('en'),read('zh')
        for fragment in ['9.4877','track_thresh+0.1','19','None','0.57735','342'][:-1]:
            self.assertIn(fragment,en);self.assertIn(fragment,zh)
        self.assertIn('not a drop-in replacement',en)
        self.assertIn('不能直接替换',zh)
        self.assertIn('no identity switch',en)
        self.assertIn('没有发生身份切换',zh)
        self.assertIn('not a tiny reproduction of SiamFC',en)
        self.assertIn('不能称为小型SiamFC',zh)

if __name__=='__main__':
    loader=unittest.TestLoader();suite=unittest.TestSuite([loader.loadTestsFromModule(numerical),loader.loadTestsFromTestCase(DraftTests)])
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    sys.exit(not result.wasSuccessful())
