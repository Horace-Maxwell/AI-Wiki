"""Numerical and relationship checks for figures from the three NLP drafts.

Executes the MDX program, not the prototype. SVG text bounds and page rendering
are checked separately in Chrome. These tests do not grant publication status.
"""
from pathlib import Path
import hashlib, json, math, re, types, unittest, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ['tokenization', 'stemming-lemmatization', 'ngram-models']
NS = {'s':'http://www.w3.org/2000/svg'}


class SegmentationFigureChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.actual={}; cls.data={}; cls.code={}; cls.svgs={}
        for topic in TOPICS:
            path=ROOT/f'editorial/pending-010/{topic}/en.mdx'
            blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
            if len(blocks)!=1: raise ValueError('One complete program required')
            code=blocks[0]+'\n'; module=types.ModuleType(topic)
            exec(compile(code,str(path),'exec'),module.__dict__)
            cls.actual[topic]=module.demo();cls.code[topic]=code
            folder=ROOT/'public/examples/nlp'/topic
            cls.data[topic]=json.loads((folder/'data.json').read_text())
            cls.svgs[topic]=[ET.parse(folder/f'{lang}{suffix}.svg').getroot() for lang in ['en','zh'] for suffix in ['', '-mobile']]

    def equal_nested(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(set(a),set(b))
            for key in a:self.equal_nested(a[key],b[key])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b):self.equal_nested(x,y)
        elif isinstance(a,float):self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
        else:self.assertEqual(a,b)

    def test_stored_results_and_fingerprints_match_actual_mdx(self):
        for topic in TOPICS:
            self.equal_nested(self.actual[topic],self.data[topic]['result'])
            self.assertEqual(self.data[topic]['programSHA256'],hashlib.sha256(self.code[topic].encode()).hexdigest())
            zh=(ROOT/f'editorial/pending-010/{topic}/zh.mdx').read_text()
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',zh,re.S)[0]+'\n',self.code[topic])

    def test_all_assets_have_accessible_labels_and_nonempty_geometry(self):
        for roots in self.svgs.values():
            self.assertEqual(len(roots),4)
            for root in roots:
                self.assertEqual(root.get('role'),'img')
                self.assertEqual(root.get('aria-labelledby'),'title desc')
                self.assertTrue(root.find('s:title',NS).text)
                self.assertTrue(root.find('s:desc',NS).text)
                self.assertGreater(len(root.findall('s:text',NS)),10)
                self.assertGreater(len(root.findall('s:rect',NS)),5)

    def test_token_cost_bars_exact_spans_and_offsets(self):
        r=self.actual['tokenization']
        for root in self.svgs['tokenization']:
            children=list(root)
            for name in ['longest','optimal']:
                bar=next(x for x in children if x.get('data-cost')==name)
                track=children[children.index(bar)-1];cost=r['segmentations'][name]['total_cost']
                self.assertEqual(float(bar.get('data-value')),cost)
                self.assertAlmostEqual(float(bar.get('width'))/float(track.get('width')),cost/5,places=4)
                path=next(x for x in children if x.get('data-path')==name).text
                for token in r['segmentations'][name]['tokens']:
                    a,b=token['codepoint_span'];self.assertIn(f"{token['text']} [{a},{b})",path)
                score=next(x for x in children if x.get('data-score')==name).text
                self.assertEqual(score,f"F1 {r['declared_gold_scores'][name]['f1']:.0f}")
            rows=[[x.text for x in children if x.get('data-offset-row')==str(i)] for i in range(2)]
            self.assertEqual(rows,[['Café','[0, 4]','[0, 5]'],['研究','[5, 7]','[6, 12]']])

    def test_porter_all_stages_and_remaining_lemma_ambiguity(self):
        r=self.actual['stemming-lemmatization']
        for root in self.svgs['stemming-lemmatization']:
            children=list(root);stages=[x for x in children if x.get('data-stage')]
            self.assertEqual([x.get('data-stage') for x in stages],[v['step'] for v in r['trace']['stages']])
            for element,row in zip(stages,r['trace']['stages']):
                self.assertEqual(element.get('data-changed'),str(row['changed']).lower())
                index=children.index(element)
                self.assertEqual([x.text for x in children[index+1:index+4]],[row['step'],row['after'],str(row['measure_after'])])
            text=' '.join(x.text or '' for x in root.findall('s:text',NS))
            for word in ['university','universe']:self.assertIn(word+' → univers',text)
            self.assertIn('saw → saw / see',text);self.assertIn('unlistedword → []',text)

    def test_ngram_mass_is_normalized_and_bar_lengths_are_probabilities(self):
        expected=[3/11,1/11,1/11,1/11,5/11]
        for root in self.svgs['ngram-models']:
            children=list(root);bars=[x for x in children if x.get('data-mass-index')]
            self.assertEqual(len(bars),5)
            self.assertAlmostEqual(sum(float(x.get('data-value')) for x in bars),1.)
            for i,(bar,value) in enumerate(zip(bars,expected)):
                self.assertEqual(int(bar.get('data-mass-index')),i)
                self.assertAlmostEqual(float(bar.get('data-value')),value)
                track=children[children.index(bar)-1]
                self.assertAlmostEqual(float(bar.get('width'))/float(track.get('width')),value,places=4)

    def test_sentence_likelihood_labels_match_the_complete_scored_inputs(self):
        r=self.actual['ngram-models']
        for root in self.svgs['ngram-models']:
            entries=[x for x in root if x.get('data-probability')];self.assertEqual(len(entries),9)
            for item in entries:
                name,condition=item.get('data-probability').split(':')
                score=r['results'][name]['test_scores'][condition]
                self.assertEqual(score['prediction_events'],4)
                self.assertAlmostEqual(float(item.get('data-value')),score['probability'])
                if name.endswith('half'):self.assertAlmostEqual(float('0'+item.text),score['probability'],delta=.000005)
                elif '/' in item.text:
                    a,b=map(int,item.text.split('/'));self.assertAlmostEqual(a/b,score['probability'])
                else:self.assertEqual(float(item.text),score['probability'])


if __name__=='__main__':unittest.main()
