from pathlib import Path
import re,unittest

def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'notebook-practice.mdx').read_text()

def program():
    return re.search(r'```python\n(.*?)\n```',article_text('en'),re.S)[1]

class NotebookPracticeArticles(unittest.TestCase):
    def setUp(self):self.m={'__name__':'example_test'};exec(program(),self.m)
    def test_fresh_document_and_no_shared_state(self):
        nb=self.m['make_notebook']();self.assertEqual((nb['nbformat'],nb['nbformat_minor']),(4,5))
        self.assertEqual([c['id'] for c in nb['cells']],['setup','compute','check'])
        self.assertTrue(all(c['outputs']==[] and c['execution_count'] is None for c in nb['cells']))
        nb['cells'][0]['source']='changed';self.assertIn('scale = 2',self.m['make_notebook']()['cells'][0]['source'])
    def test_known_cell_dependency_without_claiming_kernel_execution(self):
        import contextlib,io
        cells=self.m['make_notebook']()['cells'];namespace={}
        with self.assertRaises(NameError):exec(cells[1]['source'],namespace)
        with contextlib.redirect_stdout(io.StringIO()) as output:
            for cell in cells:exec(cell['source'],namespace)
        self.assertEqual(output.getvalue(),'8.0\n');self.assertEqual(namespace['result'],8)
    def test_write_round_trip_and_refuse_overwrite(self):
        import tempfile,json
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'demo.ipynb';self.m['save_new'](p)
            self.assertEqual(json.loads(p.read_text()),self.m['make_notebook']())
            old=p.read_bytes()
            with self.assertRaises(FileExistsError):self.m['save_new'](p)
            self.assertEqual(p.read_bytes(),old)

    def test_bilingual_structure(self):
        docs=[article_text(l) for l in ('en','zh')]
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',docs[0],re.S),re.findall(r'\$\$(.*?)\$\$',docs[1],re.S))
        for doc in docs:
            self.assertEqual(re.search(r'```python\n(.*?)\n```',doc,re.S)[1],program())
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),['intuition','theory','implementation','limitations','exercises','research'])
if __name__=='__main__':unittest.main()
