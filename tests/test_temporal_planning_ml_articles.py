from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'temporal-planning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class TemporalPlanningTests(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'example'};exec(program(),self.m)
        self.T=self.m['Task'];self.cap={'machine':1,'bench':1}
        self.tasks=[self.T('A',3,'machine'),self.T('inspect-A',2,'bench',('A',)),self.T('B',4,'machine')]
    def test_optimum_has_independent_load_and_chain_bound(self):
        value,starts=self.m['solve'](self.tasks,9,self.cap)
        self.assertEqual(value,max(3+4,3+2));self.assertEqual(starts,{'A':0,'inspect-A':3,'B':3})
    def test_family_matches_analytic_optimum(self):
        for a in range(1,4):
            for b in range(1,4):
                for inspection in range(1,3):
                    tasks=[self.T('A',a,'machine'),self.T('I',inspection,'bench',('A',)),self.T('B',b,'machine')]
                    self.assertEqual(self.m['solve'](tasks,8,self.cap)[0],max(a+b,a+inspection))
    def test_capacity_and_horizon(self):
        self.assertEqual(self.m['solve'](self.tasks,9,{'machine':2,'bench':1})[0],5)
        self.assertIsNone(self.m['solve'](self.tasks,6,self.cap))
    def test_checker_rejects_overlap_and_early_inspection(self):
        self.assertFalse(self.m['check_schedule'](self.tasks,{'A':0,'inspect-A':3,'B':2},9,self.cap))
        self.assertFalse(self.m['check_schedule'](self.tasks,{'A':0,'inspect-A':2,'B':3},9,self.cap))
        self.assertFalse(self.m['check_schedule'](self.tasks,{'A':0},9,self.cap))
    def test_bad_predecessor_start_is_rejected_before_arithmetic(self):
        tasks=[self.T('I',1,'bench',('A',)),self.T('A',1,'machine')]
        self.assertFalse(self.m['check_schedule'](tasks,{'I':1,'A':'bad'},3,self.cap))
    def test_empty_and_cycle(self):
        self.assertEqual(self.m['solve']([],0,{}),(0,{}))
        tasks=[self.T('A',1,'machine',('B',)),self.T('B',1,'machine',('A',))]
        self.assertIsNone(self.m['solve'](tasks,3,self.cap))
    def test_bad_model_rejected(self):
        for tasks,h,c in [([self.T('A',0,'machine')],3,self.cap),([self.T('A',1,'machine',('missing',))],3,self.cap),(self.tasks,True,self.cap),(self.tasks,9,{'machine':0,'bench':1}),([self.T('A',1,'machine'),self.T('A',1,'machine')],3,self.cap)]:
            with self.assertRaises(ValueError):self.m['solve'](tasks,h,c)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
