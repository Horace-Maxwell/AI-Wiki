"""Run text-feature and smoothing drafts as programs and compare bilingual structure.

This is draft evidence. It does not register articles or grant checked status.
Reads the paired MDX, injects its code into the original independent test suite,
and checks declared examples. Reports require a fresh destination.
"""
from pathlib import Path
import argparse, hashlib, importlib, itertools, json, math, re, sys, time, types, unittest

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-010'
PREFLIGHT = PENDING / 'preflight-010aa'
MODULES = {'bag-of-words': 'bag_of_words', 'tf-idf': 'tf_idf',
           'smoothing-language-models': 'smoothing'}
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('topic', choices=MODULES)
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
if args.report.exists(): raise ValueError('Preserve earlier evidence; choose a fresh report path')
folder = PENDING / 'drafts-010aa' / args.topic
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
    def test_article_hand_calculation(self):
        if args.topic == 'bag-of-words':
            rows=module.demo()['training']; fitted=module.fit(rows, min_df=2)
            self.assertEqual(fitted['vocabulary'], (('nurses',), ('pilots',), ('train',)))
            matrix=module.transform(module.fit(rows), rows)
            self.assertEqual(module.dense(matrix)[3], [1,0,0,1,0,1])
            self.assertEqual(module.linear_scores(matrix, [0,2,-1,0,.5,0])[3], 0.)
        elif args.topic == 'tf-idf':
            rows=module.demo()['reference']; fitted=module.fit(rows,idf='ir-book',norm='none')
            vectors=module.transform(fitted,[rows[0],['orbit','satellite']])
            self.assertAlmostEqual(module.dot(vectors[0]['vector'],vectors[1]['vector']),6*math.log(2)**2)
            self.assertAlmostEqual(module.cosine(vectors[0]['vector'],vectors[1]['vector']),3/math.sqrt(10))
        else:
            from fractions import Fraction as F
            fitted=module.fit(module.demo()['training'])
            expected={'add-k':(F(3,13),F(1,13)), 'witten-bell':(F(7,24),F(1,9)),
                      'absolute':(F(7,24),F(1,9)), 'kneser-ney':(F(3,8),F(1,24))}
            for method,(route,quay) in expected.items():
                row=module.probabilities(fitted,'old',method)
                self.assertEqual((row['route'],row['quay']),(route,quay));self.assertEqual(sum(row.values()),1)

    def test_article_boundary_and_transfer_examples(self):
        if args.topic == 'bag-of-words':
            fitted=module.fit(module.demo()['training'])
            matrix=module.transform(fitted,[['nurses','newword','newword'],[],['Nurses']])
            self.assertEqual([sum(row) for row in module.dense(matrix)],[1,0,0])
            self.assertEqual(matrix['unknown_features'][0],[{'feature':['newword'],'occurrences':2}])
            binary=module.transform(fitted,[['pilots','pilots']],binary=True)
            self.assertNotEqual(sum(binary['data']),binary['generated_feature_occurrences'][0])
        elif args.topic == 'tf-idf':
            for rows,zero in [([['a','a','b'],['a','c'],[]],False),([['a','a','b'],['a','c']],True)]:
                fitted=module.fit(rows,idf='ir-book')
                self.assertEqual(module.transform(fitted,[['a']])[0]['zero_vector'],zero)
            rows=module.demo()['reference']; shifted=module.fit(rows+[['satellite']]*4,idf='ir-book')
            self.assertAlmostEqual(shifted['idf_weights'][shifted['index']['satellite']],math.log(8/5))
            self.assertAlmostEqual(shifted['idf_weights'][shifted['index']['orbit']],math.log(4))
        else:
            result=module.demo();fitted=module.fit(result['training'])
            self.assertEqual(result['development_selection']['selection']['weight'],.75)
            self.assertEqual(result['trained_unk']['unk_targets'],3)
            self.assertEqual(len(result['trained_unk']['vocabulary']),6)
            for method in module.METHODS:
                if method=='stupid-backoff':continue
                expected='finite_log_probability' if method=='add-k' else 'zero_probability'
                self.assertEqual(module.evaluate(fitted,[['novel','route']],method)['status'],expected)
                expected='zero_probability' if method=='mle' else 'finite_log_probability'
                self.assertEqual(module.evaluate(fitted,[['new','quay']],method)['status'],expected)

    def test_article_identity_and_numeric_limits(self):
        if args.topic == 'bag-of-words':
            rows=module.demo()['training']; fitted=module.fit(rows,order=2)
            self.assertNotEqual(*module.dense(module.transform(fitted,rows[:2])))
            walks=[list('abaca'),list('acaba')]; fitted=module.fit(walks,order=2)
            self.assertEqual(*module.dense(module.transform(fitted,walks)))
        elif args.topic == 'tf-idf':
            rows=module.demo()['reference']
            scores=[]
            for base in [math.e,10]:
                fitted=module.fit(rows,idf='ir-book',log_base=base)
                scores.append(module.rank(fitted,rows,['orbit','satellite'])['results'][0]['score'])
            self.assertAlmostEqual(*scores)
            self.assertIsNone(module.cosine([0,0],[1,0]))
        else:
            from fractions import Fraction as F
            fitted=module.fit(module.demo()['training'])
            self.assertEqual(sum(module.probabilities(fitted,'old','stupid-backoff').values()),F(61,45))
            self.assertEqual(sum(module.probabilities(fitted,'unknown','stupid-backoff').values()),F(2,5))
            self.assertAlmostEqual(module.evaluate(fitted,[['harbor','quay']],'mle')['perplexity'],(3/2)**(1/3))


suite = unittest.TestSuite()
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_' + name)))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(ArticleExamples))
start = time.perf_counter(); result = unittest.TextTestRunner(verbosity=2).run(suite)
paths = [folder / f'{locale}.mdx' for locale in ['en', 'zh']] + [folder / 'metadata.json', Path(__file__),
        PREFLIGHT / f'{name}.py', PREFLIGHT / f'test_{name}.py', PREFLIGHT / f'{name}.stdout.json']
report = {'topic': args.topic, 'status': 'passed' if result.wasSuccessful() else 'failed',
          'tests': result.testsRun, 'seconds': time.perf_counter()-start, 'python': sys.version.split()[0],
          'executedProgram': str((folder / 'en.mdx').relative_to(ROOT)),
          'pairedEquations': len(re.findall(r'^\$\$\n(.*?)\n\$\$$', docs['en'][1], re.S | re.M)),
          'files': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
          'scope': 'Programs executed from draft MDX; bilingual structural/code/formula checks and stated finite examples. Not complete prose review, production review or browser acceptance.'}
with args.report.open('x') as out: json.dump(report, out, indent=2); out.write('\n')
if not result.wasSuccessful(): raise SystemExit(1)
