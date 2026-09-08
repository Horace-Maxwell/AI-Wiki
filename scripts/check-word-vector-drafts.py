"""Run word-vector drafts as programs and compare bilingual structure.

This is draft evidence. It does not register articles or grant checked status.
Reads the paired MDX, injects its code into the original independent test suite,
and checks declared examples. Reports require a fresh destination.
"""
from pathlib import Path
import argparse, hashlib, importlib, itertools, json, math, re, sys, time, types, unittest

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-010'
PREFLIGHT = PENDING / 'preflight-010ab'
MODULES = {'word2vec': 'word2vec', 'glove': 'glove', 'fasttext': 'fasttext'}
import numpy as np
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('topic', choices=MODULES)
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
if args.report.exists(): raise ValueError('Preserve earlier evidence; choose a fresh report path')
folder = PENDING / 'drafts-010ab' / args.topic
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
    def test_printed_training_numbers_and_contribution_counts(self):
        result=module.demo()
        if args.topic=='word2vec':
            expected={'skipgram_softmax':(1.792461,.680052),'cbow_softmax':(1.791993,.775125),'sgns_fixed_draws':(2.079576,1.525548)}
            for key,(first,last) in expected.items():
                self.assertAlmostEqual(result['runs'][key]['loss_trace'][0],first,delta=5e-7)
                self.assertAlmostEqual(result['runs'][key]['loss_trace'][-1],last,delta=5e-7)
        elif args.topic=='glove':
            self.assertAlmostEqual(result['loss_trace'][0],5.584310,delta=5e-7)
            self.assertAlmostEqual(result['loss_trace'][-1],.002498,delta=5e-7)
            self.assertAlmostEqual(result['nonidentifiability']['old_word_cosine'],.707107,delta=5e-7)
            self.assertAlmostEqual(result['nonidentifiability']['new_word_cosine'],.970143,delta=5e-7)
        else:
            self.assertAlmostEqual(result['loss_trace'][0],2.082240,delta=5e-7)
            self.assertAlmostEqual(result['loss_trace'][-1],1.211318,delta=5e-7)
            self.assertEqual([(r['word'],r['feature_count'],r['used_in_update_occurrences'],sum(t['seen_gram'] is True for t in r['trace'])) for r in result['queries']],
                [('cats',8,8,7),('catlike',13,6,3),('東京',3,2,0)])

    def test_new_explanatory_math_has_independent_small_checks(self):
        if args.topic=='word2vec':
            branch=module.sigmoid(np.array([-math.log(2),0.]))
            leaves=[branch[0],(1-branch[0])*branch[1],(1-branch[0])*(1-branch[1])]
            np.testing.assert_allclose(leaves,[1/3]*3);self.assertAlmostEqual(sum(leaves),1.)
            mean=sum(p*d for p,d in zip(leaves,[1,2,2]));self.assertAlmostEqual(mean,5/3)
            self.assertGreater(mean,math.log2(3))
            model={'input':np.eye(3),'output':np.zeros((3,3))}
            self.assertEqual(float(module.sigmoid(model['output']@model['input'][0]).sum()),1.5)
        elif args.topic=='glove':
            x=np.array([[8.,2.],[2.,8.]])
            parameters={'word':np.eye(2),'context':np.log(x).T,'word_bias':np.zeros(2),'context_bias':np.zeros(2)}
            loss,_,diagnostics=module.loss_gradient(parameters,x)
            self.assertEqual(loss,0.)
            logratio=diagnostics['prediction'][0,0]-diagnostics['prediction'][1,0]-math.log(x[0].sum())+math.log(x[1].sum())
            self.assertAlmostEqual(logratio,math.log(4))
            self.assertAlmostEqual(math.exp(logratio),(x[0,0]/x[0].sum())/(x[1,0]/x[1].sum()))
        else:
            # Verify the explained supervised formula, not an implemented classifier.
            a=np.array([[1.,0.,1.,0.],[0.,1.,0.,1.]])
            b=np.array([[1.,0.],[0.,1.],[-1.,-1.]])
            counts=np.array([2.,1.,0.,0.]);x=counts/counts.sum()
            self.assertEqual(np.linalg.matrix_rank(b@a),2)
            np.testing.assert_allclose(a@x,[2/3,1/3])
            logits=b@a@x;weights=np.exp(logits-logits.max());probability=weights/weights.sum()
            self.assertAlmostEqual(float(probability.sum()),1.)
            self.assertTrue(np.all(probability>0));self.assertTrue(math.isfinite(-math.log(probability[0])))

    def test_article_event_and_feature_contracts(self):
        if args.topic=='word2vec':
            result=module.demo();self.assertEqual(sum(map(len,result['training'])),21)
            self.assertEqual(len(result['vocabulary']),6)
            self.assertEqual((len(result['skipgram_events']),len(result['cbow_events'])),(28,21))
            np.testing.assert_allclose(module.noise_distribution([1,16],power=1),[1/17,16/17])
        elif args.topic=='glove':
            result=module.demo();self.assertEqual(result['weighting'],{'xmax':3.,'alpha':.75})
            self.assertEqual(len(result['loss_trace']),101)
            for pair in result['observed_fits']:self.assertGreater(pair['count'],0)
            no_pairs=module.cooccurrences([['a'],['b']])['matrix']
            self.assertEqual(module.loss_gradient(module.initialize(2),no_pairs)[0],0.)
        else:
            self.assertEqual(module.substrings('cats',3,4),['<ca','<cat','cat','cats','ats','ats>','ts>'])
            result=module.demo();self.assertEqual(result['events'],12);self.assertEqual(sum(map(len,result['training'])),12)
            self.assertEqual(result['hash_examples']['é'],{'legacy_signed':1023043777,'unsigned_fnv1a':513665217})
            self.assertEqual(result['hash_examples']['研究'],{'legacy_signed':10380332,'unsigned_fnv1a':2284355628})


suite = unittest.TestSuite()
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_' + name)))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples))
start = time.perf_counter(); result = unittest.TextTestRunner(verbosity=2).run(suite)
paths = [folder / f'{locale}.mdx' for locale in ['en', 'zh']] + [folder / 'metadata.json', Path(__file__),
        PREFLIGHT / f'{name}.py', PREFLIGHT / f'test_{name}.py', PREFLIGHT / f'{name}.stdout.json']
report = {'topic': args.topic, 'status': 'passed' if result.wasSuccessful() else 'failed',
          'tests': result.testsRun, 'seconds': time.perf_counter()-start, 'python': sys.version.split()[0], 'numpy': np.__version__,
          'executedProgram': str((folder / 'en.mdx').relative_to(ROOT)),
          'pairedEquations': len(re.findall(r'^\$\$\n(.*?)\n\$\$$', docs['en'][1], re.S | re.M)),
          'files': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
          'scope': 'Programs executed from draft MDX; bilingual structural/code/formula checks and stated finite examples. Not complete prose review, production review or browser acceptance.'}
with args.report.open('x') as out: json.dump(report, out, indent=2); out.write('\n')
if not result.wasSuccessful(): raise SystemExit(1)
