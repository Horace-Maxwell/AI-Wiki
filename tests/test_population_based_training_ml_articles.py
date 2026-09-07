from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'population-based-training.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class TestPopulationBasedTraining(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns={"__name__":"chapter_test"};exec(program(),cls.ns)
    def test_literal_first_round(self):
        n=self.ns;F=n['F'];first,mid,end=n['train']()
        self.assertEqual([w['state']['w'] for w in first],[F(1621,8000),F(193,500),F(281,250)])
        self.assertEqual(mid[0]['state']['v'],F(71,250));self.assertEqual(mid[0]['rate'],F(12,25))
        self.assertEqual(end[0]['state']['w'],F(1048341792,1000000000))
    def test_copy_isolation_and_optimizer_continuation(self):
        from copy import deepcopy
        n=self.ns;first,mid,end=n['train']();donor=deepcopy(first[2]);child=deepcopy(first[0]);n['exploit'](child,donor)
        self.assertEqual(child['cost'],3);self.assertEqual(child['id'],0);self.assertIsNot(child['state'],donor['state'])
        reset=deepcopy(child);reset['state']['v']=n['F'](0);before=deepcopy(donor)
        n['step'](child);n['step'](reset);self.assertNotEqual(child['state']['w'],reset['state']['w']);self.assertEqual(donor,before)
        with self.assertRaises(ValueError):n['exploit'](child,child)
    def test_equal_resource_budget_and_control(self):
        n=self.ns;control=n['train'](False)[2];pbt=n['train'](True)[2]
        for end in (control,pbt):self.assertEqual(sum(w['cost'] for w in end),18)
        self.assertEqual(control[2]['state']['w'],n['F'](1085444,1000000))
        self.assertLess(min(map(n['loss'],pbt)),min(map(n['loss'],control)))

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
