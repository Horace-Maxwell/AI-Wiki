import json,re,unittest
from pathlib import Path
import numpy as np
import points
ROOT=Path(__file__).resolve().parents[3]
FOLDER=ROOT/'editorial/pending-010/point-clouds'


class PointDraftChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body={l:(FOLDER/f'{l}.mdx').read_text() for l in ['en','zh']}
        cls.meta=json.loads((FOLDER/'metadata.json').read_text())['point-clouds']

    def test_bilingual_anchors_formulas_and_full_program(self):
        expected=['intuition','theory','implementation','limitations','exercises','research']
        for lang,s in self.body.items():
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',s),expected)
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',s,re.S),[(ROOT/'editorial/pending-010/preflight-010t/points.py').read_text().rstrip()])
            self.assertNotIn('INSERT_',s)
            self.assertEqual(s.count('<strong>答案：</strong>' if lang=='zh' else '<strong>Answer:</strong>'),4)
        en=re.findall(r'\$\$(.*?)\$\$',self.body['en'],re.S)
        self.assertGreaterEqual(len(en),14)
        self.assertEqual(en,re.findall(r'\$\$(.*?)\$\$',self.body['zh'],re.S))

    def test_metadata_references_and_catalogue_relations(self):
        catalogue={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(self.meta['prerequisites']+self.meta['related'])<=catalogue)
        sources=self.meta['sources'];self.assertEqual(len(sources),len({s['id'] for s in sources}))
        self.assertEqual(len(sources),11)
        for lang,s in self.body.items():
            front=json.loads(s.split('---\n')[1]);self.assertEqual(set(front['sources']),{v['id'] for v in sources})
            definitions=dict(re.findall(r'^\[([^\]]+)\]: (\S+)$',s,re.M))
            uses=set(re.findall(r'\[[^\]\n]+\]\[([^\]]+)\]',s))
            self.assertEqual(set(definitions),uses)
            self.assertEqual(set(definitions.values()),{v['url'] for v in sources})

    def test_bilingual_actual_output_and_denominators(self):
        saved=json.loads((Path(__file__).parent/'points-output.json').read_text());actual=points.demo()
        self.assertEqual(saved,actual)
        summary={k:v for k,v in saved.items() if k!='training_losses'}
        for lang,s in self.body.items():
            self.assertEqual(json.loads(re.findall(r'```json\n(.*?)\n```',s,re.S)[0]),summary)
        self.assertEqual(actual['test']['part_accuracy']*16*24,351)
        self.assertEqual(actual['test']['axis_variance_baseline_accuracy'],actual['test']['object_accuracy'])

    def test_objective_and_pooling_example(self):
        _,pool=points.max_pool(np.array([[1.,3],[1,2],[0,3]]))
        np.testing.assert_array_equal(pool*np.array([4.,6]),[[2,3],[2,0],[0,3]])
        self.assertIn('January 24, 2018',self.body['en'])
        self.assertIn('2018 年 1 月 24 日',self.body['zh'])
        self.assertNotIn('January 23, 2018',self.body['en'])


if __name__=='__main__':unittest.main()
