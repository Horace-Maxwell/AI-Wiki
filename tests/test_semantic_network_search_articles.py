"""Finite interpretations, relation joins, proof paths and default diagnostics."""
import contextlib,copy,io,random,re,unittest
from itertools import product
from pathlib import Path

ARTICLES=Path(__file__).resolve().parents[1]/'src/content/articles'
def example():
    from test_sample_articles import example as published
    return published('semantic-networks')

def closure(nodes,edges):
    # Relational joins to a fixed point, not the implementation's BFS.
    subclasses={(a,a) for a,kind in nodes.items() if kind=='class'}
    subclasses|={(a,b) for a,r,b in edges if r=='is-a'}
    members={(a,b) for a,r,b in edges if r=='instance-of'}
    while True:
        old=(len(subclasses),len(members))
        subclasses|={(a,d) for a,b in subclasses for c,d in subclasses if b==c}
        members|={(a,d) for a,b in members for c,d in subclasses if b==c}
        if old==(len(subclasses),len(members)):break
    return {'is-a':subclasses,'instance-of':members,
            'part-of':{(a,b) for a,r,b in edges if r=='part-of'}}

def proof_paths(nodes,edges,source,relation,target):
    if relation=='part-of':
        return [(i,) for i,row in enumerate(edges) if tuple(row)==(source,relation,target)]
    found=[];stack=[(source,(),frozenset([source]))]
    while stack:
        at,path,seen=stack.pop()
        if at==target:found.append(path)
        allowed='instance-of' if nodes[at]=='individual' else 'is-a'
        for i,(a,r,b) in enumerate(edges):
            if a==at and r==allowed and b not in seen:
                stack.append((b,path+(i,),seen|{b}))
    return found

class SemanticNetworkChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.ns=example();cls.Net=cls.ns['SemanticNet']

    def check_query(self,nodes,edges,net,a,r,b,entailed=None):
        expected=(a,b) in closure(nodes,edges)[r] if entailed is None else entailed
        out=net.query(a,r,b)
        self.assertEqual(out['status'],'entailed' if expected else 'unknown')
        paths=proof_paths(nodes,edges,a,r,b)
        self.assertEqual(out['path'],min(paths,key=lambda x:(len(x),x)) if paths else None)
        return out

    def test_all_small_type_models_not_graph_traversal(self):
        cs=('a','b','c');nodes=dict.fromkeys(cs,'class');nodes['u']='individual'
        pool=[(a,'is-a',b) for a in cs for b in cs if a!=b]
        count=0
        for mask in range(64):
            sub=tuple(e for i,e in enumerate(pool) if mask>>i&1)
            for membership in range(8):
                edges=sub+tuple(('u','instance-of',c) for i,c in enumerate(cs) if membership>>i&1)
                net=self.Net(nodes,edges)
                # Domain {u,z}; class extensions are arbitrary subsets of it.
                # z supplies a fresh witness to a missing subclass consequence.
                models=[]
                for masks in product(range(4),repeat=3):
                    sets=dict(zip(cs,masks))
                    if all(not sets[a]&~sets[b] for a,_,b in sub) and all(
                        sets[c]&1 for i,c in enumerate(cs) if membership>>i&1):models.append(sets)
                self.assertTrue(models)
                for a,b in product(cs,repeat=2):
                    self.check_query(nodes,edges,net,a,'is-a',b,all(not m[a]&~m[b] for m in models))
                for c in cs:self.check_query(nodes,edges,net,'u','instance-of',c,all(m[c]&1 for m in models))
                count+=1
        self.assertEqual(count,512)

    def test_typed_join_oracle_and_parts_exhaustive(self):
        nodes={'a':'class','b':'class','u':'individual','v':'individual'}
        pool=[('a','is-a','b'),('b','is-a','a')]+[(i,'instance-of',c) for i in ('u','v') for c in ('a','b')]+[
            ('u','part-of','v'),('v','part-of','u')]
        for mask in range(256):
            edges=tuple(e for i,e in enumerate(pool) if mask>>i&1);net=self.Net(nodes,edges)
            for r,kinds in self.Net.schema.items():
                for a,b in product(nodes,repeat=2):
                    if (nodes[a],nodes[b])==kinds:self.check_query(nodes,edges,net,a,r,b)

    def test_seeded_graphs_defaults_and_input_preservation(self):
        rng=random.Random(563021)
        for k in range(200):
            cs=[f'c{i}' for i in range(k%6)];inds=[f'u{i}' for i in range(k%4)]
            nodes={x:'class' for x in cs}|{x:'individual' for x in inds}
            edges=[]
            for r,kinds in self.Net.schema.items():
                for a,b in product(nodes,repeat=2):
                    if (nodes[a],nodes[b])==kinds and rng.randrange(5)==0:
                        edges.extend([[a,r,b] for _ in range(rng.randrange(1,3))])
            defaults=[[rng.choice(cs),rng.choice(['x','y']),rng.choice(['red','blue'])]
                      for _ in range(rng.randrange(8))] if cs else []
            before=copy.deepcopy((nodes,edges,defaults));net=self.Net(nodes,edges,defaults)
            rel=closure(nodes,edges)
            for r,kinds in self.Net.schema.items():
                for a,b in product(nodes,repeat=2):
                    if (nodes[a],nodes[b])==kinds:self.check_query(nodes,edges,net,a,r,b)
            for ind in inds:
                for slot in ('x','y','absent'):
                    want=[(v,c,d) for d,(c,s,v) in enumerate(defaults) if s==slot and (ind,c) in rel['instance-of']]
                    out=net.default_values(ind,slot)
                    self.assertEqual([(v,c,d) for v,c,d,_ in out['supports']],want)
                    values=tuple(dict.fromkeys(v for v,_,_ in want))
                    self.assertEqual(out['values'],values)
                    self.assertEqual(out['status'],'unknown' if not values else 'candidate' if len(values)==1 else 'conflict')
                    for value,owner,did,path in out['supports']:
                        self.assertEqual(path,net.query(ind,'instance-of',owner)['path'])
            self.assertEqual((nodes,edges,defaults),before)
            nodes.clear();edges.clear();defaults.clear()
            self.assertEqual(net.nodes,before[0]);self.assertEqual(net.edges,tuple(map(tuple,before[1])))
            self.assertEqual(net.defaults,tuple(map(tuple,before[2])))

    def test_shortest_witness_cycles_duplicates_and_renaming(self):
        ns=self.ns;nodes=ns['NODES'];edges=ns['EDGES'];net=ns['net']
        self.assertEqual(net.query('unit7','instance-of','equipment')['path'],(6,3,0))
        self.assertEqual(net.query('equipment','is-a','equipment')['path'],())
        for extra in ((('equipment','is-a','field_recorder'),), (edges[6],),
                      (('unit7','instance-of','equipment'),)):
            altered=edges+extra
            for order in (altered,tuple(reversed(altered))):
                n=self.Net(nodes,order)
                self.check_query(nodes,order,n,'unit7','instance-of','equipment')
                self.check_query(nodes,order,n,'field_recorder','is-a','equipment')
        names={x:f'{i}:字段\n{x}' for i,x in enumerate(nodes)}
        renamed={names[x]:kind for x,kind in nodes.items()}
        re=[(names[a],r,names[b]) for a,r,b in edges]
        renamed_net=self.Net(renamed,re)
        self.assertEqual(renamed_net.query(names['unit7'],'instance-of',names['equipment']),
                         net.query('unit7','instance-of','equipment'))

    def test_part_paths_are_not_type_or_direct_part_consequences(self):
        net=self.ns['net'];edges=self.ns['EDGES']
        self.assertEqual(net.query('capsule7','instance-of','equipment')['status'],'unknown')
        self.assertEqual(net.query('capsule7','part-of','kit7')['status'],'unknown')
        # Executed bad shortcut: close every edge regardless of relation label.
        pairs={(a,b) for a,r,b in edges}
        while True:
            old=len(pairs);pairs|={(a,d) for a,b in pairs for c,d in pairs if b==c}
            if len(pairs)==old:break
        self.assertIn(('capsule7','equipment'),pairs);self.assertIn(('capsule7','kit7'),pairs)
        # Direct counter-interpretation: only unit7 belongs to equipment, and
        # part relation contains the input pairs only. Both assertions hold.
        equipment={'unit7'};parts={('capsule7','unit7'),('unit7','kit7')}
        self.assertNotIn('capsule7',equipment);self.assertNotIn(('capsule7','kit7'),parts)

    def test_default_conflicts_no_priority_or_logical_truth(self):
        ns=self.ns;net=ns['net'];nodes=ns['NODES'];edges=ns['EDGES']
        out=net.default_values('unit7','transport')
        self.assertEqual(out,{'status':'conflict','values':('soft-pouch','rigid-case'),
            'supports':(('soft-pouch','portable',0,(6,4)),('rigid-case','calibrated',1,(6,5)))})
        self.assertEqual(net.default_values('unit7','inspection')['status'],'candidate')
        self.assertEqual(net.default_values('capsule7','transport')['status'],'unknown')
        rows=(('portable','transport','soft-pouch'),)
        one=self.Net(nodes,edges,rows)
        self.assertEqual(one.default_values('unit7','transport')['status'],'candidate')
        for extra in (('field_recorder','transport','rigid-case'),('portable','transport','rigid-case')):
            self.assertEqual(self.Net(nodes,edges,rows+(extra,)).default_values('unit7','transport')['status'],'conflict')
        repeated=self.Net(nodes,edges,rows+rows).default_values('unit7','transport')
        self.assertEqual(repeated['status'],'candidate');self.assertEqual(len(repeated['supports']),2)
        for order in (ns['DEFAULTS'],tuple(reversed(ns['DEFAULTS']))):
            self.assertEqual(set(self.Net(nodes,edges,order).default_values('unit7','transport')['values']),
                             {'soft-pouch','rigid-case'})

    def test_validation_empty_network_and_sort_boundaries(self):
        self.assertEqual(self.Net({},()).edges,())
        nodes={'c':'class','u':'individual'}
        for bad_nodes,edges,defaults in [(None,(),()),({'':'class'},(),()),({'x':'unknown'},(),()),
            ({True:'class'},(),()),(nodes,None,()),(nodes,[['u','instance-of']],()),
            (nodes,[['u','is-a','c']],()),(nodes,[['c','instance-of','c']],()),
            (nodes,[['u','part-of','c']],()),(nodes,[['u','unknown','c']],()),
            (nodes,[['u','instance-of','missing']],()),(nodes,[['u',True,'c']],()),
            (nodes,(),[['u','x','v']]),(nodes,(),[['c','','v']])]:
            with self.assertRaises(ValueError):self.Net(bad_nodes,edges,defaults)
        net=self.Net(nodes,())
        for q in [('u','instance-of','missing'),([], 'is-a','c'),('c','part-of','u'),('c','instance-of','c')]:
            with self.assertRaises(ValueError):net.query(*q)
        for q in [('c','x'),([], 'x'),('u',''),('u',False)]:
            with self.assertRaises(ValueError):net.default_values(*q)

    def test_bilingual_code_equations_and_anchors(self):
        paths=[ARTICLES/l/'semantic-networks.mdx' for l in ('en','zh')]
        texts=[p.read_text() for p in paths]
        for pattern in (r'```python\n([\s\S]*?)```',r'\$\$([\s\S]*?)\$\$'):
            self.assertEqual(*[re.findall(pattern,t) for t in texts])
        for t in texts:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',t),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(len(re.findall(r'<strong>(?:Answer:|答案：)</strong>',t)),4)

if __name__=='__main__':unittest.main()
