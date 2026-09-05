"""Actual SWI-Prolog WASM checks plus an independent path-sequence oracle.

Run npm run setup:prolog once, then npm run test:prolog. Uses the published article.
No Python Prolog interpreter or imitation unification engine is used.
"""
import itertools
import json
import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'src/examples/prolog'
ARTICLES = ROOT / 'src/content/articles'
DOCUMENTS = [(ARTICLES / lang / 'prolog.mdx').read_text() for lang in ('en', 'zh')]
SOURCE = re.search(r'```prolog\n(.*?)\n```', DOCUMENTS[0], re.S)[1]
RUNTIME = BASE / 'runtime'


def run_queries(queries, programs=None):
    result = subprocess.run(
        ['node', str(RUNTIME / 'query.mjs')],
        input=json.dumps({'programs': programs or [SOURCE], 'queries': queries}),
        text=True, capture_output=True, timeout=60, check=True,
    )
    if result.stderr:
        raise AssertionError(result.stderr)
    payload = json.loads(result.stdout)
    if payload['diagnostics']:
        raise AssertionError(payload['diagnostics'])
    return payload['results']


def paths_from_sequences(nodes, edges, source, target, deep=False):
    """Enumerate vertex permutations, then sort by syntactic proof keys.

    Does not recursively follow edges or execute a rule interpreter. Each key
    records base/recursive clause choice and edge fact position at each level.
    This is valid for these finite acyclic graphs, whose walks are simple.
    """
    answers = []
    for size in range(2, len(nodes) + 1):
        for path in itertools.permutations(nodes, size):
            if path[0] != source or path[-1] != target:
                continue
            positions = [[i for i, e in enumerate(edges) if e == pair]
                         for pair in zip(path, path[1:])]
            for choices in itertools.product(*positions):
                key = []
                for j, index in enumerate(choices):
                    base = j == len(choices) - 1
                    clause = int(base) if deep else int(not base)
                    key.extend((clause, index))
                answers.append((tuple(key), list(path)))
    return [path for _, path in sorted(answers)]


