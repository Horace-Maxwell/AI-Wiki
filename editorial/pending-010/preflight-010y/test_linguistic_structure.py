import copy
import unittest
import linguistic_structure as m


class StructureChecks(unittest.TestCase):
    def test_distinct_brackets_preserve_identical_surface_tokens(self):
        words,trees=m.examples();a,b=[m.tree_info(t,words) for t in trees.values()]
        self.assertEqual(a['tokens'],b['tokens']);self.assertEqual(len(a['tokens']),7)
        self.assertNotEqual(a['brackets'],b['brackets'])
        self.assertNotIn(['NP',2,7],a['spans_half_open']);self.assertIn(['NP',2,7],b['spans_half_open'])
        for info in [a,b]:self.assertIn(['S',0,7],info['spans_half_open']);self.assertIn(['PP',4,7],info['spans_half_open'])

    def test_tree_traversal_preserves_inputs_and_half_open_units(self):
        words,trees=m.examples();before=copy.deepcopy(trees);r=m.tree_info(trees['verb_attachment'],words)
        self.assertEqual(before,trees);self.assertIn(['PN',0,1],r['spans_half_open']);self.assertIn(['N',6,7],r['spans_half_open'])
        with self.assertRaises(ValueError):m.tree_info(trees['verb_attachment'],list(reversed(words)))

    def test_basic_dependencies_have_one_root_and_n_minus_one_word_edges(self):
        for name,depth in [('verb_attachment',2),('noun_attachment',3)]:
            heads,relations=m.annotations(name);r=m.dependency_info(heads,relations)
            self.assertEqual(r['root'],1);self.assertEqual(r['word_edges'],6);self.assertEqual(len(r['edges']),6);self.assertEqual(r['maximum_depth'],depth)

    def test_only_attachment_head_and_relation_change(self):
        ah,ar=m.annotations('verb_attachment');bh,br=m.annotations('noun_attachment')
        self.assertEqual([i for i,(a,b) in enumerate(zip(ah,bh)) if a!=b],[6])
        self.assertEqual([i for i,(a,b) in enumerate(zip(ar,br)) if a!=b],[6])
        self.assertEqual((ah[6],ar[6]),(1,'obl'));self.assertEqual((bh[6],br[6]),(3,'nmod'))

    def test_annotation_view_does_not_relabel_subjects_as_semantic_agents(self):
        words,_=m.examples();a=m.annotation_view(words,*m.annotations('verb_attachment'));b=m.annotation_view(words,*m.annotations('noun_attachment'))
        self.assertEqual(a['subjects'],['Maya']);self.assertEqual(a['objects'],['scientist']);self.assertNotIn('agents',a)
        self.assertEqual(a['obliques'],['drone']);self.assertEqual(b['obliques'],[])
        self.assertEqual(b['nominal_modifiers'],[{'head':'scientist','modifier':'drone'}])

    def test_root_does_not_hide_a_disconnected_cycle(self):
        with self.assertRaisesRegex(ValueError,'cycle'):m.dependency_info([-1,2,1],['root','dep','dep'])
        with self.assertRaisesRegex(ValueError,'cycle'):m.dependency_info([-1,1],['root','dep'])

    def test_invalid_roots_heads_and_relations_are_rejected(self):
        cases=[([],[]),([-1,-1],['root','root']),([1,0],['dep','dep']),([-1,2],['root','dep']),([-1,True],['root','dep']),([-1,0],['dep','root']),([-1],[''])]
        for heads,relations in cases:
            with self.assertRaises(ValueError):m.dependency_info(heads,relations)

    def test_enhanced_multihead_graph_is_outside_basic_tree_contract(self):
        with self.assertRaises(ValueError):m.dependency_info([-1,[0,2],0],['root','dep','dep'])
        self.assertEqual(m.dependency_info([-1],['root'])['maximum_depth'],0)

    def test_feature_domains_intersect_without_changing_the_inputs(self):
        a={'Number':{'Sing','Plur'},'Person':{'3'}};b={'Number':{'Plur'}};before=copy.deepcopy((a,b))
        self.assertEqual(m.unify(a,b),{'Number':frozenset(['Plur']),'Person':frozenset(['3'])});self.assertEqual((a,b),before)
        self.assertEqual(m.unify(a,b),m.unify(b,a))

    def test_omitted_feature_is_unconstrained_and_conflict_has_no_solution(self):
        self.assertEqual(m.unify({}, {'Number':{'Sing'}}),{'Number':frozenset(['Sing'])})
        self.assertEqual(m.unify({},{}),{})
        self.assertIsNone(m.unify({'Number':{'Sing'}},{'Number':{'Plur'}}))

    def test_number_is_not_always_recoverable_from_the_noun_surface(self):
        self.assertEqual(m.number_readings('fish','swim'),[{'Number':['Plur']}])
        self.assertEqual(m.number_readings('fish','swims'),[{'Number':['Sing']}])
        self.assertEqual(m.number_readings('cat','swim'),[]);self.assertEqual(m.number_readings('cats','swim'),[{'Number':['Plur']}])
        with self.assertRaises(ValueError):m.number_readings('I','swim')

    def test_invalid_feature_structures(self):
        for value in [{'Number':set()},{'Number':'Sing'},{'':{'Sing'}},{'Number':{1}},[]]:
            with self.assertRaises(ValueError):m.unify(value,{})

    def test_invalid_tree_shape_and_depth(self):
        for tree in ['Maya',m.node('NP'),('NP',['Maya']),m.node('NP','two words'),m.node('NP','('),m.node('bad label','x')]:
            with self.assertRaises(ValueError):m.tree_info(tree)
        deep=m.node('N','x')
        for _ in range(66):deep=m.node('NP',deep)
        with self.assertRaises(ValueError):m.tree_info(deep)

    def test_surface_traversal_can_hold_other_scripts_without_imposing_english_agreement(self):
        info=m.tree_info(m.node('S',m.node('NP','鱼'),m.node('VP','游泳')),['鱼','游泳'])
        self.assertEqual(info['spans_half_open'][-1],['S',0,2])
        with self.assertRaises(ValueError):m.annotation_view(['short'],*m.annotations('verb_attachment'))
        with self.assertRaises(ValueError):m.annotations('unseen')


if __name__=='__main__':unittest.main()
