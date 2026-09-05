"""Classical truth-model reference, independent of forward rule execution."""
from pathlib import Path
from itertools import product, combinations
import contextlib, copy, io, random, re, unittest
ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
DOCS=[(ARTICLES/lang/'abductive-reasoning.mdx').read_text() for lang in ('en','zh')]
CODE=re.search(r'```python\n(.*?)\n```',DOCS[0],re.S)[1]
ns={'__name__':'article_example'}
exec(CODE,ns)


def subsets(values):
    values = tuple(values)
    return [frozenset(values[i] for i, yes in enumerate(bits) if yes)
            for bits in product((False, True), repeat=len(values))]


def model_reference(facts, rules, allowed, observed, denials=(), costs=None):
    facts, allowed, observed = map(frozenset, (facts, allowed, observed))
    universe = facts | allowed | observed
    for head, body in rules:
        universe |= {head} | frozenset(body)
    for body in denials:
        universe |= frozenset(body)
    # No closure: each total Boolean assignment is interpreted directly.
    worlds = [w for w in subsets(sorted(universe))
              if facts <= w
              and all(not frozenset(body) <= w or head in w for head, body in rules)
              and all(not frozenset(body) <= w for body in denials)]
    if not worlds:
        return dict(status='background-inconsistent', explanations=(), costs=(),
                    minimum_cardinality=(), minimum_cost=(),
                    candidates=0, consistent=0, explaining=0), ()
    valid, compatible = [], 0
    for e in subsets(sorted(allowed)):
        extensions = [w for w in worlds if e <= w]
        if extensions:
            compatible += 1
            if all(observed <= w for w in extensions):
                valid.append(e)
    minimal = [e for e in valid if not any(d < e for d in valid)]
    ordered = tuple(sorted((tuple(sorted(e)) for e in minimal), key=lambda e: (len(e), e)))
    totals = tuple(sum(1 if costs is None else costs[a] for a in e) for e in ordered)
    fewest = tuple(e for e in ordered if len(e) == min(map(len, ordered))) if ordered else ()
    cheap = tuple(e for e, c in zip(ordered, totals) if c == min(totals)) if ordered else ()
    return dict(status='explained' if ordered else 'no-explanation', explanations=ordered,
                costs=totals, minimum_cardinality=fewest, minimum_cost=cheap,
                candidates=2 ** len(allowed), consistent=compatible, explaining=len(valid)), valid


