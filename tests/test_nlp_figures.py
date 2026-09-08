"""Numerical and relationship checks for figures from the three NLP drafts.

Executes the MDX program, not the prototype. SVG text bounds and page rendering
are checked separately in Chrome. These tests do not grant publication status.
"""
from pathlib import Path
import hashlib, json, math, re, types, unittest, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TOPICS = ['nlp-overview', 'linguistic-structure', 'text-normalization']
NS = {'s':'http://www.w3.org/2000/svg'}


class NLPFigureChecks(unittest.TestCase):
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
                self.assertGreater(len(root.findall('s:rect',NS)),10)

    def test_task_bars_plot_the_computed_accuracy_on_a_fixed_scale(self):
        for root in self.svgs['nlp-overview']:
            children=list(root);bars=[x for x in children if x.get('data-condition')]
            self.assertEqual(len(bars),6)
            self.assertEqual({(x.get('data-condition'),x.get('data-policy')) for x in bars},
                             {(condition,policy) for condition in ['plain','contrast','negation'] for policy in ['bag','last-clause']})
            for bar in bars:
                value=self.actual['nlp-overview']['results'][bar.get('data-policy')][bar.get('data-condition')]['accuracy']
                self.assertEqual(float(bar.get('data-value')),value)
                track=children[children.index(bar)-1]
                self.assertAlmostEqual(float(bar.get('width'))/float(track.get('width')),value,places=4)

    def test_dependency_edges_preserve_both_actual_head_arrays(self):
        expected=set()
        for name,item in self.actual['linguistic-structure']['readings'].items():
            for edge in item['dependency']['edges']:expected.add((name,edge['head'],edge['dependent'],edge['relation']))
        self.assertEqual(len(expected),12)
        for root in self.svgs['linguistic-structure']:
            edges=[x for x in root if x.get('data-reading')]
            actual={(x.get('data-reading'),int(x.get('data-head')),int(x.get('data-dependent')),x.get('data-relation')) for x in edges}
            self.assertEqual(actual,expected);self.assertEqual(len(edges),12)
            nodes=[x.get('data-node') for x in root if x.get('data-node')]
            self.assertEqual(set(nodes),{f'{reading}-{i}' for reading in ['verb_attachment','noun_attachment'] for i in range(7)})

    def test_normalization_key_counts_and_bar_lengths_match_the_collision_audit(self):
        for root in self.svgs['text-normalization']:
            children=list(root);bars=[x for x in children if x.get('data-policy')]
            self.assertEqual(len(bars),3)
            for bar in bars:
                result=self.actual['text-normalization']['audits'][bar.get('data-policy')]
                self.assertEqual(int(bar.get('data-keys')),result['distinct_keys'])
                self.assertEqual(int(bar.get('data-raw')),result['distinct_raw'])
                track=children[children.index(bar)-1]
                self.assertAlmostEqual(float(bar.get('width'))/float(track.get('width')),result['distinct_keys']/result['distinct_raw'],places=4)

    def test_highlighted_cells_and_rendered_characters_use_the_actual_offset_trace(self):
        result=self.actual['text-normalization']['offset_example']
        for root in self.svgs['text-normalization']:
            children=list(root)
            for row in ['raw','normalized']:
                chars=list(result[row]);span=result[row+'_codepoint_span']
                cells=[x for x in children if x.get('data-span-row')==row]
                self.assertEqual(len(cells),len(chars))
                self.assertEqual([int(x.get('data-index')) for x in cells if x.get('data-selected')=='true'],list(range(*span)))
                for index,cell in enumerate(cells):
                    self.assertEqual(int(cell.get('data-index')),index)
                    label=children[children.index(cell)+1]
                    self.assertEqual(label.text,'·' if chars[index]==' ' else chars[index])


if __name__=='__main__':unittest.main()
