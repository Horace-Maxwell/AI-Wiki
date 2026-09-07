from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'mixed-precision.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestMixedPrecision(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_underflow_and_rescue(self):
        import numpy as np
        raw,rescued,late=self.ns['small_gradient']();self.assertEqual(raw,0);self.assertEqual(late,0);self.assertEqual(rescued,2**-26)
        self.assertEqual(float(np.nextafter(np.float16(0),np.float16(1))),2**-24)
        self.assertEqual(float(np.float16(3*2**-26)),2**-24)
    def test_master_accumulation(self):
        n=self.ns;self.assertEqual(n['master_updates'](),(1.,.9921875,.9921875));self.assertEqual(n['master_updates'](0),(1.,1.,1.))
        for count in (1,8,32,128):self.assertEqual(n['master_updates'](count)[1],1-count*2**-13)
        with self.assertRaises(ValueError):n['master_updates'](-1)
    def test_skip_state_and_forward_overflow(self):
        import numpy as np
        attempts=self.ns['retry_update']();self.assertEqual(attempts,[(256,False,1.),(128,False,1.),(64,True,.5)])
        self.assertEqual(sum(row[1] for row in attempts),1)
        with np.errstate(over='ignore'):self.assertTrue(np.isinf(np.float16(500)*np.float16(500)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
