from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'common-sense-reasoning.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]


class CommonsenseTests(unittest.TestCase):
    def setUp(self):
        self.m={'__name__':'example'};exec(program(),self.m)
        self.e={'on_tray':True,'tray_moves':True}
    def test_two_worlds_and_unknown(self):
        compatible=self.m['worlds'](self.e)
        self.assertEqual(len(compatible),2)
        self.assertEqual({(w['held_fixed'],w['cup_moves']) for w in compatible},{(False,True),(True,False)})
        self.assertEqual(self.m['infer'](self.e)['status'],'unknown')
    def test_default_is_marked_and_retractable(self):
        result=self.m['infer'](self.e,True)
        self.assertEqual(result,{'status':'default','value':True,'assumptions':{'held_fixed':False}})
        self.assertEqual(self.m['infer']({**self.e,'held_fixed':True},True),{'status':'entailed','value':False,'assumptions':{}})
    def test_explicit_false_is_not_missing(self):
        self.assertEqual(self.m['infer']({**self.e,'held_fixed':False})['value'],True)
        self.assertEqual(self.m['infer']({},True)['status'],'unknown')
    def test_inconsistency_is_reported(self):
        with self.assertRaises(ValueError):self.m['infer']({**self.e,'held_fixed':True,'cup_moves':True})
    def test_reverse_query_obeys_declared_law(self):
        self.assertEqual(self.m['infer']({'cup_moves':True},query='held_fixed'),{'status':'entailed','value':False,'assumptions':{}})
    def test_entailed_answer_survives_compatible_added_information(self):
        import itertools
        names=self.m['VARIABLES']
        for values in itertools.product((None,False,True),repeat=4):
            evidence={k:v for k,v in zip(names,values) if v is not None}
            compatible=self.m['worlds'](evidence)
            if not compatible:continue
            answer=self.m['infer'](evidence)
            if answer['status']!='entailed':continue
            for world in compatible:
                self.assertEqual(self.m['infer'](world)['value'],answer['value'])
    def test_invalid_fields_and_types(self):
        for evidence in [{'unknown':True},{'on_tray':1},{'on_tray':None}]:
            with self.assertRaises(ValueError):self.m['infer'](evidence)
        with self.assertRaises(ValueError):self.m['infer']({},query='missing')

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
