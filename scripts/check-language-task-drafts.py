"""Run structured NLP drafts as programs and compare bilingual structure.

This is draft evidence. It does not register articles or grant checked status.
Reads the paired MDX, injects its code into the original independent test suite,
and checks declared examples. Reports require a fresh destination.
"""
from pathlib import Path
import argparse, hashlib, importlib, itertools, json, math, re, sys, time, types, unittest

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-011'
PREFLIGHT = PENDING / 'preflight-011a'
MODULES = {'semantic-role-labeling':'srl','coreference':'coref'}
import numpy as np
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('topic', choices=MODULES)
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
if args.report.exists(): raise ValueError('Preserve earlier evidence; choose a fresh report path')
folder = PENDING / 'drafts-011a' / args.topic
docs = {}
for locale in ['en', 'zh']:
    path = folder / f'{locale}.mdx'; raw = path.read_text()
    front = re.match(r'^---\n(.*?)\n---\n', raw, re.S)
    if not front: raise ValueError(f'Missing JSON frontmatter: {path}')
    blocks = re.findall(r'```python\n(.*?)\n```', raw, re.S)
    if len(blocks) != 1: raise ValueError(f'Expected one complete program: {path}')
    docs[locale] = (json.loads(front[1]), raw, blocks[0] + '\n')
metadata = json.loads((folder / 'metadata.json').read_text())[args.topic]
name = MODULES[args.topic]
module = types.ModuleType(name); module.__file__ = str(folder / 'en.mdx')
exec(compile(docs['en'][2], module.__file__, 'exec'), module.__dict__)
sys.modules[name] = module
sys.path.insert(0, str(PREFLIGHT))


def nested_equal(case, actual, expected):
    if isinstance(expected, dict):
        case.assertEqual(set(actual), set(expected))
        for key in expected: nested_equal(case, actual[key], expected[key])
    elif isinstance(expected, list):
        case.assertEqual(len(actual), len(expected))
        for a, b in zip(actual, expected): nested_equal(case, a, b)
    elif isinstance(expected, float):
        case.assertTrue(math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12), (actual, expected))
    else: case.assertEqual(actual, expected)


class DraftChecks(unittest.TestCase):
    def test_bilingual_program_and_preflight_match(self):
        self.assertEqual(docs['en'][2], docs['zh'][2])
        self.assertEqual(docs['en'][2], (PREFLIGHT / f'{name}.py').read_text())

    def test_identity_sources_anchors_and_explained_answers(self):
        catalogue = {row.split('|')[0] for row in (ROOT / 'src/data/catalogue.txt').read_text().splitlines() if '|' in row}
        self.assertTrue(set(metadata['prerequisites'] + metadata['related']) <= catalogue)
        source_ids = [source['id'] for source in metadata['sources']]
        self.assertGreaterEqual(len(set(source_ids)), 2)
        for locale, (front, text, _) in docs.items():
            self.assertEqual(front['topic'], args.topic); self.assertEqual(front['locale'], locale)
            self.assertEqual(front['sources'], source_ids); self.assertEqual(front['review'], 'written')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">', text),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            answers = '**Answer:**' if locale == 'en' else '<strong>答案：</strong>'
            self.assertEqual(text.count(answers), 4)
            for source in metadata['sources']: self.assertIn(source['url'], text)
            for link in re.findall(r'\]\((/[^)]+)\)', text):
                self.assertTrue(link.startswith(f'/{locale}/'), link)
                if '/wiki/' in link:
                    target = link.split('/wiki/')[1].strip('/')
                    self.assertTrue((ROOT / f'src/content/articles/{locale}/{target}.mdx').exists(), link)

    def test_equations_and_reference_definitions_correspond(self):
        equations = [re.findall(r'^\$\$\n(.*?)\n\$\$$', docs[lang][1], re.S | re.M) for lang in ['en', 'zh']]
        self.assertEqual(*equations)
        self.assertGreaterEqual(len(equations[0]), 1)
        refs = [dict(re.findall(r'^\[([^\]]+)\]: (https?://\S+)$', docs[lang][1], re.M)) for lang in ['en', 'zh']]
        self.assertEqual(*refs)
        for lang in ['en', 'zh']:
            prose = re.sub(r'```.*?```', '', docs[lang][1], flags=re.S)
            prose = re.sub(r'`[^`]*`', '', prose)
            references = set(re.findall(r'\]\[([^\]]+)\]', prose))
            self.assertEqual(references, set(refs[0]))

    def test_actual_mdx_output_matches_recorded_prototype(self):
        expected = json.loads((PREFLIGHT / f'{name}.stdout.json').read_text())
        nested_equal(self, module.demo(), expected)

class ArticleExamples(unittest.TestCase):
    def test_declared_numeric_examples(self):
        r=module.demo()
        expected=(.823570,.007673) if name=='srl' else (3.178054,.051008)
        self.assertAlmostEqual(r['loss_trace'][0],expected[0],delta=5e-7)
        self.assertAlmostEqual(r['loss_trace'][-1],expected[1],delta=5e-7)
        self.assertEqual(len(r['loss_trace']),51)
    def test_exercise_arithmetic(self):
        if name=='srl':
            e=module.demo()['example'];scores=np.asarray(e['features'])[:,0].copy()
            scores[5]=6.5001;self.assertEqual(module.infer(7,1,e['spans'],scores)['selected'],[0,5,6])
            scores[5]=6.4999;self.assertEqual(module.infer(7,1,e['spans'],scores)['selected'],[0,2,3,6])
            self.assertEqual(2*3/(2*3+1+1),.75)
        else:
            r=module.measures([['a','b','c']],[['a','b'],['c']])
            self.assertAlmostEqual(r['b3']['f1'],5/7)
            self.assertAlmostEqual(r['ceaf_e']['f1'],8/15)

suite = unittest.TestSuite()
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_' + name)))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples))


start = time.perf_counter(); result = unittest.TextTestRunner(verbosity=2).run(suite)
paths = [folder / f'{locale}.mdx' for locale in ['en', 'zh']] + [folder / 'metadata.json', Path(__file__),
        PREFLIGHT / f'{name}.py', PREFLIGHT / f'test_{name}.py', PREFLIGHT / f'{name}.stdout.json',ROOT/'src/data/catalogue.txt']
report = {'topic': args.topic, 'status': 'passed' if result.wasSuccessful() else 'failed',
          'tests': result.testsRun, 'skipped':len(result.skipped),
          'passedTests':result.testsRun-len(result.skipped)-len(result.failures)-len(result.errors),
          'seconds': time.perf_counter()-start, 'python': sys.version.split()[0], 'numpy': np.__version__,
          'executedProgram': str((folder / 'en.mdx').relative_to(ROOT)),
          'pairedEquations': len(re.findall(r'^\$\$\n(.*?)\n\$\$$', docs['en'][1], re.S | re.M)),
          'files': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
          'scope': 'Programs executed from draft MDX; bilingual structural/code/formula checks and stated finite examples. Not complete prose review, production review or browser acceptance.'}
with args.report.open('x') as out: json.dump(report, out, indent=2); out.write('\n')
if not result.wasSuccessful(): raise SystemExit(1)