class AbductiveReasoningArticleTests(unittest.TestCase):
    def check_model(self, *args, **kwargs):
        got = ns['abduce'](*args, **kwargs)
        expected, valid = model_reference(*args, **kwargs)
        self.assertEqual({k: v for k, v in got.items() if k != 'rule_checks'}, expected)
        return got, valid

    def test_main_and_preferences(self):
        args = (ns['FACTS'], ns['RULES'], ns['ASSUMABLES'], ns['OBSERVED'], ns['DENIALS'], ns['COSTS'])
        got, valid = self.check_model(*args)
        self.assertEqual(got['explanations'], (('board_fault',), ('display_fault', 'radio_fault')))
        self.assertEqual(got['costs'], (7, 3))
        self.assertEqual(got['minimum_cardinality'], (('board_fault',),))
        self.assertEqual(got['minimum_cost'], (('display_fault', 'radio_fault'),))
        self.assertEqual(tuple(got[k] for k in ('candidates','consistent','explaining','rule_checks')), (16,8,5,224))
        self.assertEqual(len(valid), 5)
        out = io.StringIO()
        with contextlib.redirect_stdout(out): ns['main']()
        self.assertEqual(out.getvalue(), re.search(r'```text\n(.*?)\n```',DOCS[0],re.S)[1]+'\n')

    def test_exhaustive_two_atom_theories(self):
        names = ('a','b'); bodies = [tuple(sorted(s)) for s in subsets(names)]
        possible = [(head, body) for head in names for body in bodies]
        profiles = ((), ((),), (('a',),), (('a','b'),))
        count = 0
        for rule_set in subsets(range(8)):
            rules = [possible[i] for i in sorted(rule_set)]
            for facts, allowed, obs, denials in product(bodies, bodies, bodies, profiles):
                self.check_model(facts, rules, allowed, obs, denials)
                count += 1
        self.assertEqual(count, 65536)

    def test_random_models_reordering_duplicates_and_input_preservation(self):
        rng = random.Random(509813)
        for _ in range(240):
            names = [f'a:{i}' for i in range(rng.randrange(1,8))]
            choose = lambda: [x for x in names if rng.randrange(3) == 0]
            facts, allowed, obs = choose(), choose(), choose()
            rules = [(rng.choice(names), choose()) for _ in range(rng.randrange(12))]
            denials = [choose() for _ in range(rng.randrange(4))]
            costs = {a: rng.randrange(6) for a in allowed}
            args = [facts, rules, allowed, obs, denials, costs]
            before = copy.deepcopy(args)
            got, valid = self.check_model(*args)
            self.assertEqual(args, before)
            shuffled = [[head, list(reversed(body + body))] for head, body in reversed(rules + rules)]
            duplicated = [facts + facts, shuffled, allowed[::-1] + allowed,
                          obs + obs, [body + body for body in reversed(denials + denials)], costs]
            self.assertEqual(ns['abduce'](*duplicated), got)
            if valid:
                cheapest = min(sum(costs[a] for a in e) for e in valid)
                self.assertTrue(all(sum(costs[a] for a in e) == cheapest for e in got['minimum_cost']))

    def test_consistency_empty_denial_and_contradictions(self):
        cases = [
            ((), (), (), (), ()),
            ((), (), (), ('missing',), ()),
            ((), (), (), (), ((),)),
            (('a',), (('b', ('a',)),), ('h',), ('unrelated',), (('b',),)),
            ((), (('seen', ('h',)),), ('h',), ('seen',), (('h',),)),
            (('present',), (('seen', ('h',)),), ('h',), ('seen',), (('h','present'),)),
        ]
        for args in cases: self.check_model(*args)
        self.assertEqual(ns['abduce'](*cases[0])['explanations'], ((),))
        self.assertEqual(ns['abduce'](*cases[1])['status'], 'no-explanation')
        self.assertEqual(ns['abduce'](*cases[2])['status'], 'background-inconsistent')
        self.assertEqual(ns['abduce'](*cases[3])['candidates'], 0)
        self.assertEqual(ns['abduce'](*cases[4])['status'], 'no-explanation')

    def test_new_observations_and_constraint_filtering(self):
        facts, rules, allowed = ns['FACTS'], ns['RULES'], ns['ASSUMABLES']
        base = (facts, rules, allowed)
        r, _ = self.check_model(*base, ns['OBSERVED'] + ('display_test_fails',), ns['DENIALS'], ns['COSTS'])
        self.assertEqual(r['explanations'], (('board_fault','display_fault'), ('display_fault','radio_fault')))
        loose, _ = self.check_model(*base, ns['OBSERVED'], (), ns['COSTS'])
        self.assertIn(('battery_empty',), loose['explanations'])
        for obs in ((), ('battery_full',)):
            known, _ = self.check_model(*base, obs, ns['DENIALS'], ns['COSTS'])
            self.assertEqual(known['explanations'], ((),))
        missing, _ = self.check_model(*base, ('water_inside',), ns['DENIALS'], ns['COSTS'])
        self.assertEqual(missing['explanations'], ())
        # Never inject observations as premises: this would falsely return empty.
        wrong = ns['abduce'](facts + ns['OBSERVED'], rules, allowed, ns['OBSERVED'], ns['DENIALS'], ns['COSTS'])
        self.assertEqual(wrong['explanations'], ((),))
        self.assertNotEqual(wrong['explanations'], ns['abduce'](*base, ns['OBSERVED'], ns['DENIALS'], ns['COSTS'])['explanations'])

    def test_zero_costs_and_all_minimum_cost_ties(self):
        args = ((), (('o', ('a',)),), ('a','z'), ('o',), (), {'a':1,'z':0})
        r, valid = self.check_model(*args)
        self.assertEqual(r['minimum_cost'], (('a',),))
        self.assertIn(frozenset(('a','z')), valid)
        self.assertEqual(sum(args[-1][a] for a in ('a','z')), 1)
        r, _ = self.check_model((), (('o',('a',)),('o',('b',))), ('a','b'), ('o',), (), {'a':0,'b':0})
        self.assertEqual(r['minimum_cost'], (('a',),('b',)))
        # Negative prices can favor redundant hypotheses, hence rejected.
        with self.assertRaises(ValueError): ns['abduce'](*args[:-1], {'a':1,'z':-2})

    def test_cycles_overlap_and_opaque_identifiers(self):
        cycle = (('a',('b',)),('b',('a',)))
        self.assertEqual(self.check_model((), cycle, (), ('a',))[0]['status'], 'no-explanation')
        self.assertEqual(self.check_model((), cycle, ('b',), ('a',))[0]['explanations'], (('b',),))
        # The API permits a listed assumable already implied by the background.
        self.assertEqual(self.check_model(('b',), cycle, ('a','b'), ('a',))[0]['explanations'], ((),))
        self.check_model((), (('not ready', ('原因\n甲',)),), ('原因\n甲',), ('not ready',))
        # An unselected assumable is unknown, not asserted false.
        r, _ = self.check_model((), (('b', ('a',)),), ('a','b'), ('b',))
        self.assertEqual(r['explanations'], (('a',),('b',)))
        r, _ = self.check_model((), (('o',()),), (), ('o',))
        self.assertEqual((r['explanations'], r['rule_checks']), (((),),4))

    def test_invalid_input_contract(self):
        good = dict(facts=(),rules=(),assumables=('h',),observations=())
        bads = []
        for key in ('facts','assumables','observations'):
            for value in ('h', {'h'}, None, (1,), ('',), (True,)):
                bads.append({key:value})
        for value in ('oops', None, (('h',),), (('',()),), ((1,()),), (('h','a'),), (('h',(False,)),)):
            bads.append({'rules':value})
        for value in ('h',None,('h',),((1,),),((False,),)):
            bads.append({'constraints':value})
        for value in ({}, {'x':1},{'h':True},{'h':1.0},{'h':-1},{'h':None},[('h',1)]):
            bads.append({'costs':value})
        for update in bads:
            with self.subTest(update=update), self.assertRaises(ValueError): ns['abduce'](**(good | update))
        self.assertEqual(len(bads),37)
        self.assertEqual(ns['abduce']((),(),(),(),costs={})['explanations'],((),))

    def test_bilingual_article_contract(self):
        texts=DOCS
        expected=CODE.strip()
        for text in texts:
            self.assertEqual(re.findall(r'```python\n(.*?)\n```', text, re.S), [expected])
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', text), ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<strong>Answer:</strong>') + text.count('<strong>答案：</strong>'),4)
        self.assertEqual(re.findall(r'\$\$([\s\S]*?)\$\$',texts[0]),re.findall(r'\$\$([\s\S]*?)\$\$',texts[1]))


if __name__ == '__main__':
    unittest.main()
