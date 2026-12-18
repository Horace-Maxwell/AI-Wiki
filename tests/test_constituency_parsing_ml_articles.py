"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='constituency-parsing';FORMULAS=9;CODE_LINES=115
FOLDER=ROOT/'editorial/pending-010'/TOPIC
def full(locale):return (ROOT/f'src/content/articles/{locale}/{TOPIC}.mdx').read_text()
def read(locale):return later_animation.strip(full(locale),TOPIC)
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S)[1])
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S)[1]+'\n'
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
import copy,math,unittest


def leftmost_derivations(model,words):
    # Enumerate leftmost rule-expansion histories, not chart intervals.
    nonterminals=set(model['nonterminals']);n=len(words);stack=[((model['start'],),1.)];values=[]
    while stack:
        form,p=stack.pop()
        if len(form)>n:continue
        first=next((i for i,x in enumerate(form) if x in nonterminals),None)
        prefix=form if first is None else form[:first]
        if tuple(words[:len(prefix)])!=prefix:continue
        if first is None:
            if tuple(words)==form:values.append(p)
            continue
        for lhs,rhs,weight in model['rules']:
            if lhs==form[first] and weight>0:stack.append((form[:first]+rhs+form[first+1:],p*weight))
    return values


class ConstituencyChecks(unittest.TestCase):
    def test_attachment_ambiguity_has_two_known_tree_probabilities(self):
        r=m.demo();self.assertEqual(r['result']['positive_tree_count'],2)
        self.assertAlmostEqual(math.exp(r['result']['best_log_probability']),3/4000)
        self.assertAlmostEqual(math.exp(r['result']['inside_log_probability']),21/16000)
        self.assertEqual(r['tree_check']['words'],r['words']);self.assertAlmostEqual(r['tree_check']['probability'],3/4000)
    def test_inside_max_and_count_match_leftmost_enumeration(self):
        r=m.demo();g=m.grammar(r['rules'])
        for words in [r['words'],['I','saw','the','man'],['I'],['unknown']]:
            oracle=leftmost_derivations(g,words);result=m.parse(g,words)
            self.assertEqual(result['positive_tree_count'],len(oracle))
            if oracle:
                self.assertAlmostEqual(math.exp(result['inside_log_probability']),sum(oracle));self.assertAlmostEqual(math.exp(result['best_log_probability']),max(oracle))
            else:self.assertEqual(result['status'],'no_positive_parse')
    def test_catalan_family_checks_combinatorics_and_mass(self):
        g=m.grammar([('S',('S','S'),.4),('S',('a',),.6)])
        for n in range(1,9):
            catalan=math.comb(2*(n-1),n-1)//n;r=m.parse(g,['a']*n)
            self.assertEqual(r['positive_tree_count'],catalan)
            self.assertAlmostEqual(r['best_log_probability'],(n-1)*math.log(.4)+n*math.log(.6))
            self.assertAlmostEqual(math.exp(r['inside_log_probability']),catalan*.4**(n-1)*.6**n)
    def test_every_chart_span_matches_homogeneous_closed_form(self):
        g=m.grammar([('S',('S','S'),.4),('S',('a',),.6)]);r=m.parse(g,['a']*6)
        self.assertEqual(len(r['chart']),21)
        for cell in r['chart']:
            n=cell['end']-cell['start'];self.assertEqual(cell['positive_tree_count'],math.comb(2*n-2,n-1)//n)
    def test_local_normalization_does_not_prove_finite_derivation_mass_one(self):
        r=m.demo()['branching_counterexample'];q=1/3
        self.assertAlmostEqual(q,.25+.75*q*q);self.assertAlmostEqual(1,.25+.75)
        seq=r['finite_height_probabilities'];self.assertTrue(all(a<=b<=q for a,b in zip(seq,seq[1:])))
        self.assertAlmostEqual(seq[-1],q,places=8);self.assertLess(r['partial_mass'],q)
    def test_empty_and_unknown_inputs_return_no_positive_parse(self):
        g=m.grammar([('S',('a',),1)])
        for words in [[],['unknown']]:
            r=m.parse(g,words);self.assertIsNone(r['tree']);self.assertIsNone(r['inside_log_probability']);self.assertEqual(r['positive_tree_count'],0)
    def test_failed_sentence_retains_existing_chart_cells(self):
        g=m.grammar([('S',('A','A'),1),('A',('a',),1)]);r=m.parse(g,['a','unknown'])
        self.assertEqual(r['status'],'no_positive_parse');self.assertEqual(len(r['chart']),1)
    def test_zero_weight_rules_do_not_count_as_positive_trees(self):
        g=m.grammar([('S',('a',),1),('S',('b',),0)])
        self.assertEqual(m.parse(g,['b'])['positive_tree_count'],0)
    def test_estimation_uses_rule_counts_per_parent(self):
        trees=[('S',('A','a'),('B','b')),('S',('A','a'),('B','c'))]
        g=m.estimate(trees);weights={(lhs,rhs):p for lhs,rhs,p in g['rules']}
        self.assertEqual(weights['B',('b',)],.5);self.assertEqual(weights['B',('c',)],.5)
        self.assertAlmostEqual(math.exp(m.parse(g,['a','c'])['inside_log_probability']),.5)
    def test_backpointers_recover_legal_yield_and_probability(self):
        g=m.grammar([('S',('S','S'),.3),('S',('a',),.7)])
        for n in range(1,8):
            r=m.parse(g,['a']*n);check=m.tree_probability(g,r['tree']);self.assertEqual(check['words'],['a']*n);self.assertAlmostEqual(math.log(check['probability']),r['best_log_probability'])
    def test_non_cnf_duplicate_and_unnormalized_rules_are_rejected(self):
        for rules in [[('S',(),1)],[('S',('A',),1),('A',('a',),1)],[('S',('A','B'),1)],
                      [('S',('a',),.5)],[('S',('a',),.5),('S',('a',),.5)],[('S',('a',),float('nan'))]]:
            with self.assertRaises(ValueError):m.grammar(rules)
    def test_estimation_rejects_non_cnf_trees_and_mixed_roots(self):
        for trees in [[],[('S',)],[('S',('A','a'))],[('T','a')]]:
            with self.assertRaises(ValueError):m.estimate(trees)
    def test_budget_is_explicit_and_inputs_are_preserved(self):
        rules=[('S',('S','S'),.4),('S',('a',),.6)];g=m.grammar(rules);before=copy.deepcopy(g);words=['a']*4
        with self.assertRaises(ValueError):m.parse(g,words,max_tokens=3)
        m.parse(g,words);self.assertEqual(g,before);self.assertEqual(words,['a']*4)
    def test_attempt_count_includes_all_binary_rules_and_splits(self):
        g=m.grammar([('S',('S','S'),.4),('S',('a',),.6)])
        for n in range(1,8):self.assertEqual(m.parse(g,['a']*n)['binary_rule_attempts'],math.comb(n+1,3))
    def test_log_space_preserves_tiny_finite_tree_weights(self):
        g=m.grammar([('S',('A','B'),1),('A',('a',),1e-200),('A',('x',),1-1e-200),('B',('b',),1e-200),('B',('x',),1-1e-200)])
        r=m.parse(g,['a','b']);self.assertTrue(math.isfinite(r['inside_log_probability']));self.assertEqual(math.exp(r['inside_log_probability']),0.);self.assertEqual(r['positive_tree_count'],1)


class ConstituencyExplanations(unittest.TestCase):
    def test_printed_rule_counts_attempts_and_posterior(self):
        from fractions import Fraction as Q
        result=m.demo();rules=result['rules']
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
        self.assertAlmostEqual(m.demo()['branching_counterexample']['partial_mass'],float(mass))

class PublicationChecks(unittest.TestCase):
    def test_complete_program_and_bilingual_equations(self):
        en,zh=read('en'),read('zh')
        self.assertEqual(program(en),program(zh));self.assertEqual(program(en),(FOLDER/'example.py').read_text())
        self.assertEqual(len(program(en).splitlines()),CODE_LINES)
        equations=[re.findall(r'^\$\$\n(.*?)\n\$\$$',x,re.S|re.M) for x in (en,zh)]
        self.assertEqual(*equations);self.assertEqual(len(equations[0]),FORMULAS)
    def test_identity_anchors_answers_and_real_internal_links(self):
        for locale in ('en','zh'):
            text=read(locale);data=front(text)
            self.assertEqual(data['review'],'checked');self.assertEqual(data['locale'],locale)
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],'concept')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('**Answer:**' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)
    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources)
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})
    def test_recorded_output_is_reproduced(self):
        equivalent(self,m.demo(),json.loads((FOLDER/'example.stdout.txt').read_text()))
    def test_frozen_files_and_final_review_bindings(self):
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        self.assertEqual((FOLDER/Path(__file__).name).read_bytes(),later_animation.frozen_form(__file__).encode())
        review=json.loads((ROOT/'src/data/reviews.json').read_text())[TOPIC]
        self.assertEqual(review['kind'],'ai-technical-check')
        self.assertEqual({s['source'] for s in review['sourceChecks']},set(front(read('en'))['sources']))
        for locale in ('en','zh'):
            self.assertEqual((FOLDER/f'{locale}.mdx').read_text(),read(locale))
            self.assertEqual(review['files'][locale],hashlib.sha256(full(locale).encode()).hexdigest())
        self.assertEqual(len(review['dependencies']),5)
        for name,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
    def test_responsive_figures_use_the_actual_program(self):
        import xml.etree.ElementTree as ET
        folder=ROOT/'public/examples/nlp'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],m.demo())
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-structured-nlp-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/nlp/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
