"""Self-contained formal checks execute production MDX; no preflight fallback."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import later_animation
ROOT=Path(__file__).resolve().parents[1]
TOPIC='actor-critic';FORMULAS=6;CODE_LINES=57;name='ac';KIND="concept"
FOLDER=ROOT/'editorial/pending-015'/TOPIC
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
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-11,abs_tol=1e-11),(a,b))
    else:case.assertEqual(a,b)
import numpy as np
docs={lang:(front(read(lang)),read(lang),program(read(lang))) for lang in ["en","zh"]}

import copy,itertools

from fractions import Fraction


import random
from policy_optimization_article_support import pg,rf,ac,ga,tr,pp,close_vector,episodes,article_output

class ActorCriticTests(unittest.TestCase):
    def test_termination_versus_time_limit(self):
        self.assertAlmostEqual(ac.td_error(2., 0.4, 10., True), 1.6)
        self.assertAlmostEqual(ac.td_error(2., 0.4, 10., False), 10.6)

    def test_exact_critic_expected_actor_gradient(self):
        theta = [0.2, -0.4, 0.7]
        p = [ac.sigmoid(x) for x in theta]
        values = [pg.evaluate(theta)[0], 0.4*(1-p[1]), p[2]]
        got = [0., 0., 0.]
        for weight, episode in episodes(theta):
            branch = episode[1][0]
            for t, (state, action, reward) in enumerate(episode):
                delta = reward+(0.9*values[branch] if t == 0 else 0.)-values[state]
                got[state] += weight*0.9**t*(action-p[state])*delta
        close_vector(self, got, pg.finite_difference(theta))

    def test_inexact_next_state_value_can_bias(self):
        theta = [0., 0., 0.]
        values = [0.265, 0.2, 1.5]  # right-state value error is +1.
        g0 = sum(w*(episode[0][1]-0.5)*ac.td_error(episode[0][2], values[0],
                     values[episode[1][0]], False) for w, episode in episodes(theta))
        self.assertAlmostEqual(g0-pg.evaluate(theta)[1][0], 0.225)

    def test_inexact_terminal_value_need_not_bias_gradient(self):
        p, incorrect_value = 0.8, 0.7
        g = (1-p)*(0-p)*ac.td_error(0., incorrect_value, 99., True)
        g += p*(1-p)*ac.td_error(1., incorrect_value, 99., True)
        self.assertAlmostEqual(g, p*(1-p))

    def test_first_episode_hand_calculation(self):
        row = ac.train(seed=0, episodes=1)
        close_vector(self, row['logits'], [0., -0.0144, 0.])
        close_vector(self, row['critic'], [0., 0.06, 0.])

    def test_collect_does_not_update_tables(self):
        theta, values = [0., 0., 0.], [0.1, 0.2, 0.3]
        ac.collect(theta, values, random.Random(4))
        self.assertEqual(theta, [0., 0., 0.])
        self.assertEqual(values, [0.1, 0.2, 0.3])

    def test_all_demo_seeds(self):
        for seed in range(8):
            row = ac.train(seed)
            self.assertGreater(row['return'], 0.7)
            self.assertLessEqual(row['return'], 0.8)
            self.assertTrue(math.isfinite(row['critic_max_error']))

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            ac.td_error(0., 0., 0., False, gamma=1.1)
        with self.assertRaises(ValueError):
            ac.train(actor_lr=0.)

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
            self.assertEqual(data['topic'],TOPIC);self.assertEqual(data['kind'],KIND)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count('<strong>Answer:</strong>' if locale=='en' else '<strong>答案：</strong>'),4)
            prose=re.sub(r'```.*?```','',text,flags=re.S)
            for target in re.findall(r'\]\(/'+locale+r'/wiki/([^/]+)/\)',prose):
                self.assertTrue((ROOT/f'src/content/articles/{locale}/{target}.mdx').exists(),target)
    def test_metadata_guides_aliases_and_reference_targets(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())[TOPIC]
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())[TOPIC]
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())[TOPIC]
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        sources=[s['id'] for s in meta['sources']];self.assertEqual(guide['sources'],sources);self.assertEqual(guide['level'],front(read('en'))['level'])
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(front(text)['sources'],sources)
            body=re.sub(r'```.*?```','',text,flags=re.S);body=re.sub(r'`[^`]*`','',body)
            refs=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',body,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',body))
            self.assertEqual(set(refs),used);self.assertEqual(set(refs.values()),{s['url'] for s in meta['sources']})
    def test_recorded_output_is_reproduced(self):
        equivalent(self,article_output(m),json.loads((FOLDER/'example.stdout.txt').read_text()))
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
        folder=ROOT/'public/examples/generative'/TOPIC;data=json.loads((folder/'data.json').read_text())
        self.assertEqual(data['programSHA256'],hashlib.sha256(program(read('en')).encode()).hexdigest())
        equivalent(self,data['result'],article_output(m))
        for locale in ('en','zh'):
            text=read(locale);self.assertEqual(text.count('<figure data-generative-figure='),1)
            for suffix in ('','-mobile'):
                name=f'/examples/generative/{TOPIC}/{locale}{suffix}.svg';self.assertIn(name,text)
                svg=ET.parse(ROOT/'public'/name.lstrip('/')).getroot();self.assertEqual(svg.attrib['role'],'img')
                for tag in ('title','desc'):self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)

if __name__=='__main__':unittest.main()
