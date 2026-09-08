"""Draft-level guards; numerical method tests are in test_depth.py."""
from pathlib import Path
import contextlib
import io
import json
import math
import re
import types
import unittest

ROOT=Path(__file__).resolve().parents[3]
DRAFTS=ROOT/'editorial/pending-010/depth-estimation'
PREP=Path(__file__).resolve().parent

def read(locale):return (DRAFTS/f'{locale}.mdx').read_text()
def header(text):return json.loads(text.split('---',2)[1])
def code(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)

def check_values(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:check_values(case,a[key],b[key])
    elif isinstance(a,list):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):check_values(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

class DepthDraftChecks(unittest.TestCase):
    def test_bilingual_structure_and_equations(self):
        en,zh=read('en'),read('zh')
        anchors=['intuition','theory','implementation','limitations','exercises','research']
        for text in [en,zh]:self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),anchors)
        equations=lambda t:re.findall(r'^\$\$\n(.*?)\n\$\$$',t,re.S|re.M)
        self.assertEqual(len(equations(en)),12);self.assertEqual(equations(en),equations(zh))
        self.assertEqual(header(en)['sources'],header(zh)['sources'])
        for text in [en,zh]:self.assertEqual(header(text)['review'],'written');self.assertNotIn('@@',text)

    def test_complete_code_and_displayed_output_are_real(self):
        en,zh=read('en'),read('zh');program=code(en)
        self.assertEqual(program,code(zh));self.assertEqual(program,(PREP/'depth.py').read_text().rstrip())
        api=types.ModuleType('depth_draft_check');exec(compile(program,'depth-draft','exec'),api.__dict__)
        actual=api.demo();saved=json.loads((PREP/'depth-output.json').read_text())
        check_values(self,actual,saved)
        for text in [en,zh]:check_values(self,json.loads(re.search(r'```json\n(.*?)\n```',text,re.S).group(1)),actual)
        self.assertEqual(actual['network_parameters'],29)
        self.assertLess(actual['supervised_loss_after'],actual['supervised_loss_before'])
        self.assertEqual(actual['auto_mask'],[True,False])

    def test_reference_registry_and_topic_links(self):
        metadata=json.loads((DRAFTS/'metadata.json').read_text())['depth-estimation']
        sources={s['id']:s for s in metadata['sources']};self.assertEqual(len(sources),14)
        known={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(metadata['prerequisites']+metadata['related'])<=known)
        self.assertNotIn('depth-estimation',metadata['prerequisites'])
        for locale in ['en','zh']:
            text=read(locale);refs=dict(re.findall(r'^\[([^\]]+)\]: (https?://\S+)$',text,re.M))
            self.assertEqual(set(header(text)['sources']),set(sources))
            self.assertEqual({'depth-'+k:v for k,v in refs.items()},{k:s['url'] for k,s in sources.items()})
            uses=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',text));self.assertEqual(uses,set(refs))

    def test_explained_exercises_and_computed_answers(self):
        for locale,label in [('en','Answer:'),('zh','答案：')]:
            section=read(locale).split('<h2 id="exercises">',1)[1].split('<h2 id="research">',1)[0]
            self.assertEqual(re.findall(r'^(\d)\. ',section,re.M),['1','2','3','4'])
            self.assertEqual(section.count(f'<strong>{label}</strong>'),4)
        api=types.ModuleType('depth_answers');exec(code(read('en')),api.__dict__)
        self.assertAlmostEqual(math.sqrt(sum(x*x for x in [1,0,2])),math.sqrt(5))
        self.assertAlmostEqual(api.log_depth_loss([0,1],[1,1],lam=.5)[0],.375)
        self.assertAlmostEqual(api.log_depth_loss([3,4],[1,1],lam=.5)[0],6.375)
        metrics=api.depth_metrics([2,4],[1,2]);self.assertEqual(metrics['AbsRel'],1);self.assertEqual(metrics['delta1'],0)

    def test_events_match_inspected_submission_histories(self):
        metadata=json.loads((DRAFTS/'metadata.json').read_text())['depth-estimation'];e=json.loads((ROOT/'editorial/pending-010/source-evidence-010s.json').read_text())
        history={r['url']:r['firstSubmitted'] for r in e['histories']};sources={s['id']:s for s in metadata['sources']}
        self.assertEqual(len(metadata['timeline']),5)
        for event in metadata['timeline']:
            self.assertEqual(event[9],history[sources[event[7][0]]['url']]);self.assertEqual(event[0],int(event[9][:4]))
            self.assertEqual(event[6],['depth-estimation'])
            for locale in ['en','zh']:self.assertIn(event[9],read(locale))
