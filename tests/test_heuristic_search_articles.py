"""Independent finite-graph and full-puzzle oracles for heuristic construction."""
from collections import deque
from itertools import permutations, product
from math import inf
from pathlib import Path
import json
import unittest
from test_sample_articles import example


def full_moves(board):
    blank = board.index(0)
    for cell in range(6):
        if abs(blank//3-cell//3) + abs(blank%3-cell%3) == 1:
            moved = board[cell]
            result = list(board)
            result[blank], result[cell] = result[cell], result[blank]
            yield tuple(result), moved


def abstract_key(board, pattern):
    positions = {value: cell for cell, value in enumerate(board)}
    return tuple(positions[t] for t in (0, *pattern))


def full_distances(goal):
    distance = {goal: 0}
    queue = deque([goal])
    while queue:
        board = queue.popleft()
        for neighbor, _ in full_moves(board):
            if neighbor not in distance:
                distance[neighbor] = distance[board] + 1
                queue.append(neighbor)
    return distance


class HeuristicChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.h = example('admissible-heuristics')
        cls.p = example('pattern-databases')
        cls.dist = full_distances(cls.p['GOAL'])

    def test_all_three_vertex_nonnegative_graphs_and_small_estimates(self):
        edges = [(u,v) for u in range(3) for v in range(3) if u != v]
        audit = self.h['audit_heuristic']
        for assignment in product((None,0,2), repeat=6):
            graph = {u: [(u,0)] for u in range(3)}
            exact = [[0 if u == v else inf for v in range(3)] for u in range(3)]
            for (u,v), cost in zip(edges, assignment):
                if cost is not None:
                    graph[u].append((v,cost)); exact[u][v]=cost
            # Floyd-Warshall is independent of the chapter's reverse heap search.
            for k,u,v in product(range(3),repeat=3):
                exact[u][v]=min(exact[u][v],exact[u][k]+exact[k][v])
            for a,b in product(range(4),repeat=2):
                h={0:a,1:b,2:0}
                report=audit(graph,2,h)
                self.assertEqual(report['distance'],{u:exact[u][2] for u in range(3)})
                self.assertEqual(report['overestimates'],{u for u in range(3) if h[u]>exact[u][2]})
                wanted={(u,v,c) for u,adj in graph.items() for v,c in adj if h[u]>c+h[v]}
                self.assertEqual(set(report['inconsistent_edges']),wanted)
                if not wanted:
                    self.assertFalse(report['overestimates'])

    def test_audit_direction_implicit_vertices_and_type_validation(self):
        audit=self.h['audit_heuristic']
        graph={None:[('G',2)], 'G':[(1,1)], 1:[]}
        report=audit(graph,'G',{None:2,1:99})
        self.assertEqual(report['distance'],{None:2,'G':0,1:inf})
        self.assertEqual(report['inconsistent_edges'],[])
        self.assertEqual(audit({},'G',{'X':99})['distance'],{'X':inf,'G':0})
        # Equal priorities cannot compare string, integer and None identifiers.
        graph={'S': [(None,1),(1,1)], None:[('G',1)],1:[('G',1)]}
        self.assertEqual(audit(graph,'G',{})['distance']['S'],2)
        for value in (-1,1.5,True,inf):
            with self.assertRaises(ValueError):audit({'S':[('G',value)]},'G',{})
            with self.assertRaises(ValueError):audit({},'G',{'S':value})
        with self.assertRaises(ValueError):audit({},'G',{'G':1})

    def test_reweighting_repair_and_composition(self):
        graph=self.h['graph']; h=self.h['h']; audit=self.h['audit_heuristic']
        paths=[('S','A','G'),('S','B','A','G')]
        for path in paths:
            original=sum(dict(graph[u])[v] for u,v in zip(path,path[1:]))
            weighted=sum(dict(graph[u])[v]+h[v]-h[u] for u,v in zip(path,path[1:]))
            self.assertEqual(weighted,original+h['G']-h['S'])
        repaired=dict(h,A=2)
        self.assertEqual(audit(graph,'G',repaired)['inconsistent_edges'],[])
        true={u:d for u,d in audit(graph,'G',{})['distance'].items() if d<inf}
        first={u:d//2 for u,d in true.items()}; second={u:max(0,d-1) for u,d in true.items()}
        combined={u:max(first[u],second[u]) for u in true}
        self.assertFalse(audit(graph,'G',combined)['inconsistent_edges'])
        self.assertTrue(audit(graph,'G',{u:2*d for u,d in true.items()})['overestimates'])

    def test_all_full_permutations_project_to_exact_abstract_edges(self):
        p=self.p
        for pattern in p['PATTERNS']:
            # Construct the quotient graph solely by projecting complete boards.
            quotient={}
            for board in permutations(range(6)):
                state=abstract_key(board,pattern)
                quotient.setdefault(state,set())
                for neighbor,moved in full_moves(board):
                    quotient[state].add((abstract_key(neighbor,pattern),int(moved in pattern)))
            for state,edges in quotient.items():
                self.assertEqual(set(p['abstract_edges'](state,True)),edges)
                self.assertEqual(set(p['abstract_edges'](state,False)),{(v,1) for v,c in edges})
                for v,c in edges:
                    self.assertIn((state,c),quotient[v])
            # Bellman relaxation on the independently constructed quotient.
            for partitioned in (False,True):
                goal=abstract_key(p['GOAL'],pattern)
                oracle={state:(0 if state==goal else inf) for state in quotient}
                for _ in range(len(oracle)-1):
                    changed=False
                    for state,edges in quotient.items():
                        candidate=min([oracle[state]]+[oracle[v]+(c if partitioned else 1) for v,c in edges])
                        if candidate<oracle[state]:oracle[state]=candidate;changed=True
                    if not changed:break
                self.assertEqual(p['build_pdb'](pattern,partitioned),oracle)

    def test_every_reachable_board_bound_and_every_move_budget(self):
        p=self.p; lookup=p['lookup']; ordinary=p['ordinary']; additive=p['partitioned']
        self.assertEqual(len(self.dist),360)
        self.assertEqual(max(self.dist.values()),21)
        wins=[0,0,0]
        for board,distance in self.dist.items():
            a=max(lookup(board,ordinary)); b=sum(lookup(board,additive))
            self.assertLessEqual(a,distance); self.assertLessEqual(b,distance)
            wins[0 if a>b else 1 if b>a else 2]+=1
            for neighbor,moved in full_moves(board):
                self.assertEqual(sum(moved in group for group in p['PATTERNS']),1)
                self.assertLessEqual(a,1+max(lookup(neighbor,ordinary)))
                self.assertLessEqual(b,1+sum(lookup(neighbor,additive)))
                for pattern,table in zip(p['PATTERNS'],additive):
                    self.assertLessEqual(table[abstract_key(board,pattern)],int(moved in pattern)+table[abstract_key(neighbor,pattern)])
        self.assertEqual(wins,[241,4,115])
        for board,wanted in [((4,1,3,2,5,0),(6,6,4)),((5,0,4,2,1,3),(12,8,10))]:
            self.assertEqual((self.dist[board],max(lookup(board,ordinary)),sum(lookup(board,additive))),wanted)

    def test_illustration_and_one_move_double_count(self):
        p=self.p
        data=json.loads((Path(__file__).resolve().parents[1]/'src/data/pdb-illustration.json').read_text())
        self.assertEqual(tuple(data['goal']),p['GOAL'])
        self.assertEqual(tuple(map(tuple,data['patterns'])),p['PATTERNS'])
        board=tuple(data['start'])
        self.assertEqual(self.dist[board],1)
        self.assertEqual(data['ordinary'],list(p['lookup'](board,p['ordinary'])))
        self.assertEqual(data['partitioned'],list(p['lookup'](board,p['partitioned'])))
        self.assertGreater(sum(data['ordinary']),self.dist[board])
        self.assertEqual(tuple(map(len,p['ordinary'])),(120,120,30))

    def test_unsolvable_boards_and_invalid_inputs(self):
        p=self.p
        impossible=(2,1,3,4,5,0)
        self.assertNotIn(impossible,self.dist)
        for tables in (p['ordinary'],p['partitioned']):
            self.assertTrue(all(x<inf for x in p['lookup'](impossible,tables)))
        for pattern in ((),(1,1),(0,),(6,),(True,),(1.5,)):
            with self.assertRaises(ValueError):p['build_pdb'](pattern)
        with self.assertRaises(ValueError):p['build_pdb']((1,),1)
        for board in ((0,1),(1,2,3,4,5,5),(1,2,3,4,5,True)):
            with self.assertRaises(ValueError):p['lookup'](board,p['ordinary'])
        with self.assertRaises(ValueError):p['lookup'](p['GOAL'],p['ordinary'][:2])


if __name__ == '__main__':
    unittest.main()
