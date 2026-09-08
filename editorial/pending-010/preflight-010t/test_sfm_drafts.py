import json,re,unittest
from pathlib import Path
import numpy as np
import sfm
ROOT=Path(__file__).resolve().parents[3]
FOLDER=ROOT/'editorial/pending-010/structure-from-motion'


class SfMDraftChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body={l:(FOLDER/f'{l}.mdx').read_text() for l in ['en','zh']}
        cls.meta=json.loads((FOLDER/'metadata.json').read_text())['structure-from-motion']

    def test_bilingual_anchors_formulas_code_and_answers(self):
        for locale,s in self.body.items():
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',s,re.S),[(Path(__file__).parent/'sfm.py').read_text().rstrip()])
            self.assertEqual(s.count('<strong>答案：</strong>' if locale=='zh' else '<strong>Answer:</strong>'),4)
            self.assertNotIn('INSERT_',s)
        a=re.findall(r'\$\$(.*?)\$\$',self.body['en'],re.S)
        self.assertEqual(len(a),15);self.assertEqual(a,re.findall(r'\$\$(.*?)\$\$',self.body['zh'],re.S))

    def test_source_definitions_and_catalogue_ids(self):
        sources=self.meta['sources'];self.assertEqual(len(sources),4)
        catalogue={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(self.meta['prerequisites']+self.meta['related'])<=catalogue)
        for locale,s in self.body.items():
            front=json.loads(s.split('---\n')[1]);self.assertEqual(set(front['sources']),{r['id'] for r in sources})
            prose=re.sub(r'```.*?```|\$\$.*?\$\$','',s,flags=re.S)
            defs=dict(re.findall(r'^\[([^\]]+)\]: (\S+)$',prose,re.M));uses=set(re.findall(r'\[[^\]\n]+\]\[([^\]]+)\]',prose))
            self.assertEqual(set(defs),uses);self.assertEqual(set(defs.values()),{r['url'] for r in sources})

    def test_actual_output_and_missing_residual_example(self):
        actual=json.loads(json.dumps(sfm.demo()))
        saved=json.loads((Path(__file__).parent/'sfm-output.json').read_text());self.assertEqual(actual,saved)
        for s in self.body.values():self.assertEqual(json.loads(re.findall(r'```json\n(.*?)\n```',s,re.S)[0]),saved)
        self.assertEqual(saved['bundle_observations'],20*3-3)
        self.assertEqual(2*saved['bundle_observations']+1,115)
        self.assertEqual(saved['wrong_matches_retained'],0)

    def test_displayed_projection_jacobian_with_nonzero_skew(self):
        q=np.array([.7,-.3,4.]);fx,fy,skew=650.,800.,31.
        k=np.array([[fx,skew,321],[0,fy,242],[0,0,1.]])
        x,y,z=q;written=np.array([[fx/z,skew/z,-(fx*x+skew*y)/z**2],[0,fy/z,-fy*y/z**2]])
        h=1e-6;numerical=np.zeros((2,3))
        for i in range(3):
            v=np.eye(3)[i]*h;a=k@(q+v);b=k@(q-v);numerical[:,i]=(a[:2]/a[2]-b[:2]/b[2])/(2*h)
        np.testing.assert_allclose(written,numerical,atol=3e-8)

    def test_normalization_uses_mean_distance_not_rms(self):
        p=np.array([[1.,1],[2,4],[9,3],[4,8]])
        normalized,t=sfm.center_scale(p)
        np.testing.assert_allclose(normalized.mean(axis=0),0,atol=1e-15)
        self.assertAlmostEqual(np.linalg.norm(normalized,axis=1).mean(),np.sqrt(2))
        self.assertGreater(np.sqrt(np.mean(np.sum(normalized**2,axis=1))),np.sqrt(2))
        np.testing.assert_allclose((np.c_[p,np.ones(4)]@t.T)[:,:2],normalized)


if __name__=='__main__':unittest.main()
