"""Formal checks execute the production linguistic-structure article, not a preflight import."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='linguistic-structure';FORMULAS=5;CODE_LINES=113
FOLDER=ROOT/'editorial/pending-010'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S).group(1))
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)+'\n'
m=types.ModuleType(TOPIC)
exec(compile(program(read('en')),TOPIC+'-production-mdx','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

import copy
import unittest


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



class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in [en,zh]]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)

    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ['en','zh']:
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale);self.assertEqual(data['topic'],TOPIC)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)

    def test_metadata_guides_aliases_and_actual_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources)
        for locale in ['en','zh']:
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})

    def test_recorded_output_is_reproduced_with_declared_tolerance(self):
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))

    def test_frozen_six_files_and_review_dependencies(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC];self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ['en','zh']:
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    def test_responsive_figures_bind_the_actual_program_output(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ['en','zh']:
            text=read(locale);self.assertEqual(text.count('<figure data-nlp-figure='),1)
            for suffix in ['','-mobile']:
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ['title','desc']:self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
