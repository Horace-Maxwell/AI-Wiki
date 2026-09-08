"""Stereo manuscript consistency; method-level numerical checks are separate."""
from pathlib import Path
import itertools
import json
import re
import types
import unittest
from test_depth_drafts import check_values

ROOT=Path(__file__).resolve().parents[3]
DRAFTS=ROOT/'editorial/pending-010/stereo-vision'
PREP=Path(__file__).resolve().parent

def read(locale):return (DRAFTS/f'{locale}.mdx').read_text()
def header(text):return json.loads(text.split('---',2)[1])
def code(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)

class StereoDraftChecks(unittest.TestCase):
    def test_bilingual_structure_equations_and_answers(self):
        en,zh=read('en'),read('zh');anchors=['intuition','theory','implementation','limitations','exercises','research']
        formulas=lambda t:re.findall(r'^\$\$\n(.*?)\n\$\$$',t,re.S|re.M)
        self.assertEqual(len(formulas(en)),12);self.assertEqual(formulas(en),formulas(zh))
        for locale,text,label in [('en',en,'Answer:'),('zh',zh,'答案：')]:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),anchors)
            exercise=text.split('<h2 id="exercises">',1)[1].split('<h2 id="research">',1)[0]
            self.assertEqual(re.findall(r'^(\d)\. ',exercise,re.M),['1','2','3','4'])
            self.assertEqual(exercise.count(f'<strong>{label}</strong>'),4)
            self.assertEqual(header(text)['locale'],locale);self.assertEqual(header(text)['review'],'written')
            self.assertNotIn('@@',text)

    def test_complete_code_and_actual_output(self):
        program=code(read('en'));self.assertEqual(program,code(read('zh')));self.assertEqual(program,(PREP/'stereo.py').read_text().rstrip())
        api=types.ModuleType('stereo_draft');exec(compile(program,'stereo-draft','exec'),api.__dict__);actual=api.demo()
        check_values(self,actual,json.loads((PREP/'stereo-output.json').read_text()))
        for locale in ['en','zh']:check_values(self,actual,json.loads(re.search(r'```json\n(.*?)\n```',read(locale),re.S).group(1)))
        self.assertEqual(actual['consistent_but_occluded'],2);self.assertEqual(actual['soft_bimodal_mean'],1)
        self.assertEqual(actual['learned_feature_parameters'],6);self.assertLess(actual['learned_loss_after'],actual['learned_loss_before'])

    def test_sources_and_topic_relationships(self):
        meta=json.loads((DRAFTS/'metadata.json').read_text())['stereo-vision'];sources={r['id']:r for r in meta['sources']}
        shared=next(r for r in json.loads((ROOT/'editorial/pending-010/depth-estimation/metadata.json').read_text())['depth-estimation']['sources'] if r['id']=='depth-camera')
        self.assertEqual(sources['depth-camera'],shared);self.assertEqual(len(sources),7)
        known={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(meta['prerequisites']+meta['related'])<=known);self.assertNotIn('stereo-vision',meta['prerequisites'])
        for locale in ['en','zh']:
            text=read(locale);refs=dict(re.findall(r'^\[([^\]]+)\]: (https?://\S+)$',text,re.M));self.assertEqual(set(refs),set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',text)))
            self.assertEqual(set(header(text)['sources']),set(sources))
            self.assertEqual({'depth-camera' if k=='camera' else 'stereo-'+k:v for k,v in refs.items()},{k:s['url'] for k,s in sources.items()})

    def test_exercise_numbers_and_explicit_energy_convention(self):
        api=types.ModuleType('stereo_answers');exec(code(read('en')),api.__dict__)
        self.assertEqual(api.disparity_depth([40],800,.1,20)[0][0],4)
        self.assertEqual(api.disparity_depth([20],400,.1,10)[0][0],4)
        self.assertEqual(api.soft_argmin([0,10,0],.01)[0],1)
        self.assertTrue(api.left_right_check([[0,1,2]],[[1,0,0]],1)[0,2])
        costs=[[0,5,1],[2,7,0],[4,2,3],[7,1,6]]
        def penalty(a,b):return 0 if a==b else 2 if abs(a-b)==1 else 3
        def energy(labels):return sum(c[d] for c,d in zip(costs,labels))+sum(penalty(labels[a],labels[b]) for a,b in itertools.combinations(range(4),2))
        best=min((energy(labels),labels) for labels in itertools.product(range(3),repeat=4))
        self.assertEqual(best,(10,(2,2,2,2)))
        labels,_=api.sgm(api.np.array(costs).reshape(2,2,3),2,3)
        self.assertEqual(energy(tuple(labels.astype(int).flat)),14)

    def test_event_date_precision_and_histories(self):
        meta=json.loads((DRAFTS/'metadata.json').read_text())['stereo-vision'];events=meta['timeline'];self.assertEqual(len(events),4)
        sources={r['id']:r for r in meta['sources']};e=json.loads((ROOT/'editorial/pending-010/source-evidence-010s.json').read_text());history={r['url']:r['firstSubmitted'] for r in e['histories']}
        self.assertEqual(events[0][9],'2001-11');self.assertEqual(events[1][0],2005);self.assertIsNone(events[1][9])
        for event in events:
            self.assertEqual(event[6],['stereo-vision']);self.assertTrue(set(event[7])<=sources.keys())
        for event in events[2:]:
            self.assertEqual(event[9],history[sources[event[7][0]]['url']])
            for locale in ['en','zh']:self.assertIn(event[9],read(locale))
