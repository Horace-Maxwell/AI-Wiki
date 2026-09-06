from pathlib import Path
from contextlib import redirect_stdout
from unittest.mock import patch
import builtins,copy,io,json,platform,re,sys,unittest


def article_text(lang):
    return (Path(__file__).resolve().parents[1]/'src/content/articles'/lang/'environments.mdx').read_text()


CODE=re.search(r'```python\n(.*?)\n```',article_text('en'),re.S).group(1)
NS={'__name__':'article'};exec(CODE,NS)


def reference():
    r=copy.deepcopy(NS['EXPECTED']);r.update(prefix='/example/venv',base_prefix='/example/base')
    return r


class EnvironmentArticles(unittest.TestCase):
    def test_live_identity_is_runtime_specific(self):
        o=NS['observe']()
        self.assertEqual(o['python'],'.'.join(map(str,sys.version_info[:3])))
        self.assertEqual(o['implementation'],platform.python_implementation())
        self.assertEqual(o['executable'],sys.executable)
        self.assertEqual(o['prefix'],sys.prefix);self.assertEqual(o['base_prefix'],sys.base_prefix)
        self.assertEqual(set(o['packages']),set(NS['EXPECTED']['packages']))
        # Never require another CI host to have this machine's patch/path.
        got=NS['audit'](o)
        self.assertEqual(got['uses_venv'],sys.prefix!=sys.base_prefix)
        mismatches={(name,wanted) for name,wanted in NS['EXPECTED']['packages'].items() if o['packages'][name]!=wanted}
        self.assertEqual({(n,w) for n,w,a in got['differences'] if n in o['packages']},mismatches)

    def test_independent_pair_relation_difference(self):
        expected=reference();cases=[copy.deepcopy(expected) for _ in range(6)]
        cases[1]['python']='3.12.5'
        cases[2]['packages']['numpy']=None
        cases[3]['implementation']='OtherPython'
        cases[3]['packages']['pandas']='0'
        cases[4]['packages'].pop('tzdata')
        cases[5]['packages'].update(numpy='1.26.4.0',extra='999')
        def flatten(o):
            return {('implementation',o['implementation']),('python',o['python'])}|set(o['packages'].items())
        wanted=flatten(expected)
        for o in cases:
            missing=wanted-flatten(o)
            actual=NS['audit'](o)
            self.assertEqual({(n,w) for n,w,a in actual['differences']},missing)
            self.assertEqual(actual['matches_reference'],not missing)
        self.assertEqual(NS['audit'](cases[1])['differences'],[('python','3.12.4','3.12.5')])

    def test_exact_identity_is_not_version_compatibility(self):
        r=reference();r['packages']['extra']='1'
        self.assertTrue(NS['audit'](r)['matches_reference'])
        r['packages']['numpy']='1.26.4.0'
        self.assertFalse(NS['audit'](r)['matches_reference'])
        r=reference();r['prefix']=r['base_prefix']
        self.assertTrue(NS['audit'](r)['matches_reference'])
        self.assertFalse(NS['audit'](r)['uses_venv'])

    def test_actual_empty_venv(self):
        o=NS['fresh_venv_probe']()
        self.assertEqual(o['python'],platform.python_version())
        self.assertTrue(o['uses_venv'])
        self.assertEqual(o['packages'],{'numpy':None,'pandas':None})

    def test_closed_form_workload(self):
        result=NS['smoke']()
        # Subtract equations: x1=x2; substitute into either: 3*x1=3.
        self.assertTrue(all(abs(v-1)<1e-12 for v in result['solution']))
        self.assertLessEqual(result['residual'],1e-12)
        self.assertEqual(result['known'],2);self.assertEqual(result['subtotal'],6)
        self.assertTrue(result['passes'])

    def test_metadata_collection_does_not_import_workload_packages(self):
        original=builtins.__import__
        def guarded(name,*a,**k):
            if name.split('.')[0] in ('numpy','pandas'):raise AssertionError('unexpected workload import')
            return original(name,*a,**k)
        with patch.object(builtins,'__import__',guarded):NS['observe']()
        def unavailable(name,*a,**k):
            if name=='numpy':raise ImportError('injected binary-load failure')
            return original(name,*a,**k)
        self.assertTrue(NS['audit'](reference())['matches_reference'])
        with patch.object(builtins,'__import__',unavailable):
            with self.assertRaisesRegex(ImportError,'injected'):NS['smoke']()

    def test_no_report_mutation_and_venv_marker_scope(self):
        r=reference();before=copy.deepcopy(r);answer=NS['audit'](r)
        self.assertEqual(r,before)
        answer['differences'].append(('fake','x','y'));self.assertEqual(NS['audit'](r)['differences'],[])
        import os
        with patch.dict(os.environ,{'VIRTUAL_ENV':'/misleading-marker'}):
            self.assertEqual(NS['audit'](NS['observe']())['uses_venv'],sys.prefix!=sys.base_prefix)

    def test_bilingual_output_is_not_host_identity(self):
        en,zh=article_text('en'),article_text('zh')
        self.assertEqual(CODE,re.search(r'```python\n(.*?)\n```',zh,re.S).group(1))
        out=io.StringIO()
        with redirect_stdout(out):live=NS['main']()
        self.assertEqual(live['observed']['python'],platform.python_version())
        for text in (en,zh):
            self.assertEqual(out.getvalue(),re.search(r'```text\n(.*?)\n```',text,re.S).group(1)+'\n')
            self.assertEqual(re.findall(r'<h2 id="(.*?)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<details>'),4)
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',en,re.S),re.findall(r'\$\$(.*?)\$\$',zh,re.S))


if __name__=='__main__':unittest.main()