class PrologArticleTests(unittest.TestCase):
    def test_demo_actual_engine_and_complete_output(self):
        p = subprocess.run(['node', str(RUNTIME/'run.mjs')],capture_output=True,text=True,check=True,timeout=30)
        self.assertEqual(p.stderr, '')
        lines = p.stdout.splitlines()
        version = json.loads(lines[0])
        self.assertEqual(version['engine'], {'$t':'t','swi':[[10,1,13,[]]]})
        self.assertEqual(version['arch'], 'wasm-emscripten')
        self.assertEqual(lines[1:], [
            'routes([[atrium,lab,exit],[atrium,lab,garden,exit],[atrium,cafe,garden,exit]])',
            'recursive_clause_first([[atrium,lab,garden,exit],[atrium,lab,exit],[atrium,cafe,garden,exit]])',
            'open_nodes([atrium,lab,cafe,garden,island])', 'negation_first([])',
            'independent_calls(3)', 'cut_inside_call([[atrium,lab],[lab,garden]])',
            'bound_cut_query(true)', 'left_recursive(unknown,[])',
            'base_first_once(true)', 'base_first_all(unknown,[])',
            'island_routes(complete,[])'])

    def test_all_four_vertex_dags_and_edge_orders(self):
        nodes = tuple(f'v{i}' for i in range(4))
        possible = list(itertools.combinations(nodes, 2))
        core = SOURCE[SOURCE.index('route(X'):SOURCE.index('closed(exit).')]
        programs, queries, expected = [], [], []
        for mask in range(64):
            selected = [e for i,e in enumerate(possible) if mask >> i & 1]
            for order in (selected, list(reversed(selected))):
                name = f'case_{len(programs)}'
                # An empty defined predicate must finitely fail, not be undefined.
                facts = ''.join(f'edge({a},{b}).\n' for a,b in order) or 'edge(_,_) :- fail.\n'
                programs.append(f':- module({name},[route/3,route_deep/3,node/1]).\n'+
                                ''.join(f'node({n}).\n' for n in nodes)+facts+core)
                for predicate, deep in [('route',False),('route_deep',True)]:
                    queries.append(f'findall([X,Y,P],({name}:node(X),{name}:node(Y),{name}:{predicate}(X,Y,P)),Rows).')
                    expected.append([[a,b,p] for a in nodes for b in nodes
                                     for p in paths_from_sequences(nodes,order,a,b,deep)])
        actual = run_queries(queries,programs)
        self.assertEqual(len(actual),256)
        for result, want in zip(actual,expected):
            self.assertEqual(result['Rows'],want)

    def test_duplicate_proofs_and_no_zero_length_route(self):
        duplicated = SOURCE.replace('edge(lab, exit).','edge(lab, exit).\nedge(lab, exit).')
        results = run_queries([
            'findall(P,route(atrium,exit,P),Rows).',
            'findall(P,route(atrium,atrium,P),Rows).',
            'findall(P,route(island,exit,P),Rows).'],[duplicated])
        self.assertEqual(results[0]['Rows'],[['atrium','lab','exit'],['atrium','lab','exit'],
            ['atrium','lab','garden','exit'],['atrium','cafe','garden','exit']])
        self.assertEqual(results[1]['Rows'],[])
        self.assertEqual(results[2]['Rows'],[])

    def test_fresh_calls_shared_variables_and_anonymous_occurrences(self):
        q = [
            'findall([P,Q],(route(atrium,exit,P),route(cafe,exit,Q)),Rows).',
            'findall(P,(route(atrium,exit,P),route(cafe,exit,P)),Rows).',
            'findall(ok,(route(atrium,exit,_),route(cafe,exit,_)),Rows).',
            "read_term_from_atom('pair(_,_)',T,[]),arg(1,T,A),arg(2,T,B),A\\==B.",
            "read_term_from_atom('pair(_Same,_Same)',T,[]),arg(1,T,A),arg(2,T,B),A==B.",
            'findall(P,route(atrium,exit,P),_), var(P).']
        r=run_queries(q)
        self.assertEqual(len(r[0]['Rows']),3)
        self.assertTrue(all(pair[1]==['cafe','garden','exit'] for pair in r[0]['Rows']))
        self.assertEqual(r[1]['Rows'],[])
        self.assertEqual(r[2]['Rows'],['ok']*3)
        self.assertTrue(all(x['success'] for x in r[3:]))

    def test_nontermination_budget_and_exception_boundaries(self):
        q=[]
        for limit in (50,100,1000):
            for predicate in ('reach_bad','reach_late'):
                q.append(f'bounded_all(Y,{predicate}(atrium,Y),{limit},S,A).')
        q += ['once(reach_late(atrium,lab)).',
              'bounded_all(P,route(island,exit,P),1000,S,A).',
              'bounded_all(P,route(atrium,exit,P),1000,S,A).',
              'bounded_all(P,route(atrium,exit,P),0,S,A).',
              'catch(bounded_all(X,throw(boom),100,S,A),E,true).']
        r=run_queries(q)
        for x in r[:6]: self.assertEqual((x['S'],x['A']),('unknown',[]))
        self.assertTrue(r[6]['success'])
        self.assertEqual((r[7]['S'],r[7]['A']),('complete',[]))
        self.assertEqual((r[8]['S'],len(r[8]['A'])),('complete',3))
        self.assertEqual((r[9]['S'],r[9]['A']),('unknown',[]))
        self.assertEqual(r[10]['E'],'boom')

    def test_negation_failure_is_not_complement_enumeration(self):
        r=run_queries(['findall(X,open_node(X),Rows).','findall(X,open_bad(X),Rows).',
            '\\+ closed(garden).','\\+ closed(X).','\\+ (X=lab,fail),var(X).',
            'bounded_all(ok,\\+ reach_bad(island,exit),100,S,A).'])
        self.assertEqual(r[0]['Rows'],['atrium','lab','cafe','garden','island'])
        self.assertEqual(r[1]['Rows'],[])
        self.assertTrue(r[2]['success']);self.assertFalse(r[3]['success'])
        self.assertTrue(r[4]['success'])
        self.assertEqual((r[5]['S'],r[5]['A']),('unknown',[]))

    def test_cut_scope_and_occurs_check_are_real_engine_operations(self):
        r=run_queries(['findall([X,Y],(member(X,[atrium,lab]),first_step(X,Y)),Rows).',
            'findall(Y,first_step(atrium,Y),Rows).','first_step(atrium,cafe).',
            'unify_with_occurs_check(X,walk(X)).','findall(ok,(X=walk(X),cyclic_term(X)),Rows).'])
        self.assertEqual(r[0]['Rows'],[['atrium','lab'],['lab','garden']])
        self.assertEqual(r[1]['Rows'],['lab']);self.assertTrue(r[2]['success'])
        self.assertFalse(r[3]['success']);self.assertTrue(r[4]['success'])

    def test_bilingual_structure_code_equations_and_answers(self):
        documents=DOCUMENTS
        self.assertEqual((BASE/'routes.pl').read_text().strip(),SOURCE.strip())
        for doc in documents:
            self.assertEqual(json.loads(doc.split('---',2)[1])['review'],'checked')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',doc),
                ['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<details>',doc)),4)
            self.assertEqual(re.findall(r'```prolog\n(.*?)\n```',doc,re.S)[0].strip(),SOURCE.strip())
            self.assertIn('wasm-emscripten',doc)
            self.assertEqual(re.search(r'```js\n(.*?)\n```',doc,re.S)[1].strip(),(RUNTIME/'run.mjs').read_text().strip())
        self.assertEqual(re.findall(r'\$\$(.*?)\$\$',documents[0],re.S),
                         re.findall(r'\$\$(.*?)\$\$',documents[1],re.S))
        self.assertEqual(re.findall(r'```[^\n]*\n(.*?)\n```',documents[0],re.S),
                         re.findall(r'```[^\n]*\n(.*?)\n```',documents[1],re.S))

if __name__=='__main__': unittest.main()
