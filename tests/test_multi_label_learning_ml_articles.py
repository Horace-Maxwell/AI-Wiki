from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'multi-label-learning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class MultiLabelTests(unittest.TestCase):
    def setUp(self):self.ns={'__name__':'test'};exec(program(),self.ns)
    def test_fitted_baseline_and_exact_metrics(self):
        from fractions import Fraction as F
        train=[[1,1,0],[1,1,0],[1,0,0],[0,1,0],[0,0,1],[0,0,0]];truth=[[1,1,0],[1,0,0],[0,0,1],[0,0,0]]
        p=self.ns['fit_constant_relevance'](train);self.assertEqual(p,[F(1,2),F(1,2),F(1,4)])
        pred=self.ns['predict_constant'](p,4);self.assertEqual(pred,[[1,1,0]]*4)
        self.assertEqual(self.ns['metrics'](truth,pred),dict(hamming=F(1,2),subset_accuracy=F(1,4),micro_f1=F(1,2),macro_f1=F(16,45)))
        self.assertEqual(self.ns['metrics'](truth,[[0]*3]*4)['hamming'],F(1,3))
    def test_absent_labels_thresholds_and_loss_difference(self):
        from fractions import Fraction as F
        m=self.ns['metrics']([[0,0]],[[0,0]]);self.assertEqual(m,dict(hamming=0,subset_accuracy=1,micro_f1=0,macro_f1=0))
        self.assertEqual(self.ns['predict_constant']([F(1,2)],1,F(1,2)),[[1]])
        self.assertEqual(self.ns['predict_constant']([F(1,2)],1,F(3,4)),[[0]])
        joint={(0,0):F(2,5),(1,1):F(7,20),(1,0):F(1,4)}
        marginal=tuple(int(sum(p*y[j] for y,p in joint.items())>F(1,2)) for j in range(2))
        self.assertEqual(marginal,(1,0));self.assertEqual(max(joint,key=joint.get),(0,0))
    def test_invalid_contracts(self):
        for labels in [[],[[]],[[1],[1,0]],[[True]],[[None]],[[2]]]:
            with self.assertRaises(ValueError):self.ns['fit_constant_relevance'](labels)
        with self.assertRaises(ValueError):self.ns['fit_constant_relevance']([[1]],alpha=0)
        with self.assertRaises(ValueError):self.ns['metrics']([[1]],[[1,0]])
        with self.assertRaises(ValueError):self.ns['predict_constant']([1],True)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
