"""Run structured NLP drafts as programs and compare bilingual structure.

This is draft evidence. It does not register articles or grant checked status.
Reads the paired MDX, injects its code into the original independent test suite,
and checks declared examples. Reports require a fresh destination.
"""
from pathlib import Path
import argparse, hashlib, importlib, itertools, json, math, re, sys, time, types, unittest

ROOT = Path(__file__).resolve().parents[1]
PENDING = ROOT / 'editorial/pending-010'
PREFLIGHT = PENDING / 'preflight-010ac'
MODULES = {'part-of-speech': 'pos', 'named-entity-recognition': 'ner', 'constituency-parsing': 'constituency', 'dependency-parsing': 'dependency', 'contextual-embeddings': 'contextual'}
import numpy as np
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('topic', choices=MODULES)
parser.add_argument('--report', type=Path, required=True)
args = parser.parse_args()
if args.report.exists(): raise ValueError('Preserve earlier evidence; choose a fresh report path')
folder = PENDING / 'drafts-010ac' / args.topic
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

class PosExplanations(unittest.TestCase):
    def test_pos_explained_path_fraction_and_boundary_scores(self):
        from fractions import Fraction as Q
        masses = [Q(288, 100000), Q(2592, 100000), Q(288, 100000), Q(144, 100000)]
        self.assertEqual(sum(masses), Q(207, 6250))
        self.assertEqual(masses[1] / sum(masses), Q(18, 23))
        self.assertEqual(Q(6, 10) * Q(1, 100), Q(6, 1000))
        self.assertEqual(Q(15, 100) * Q(9, 10), Q(135, 1000))

    def test_pos_marginal_modes_can_form_an_impossible_path(self):
        # Three supported two-token paths: AB=.4, BA=.35, CA=.25 after conditioning.
        # Their individual modes are AA, although A->A has zero probability.
        model = {'tags': ['A', 'B', 'C'], 'vocabulary': ['<UNK>', 'x', 'y'],
            'transition': np.array([[0., .5, 0., .5], [.5, 0., 0., .5], [.5, 0., 0., .5], [.4, .35, .25, 0.]]),
            'emission': np.array([[0., .5, .5]] * 3)}
        result = module.decode(model, ['x', 'y'])
        np.testing.assert_allclose(result['posteriors'], [[.4, .35, .25], [.6, .4, 0.]])
        self.assertEqual(np.argmax(result['posteriors'], axis=1).tolist(), [0, 0])
        self.assertEqual(result['tags'], ['A', 'B'])
        self.assertEqual(module.log_joint(model, ['x', 'y'], ['A', 'A']), -math.inf)


class NerExplanations(unittest.TestCase):
    def test_printed_loss_parameter_scope_and_mention_example(self):
        fixture=module.initialize([['x']])
        self.assertEqual({k:fixture[k].size for k in ('emission','transition','start','end')},
                         {'emission':10,'transition':25,'start':5,'end':5})
        result=module.demo()
        self.assertAlmostEqual(result['loss_trace'][0],4.039219,delta=5e-7)
        self.assertAlmostEqual(result['loss_trace'][-1],.075138,delta=5e-7)
        self.assertEqual(module.spans(result['gold'][0]),[(0,1,'PER'),(2,4,'ORG')])

    def test_background_accuracy_claim_uses_unchanged_entity_errors(self):
        from fractions import Fraction as Q
        result=module.demo();a=result['span_boundary_error'];b=result['outside_inflation']
        for r in [a,b]:self.assertEqual((r['tp'],r['fp'],r['fn']),(1,1,1))
        self.assertEqual(Q(2*a['tp'],2*a['tp']+a['fp']+a['fn']),Q(1,2))
        self.assertAlmostEqual(b['token_accuracy'],float(Q(23,24)))
        self.assertGreater(b['token_accuracy'],a['token_accuracy'])


class ConstituencyExplanations(unittest.TestCase):
    def test_printed_rule_counts_attempts_and_posterior(self):
        from fractions import Fraction as Q
        result=module.demo();rules=result['rules']
        self.assertEqual(len(rules),13)
        self.assertEqual(sum(len(rhs)==2 for _,rhs,_ in rules),6)
        self.assertEqual(result['result']['binary_rule_attempts'],6*math.comb(8,3))
        masses=[Q(3,4000),Q(9,16000)];self.assertEqual(sum(masses),Q(21,16000))
        self.assertEqual(max(masses)/sum(masses),Q(4,7))
        self.assertAlmostEqual(math.exp(result['result']['best_log_probability']-result['result']['inside_log_probability']),4/7)

    def test_displayed_partial_mass_from_catalan_closed_form(self):
        from fractions import Fraction as Q
        mass=sum((math.comb(2*n-2,n-1)//n)*Q(3,4)**(n-1)*Q(1,4)**n for n in range(1,11))
        self.assertLess(mass,Q(1,3))
        self.assertAlmostEqual(float(mass),.332654,delta=5e-7)
        self.assertAlmostEqual(module.demo()['branching_counterexample']['partial_mass'],float(mass))


class ContextualExplanations(unittest.TestCase):
    def test_printed_parameter_counts_loss_and_layer_distances(self):
        result=module.demo();fixture=module.initialize([['a','b','a']],dim=2)
        self.assertEqual(sum(fixture[k].size for k in module.PARAMETERS),55)
        model=module.initialize(result['training'])
        self.assertEqual(sum(model[k].size for k in module.PARAMETERS),154)
        self.assertEqual((len(module.PARAMETERS),len(result['vocabulary']),result['target_tokens']),(15,10,36))
        self.assertAlmostEqual(result['loss_trace'][0],2.302585,delta=5e-7)
        self.assertAlmostEqual(result['loss_trace'][-1],1.377451,delta=5e-7)
        for key,expected in [('before_bank_layers',[0.,.017212,.003989]),('after_bank_layers',[0.,.014709,.005057])]:
            actual=np.linalg.norm(np.array(result['queries'][0][key])-result['queries'][1][key],axis=1)
            np.testing.assert_allclose(actual,expected,rtol=0,atol=5e-7)

    def test_uniform_product_and_conditional_masking_percentages(self):
        from fractions import Fraction as Q
        self.assertEqual(9*Q(1,9)**2,Q(1,9))
        # The 80/10/10 recipe is conditional on a 15% selected set.
        self.assertEqual(Q(15,100)*(Q(80,100)+Q(10,100)+Q(10,100)),Q(15,100))
        model=module.initialize([['a','b']],dim=2)
        for key in module.PARAMETERS:model[key][:]=0
        total=0.
        for tokens in itertools.product(['unseen','a','b'],repeat=2):
            _,_,info=module.loss_gradient(model,list(tokens))
            total+=math.exp(info['forward_log_probability']+info['backward_log_probability'])
        self.assertAlmostEqual(total,1/9)


suite = unittest.TestSuite()
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(importlib.import_module('test_' + name)))
suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(DraftChecks))
explanations={'pos':PosExplanations,'ner':NerExplanations,'constituency':ConstituencyExplanations,'contextual':ContextualExplanations}
if name in explanations:suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(explanations[name]))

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
