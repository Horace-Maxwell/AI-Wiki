"""Check original figure data and geometry against the exact paired MDX programs.

Draft checks by default. A production subclass can set production=True after
registration; it must then read production paths without a draft fallback.
Browser text bounds and complete article rendering are separate checks.
"""
from pathlib import Path
import hashlib,json,math,re,types,unittest,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
TOPICS=('bag-of-words','tf-idf','smoothing-language-models')
NS={'s':'http://www.w3.org/2000/svg'}


class TextFeatureFigureChecks(unittest.TestCase):
    production=False
    @classmethod
    def article_path(cls,topic,locale):
        return ROOT/(f'src/content/articles/{locale}/{topic}.mdx' if cls.production else f'editorial/pending-010/drafts-010aa/{topic}/{locale}.mdx')
    @classmethod
    def setUpClass(cls):
        cls.actual={};cls.data={};cls.code={};cls.svgs={}
        for topic in TOPICS:
            path=cls.article_path(topic,'en');blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
            if len(blocks)!=1:raise ValueError('Expected one full MDX program')
            code=blocks[0]+'\n';module=types.ModuleType(topic)
            exec(compile(code,str(path),'exec'),module.__dict__)
            cls.actual[topic]=module.demo();cls.code[topic]=code
            folder=ROOT/'public/examples/nlp'/topic
            cls.data[topic]=json.loads((folder/'data.json').read_text())
            cls.svgs[topic]=[ET.parse(folder/f'{lang}{suffix}.svg').getroot() for lang in ('en','zh') for suffix in ('','-mobile')]
    def equal_nested(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(set(a),set(b))
            for key in a:self.equal_nested(a[key],b[key])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b):self.equal_nested(x,y)
        elif isinstance(a,float):self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
        else:self.assertEqual(a,b)
    def test_actual_mdx_outputs_and_bilingual_program_fingerprints(self):
        for topic in TOPICS:
            self.equal_nested(self.actual[topic],self.data[topic]['result'])
            self.assertEqual(hashlib.sha256(self.code[topic].encode()).hexdigest(),self.data[topic]['programSHA256'])
            zh=self.article_path(topic,'zh').read_text()
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',zh,re.S),[self.code[topic].rstrip('\n')])
    def test_matrix_all_cells_cf_df_and_collisions(self):
        expected=[[0,1,1,0,1,0],[0,1,1,0,1,0],[0,0,2,0,1,0],[1,0,0,1,0,1]]
        for root in self.svgs['bag-of-words']:
            cells={v.get('data-cell'):int(v.text) for v in root if v.get('data-cell')}
            self.assertEqual(cells,{f'{i}:{j}':value for i,row in enumerate(expected) for j,value in enumerate(row)})
            counts={v.get('data-frequency'):int(v.text) for v in root if v.get('data-frequency')}
            wanted={f'{name}:{j}':f(row[j] for row in expected) for name,f in [('CF',sum),('DF',lambda values:sum(v>0 for v in values))] for j in range(6)}
            self.assertEqual(counts,wanted)
            self.assertEqual({v.get('data-collision'):v.get('data-equal') for v in root if v.get('data-collision')},{'unigram':'true','bigram':'true'})
    def test_idf_values_cosine_and_refitted_statistics(self):
        df=[4,2,2,1,3];terms=['guide','ocean','orbit','satellite','tide']
        for root in self.svgs['tf-idf']:
            labels={v.get('data-idf'):v.text for v in root if v.get('data-idf')}
            for term,d in zip(terms,df):
                self.assertEqual(labels[f'ir:{term}'],f'{math.log(4/d):.4f}')
                self.assertEqual(labels[f'smooth:{term}'],f'{1+math.log(5/(d+1)):.4f}')
            value=next(v for v in root if v.get('data-cosine'))
            self.assertAlmostEqual(float(value.get('data-cosine')),3/math.sqrt(10))
            self.assertEqual(value.text,f'cos(q,d0) = {3/math.sqrt(10):.6f}')
            shift={v.get('data-shift'):v for v in root if v.get('data-shift')}
            for term,old,new in [('satellite',math.log(4),math.log(8/5)),('orbit',math.log(2),math.log(4))]:
                self.assertAlmostEqual(float(shift[term].get('data-old')),old)
                self.assertAlmostEqual(float(shift[term].get('data-new')),new)
            self.assertEqual(next(v.get('data-zero-query') for v in root if v.get('data-zero-query')),'true')
    def test_smoothing_exact_weight_table_counts_and_mass(self):
        expected={'mle':('1/2','0'),'add-k':('3/13','1/13'),'interpolation':('7/24','1/9'),
                  'witten-bell':('7/24','1/9'),'absolute':('7/24','1/9'),'kneser-ney':('3/8','1/24'),
                  'stupid-backoff':('1/2','4/45')}
        for root in self.svgs['smoothing-language-models']:
            table={v.get('data-weight'):v.text for v in root if v.get('data-weight')}
            self.assertEqual(table,{f'{method}:{t}':value for method,pair in expected.items() for t,value in zip(['route','quay'],pair)})
            self.assertEqual({v.get('data-mass'):v.text for v in root if v.get('data-mass')},{'mle':'1','kneser-ney':'1','stupid-backoff':'61/45'})
            self.assertEqual({v.get('data-count'):int(v.text) for v in root if v.get('data-count')},
                {'unigram_counts:quay':8,'unigram_counts:route':3,'predecessor_types:quay':1,'predecessor_types:route':3})
    def test_bar_lengths_match_stated_fixed_scales(self):
        for topic,roots in self.svgs.items():
            for root in roots:
                bars={v.get('data-bar'):v for v in root if v.get('data-bar')}
                tracks={v.get('data-track'):v for v in root if v.get('data-track')}
                self.assertEqual(set(bars),set(tracks));self.assertTrue(bars)
                for key,bar in bars.items():
                    maximum=30 if topic=='bag-of-words' else 3 if topic=='tf-idf' else 8 if key.startswith('count:') else 1.5
                    self.assertEqual(float(bar.get('data-maximum')),maximum)
                    ratio=float(bar.get('width'))/float(tracks[key].get('width'))
                    self.assertAlmostEqual(ratio,float(bar.get('data-value'))/maximum,places=7)
                    self.assertEqual(bar.get('x'),tracks[key].get('x'));self.assertEqual(bar.get('y'),tracks[key].get('y'))
                if topic=='bag-of-words':
                    self.assertEqual({k:float(v.get('data-value')) for k,v in bars.items()},{'dense_cells':24.,'csr_numeric_entries':27.})
                if topic=='smoothing-language-models':
                    self.assertGreater(float(bars['mass:stupid-backoff'].get('width')),float(bars['mass:mle'].get('width')))
    def test_accessible_labels_and_geometry(self):
        for roots in self.svgs.values():
            self.assertEqual(len(roots),4)
            for root in roots:
                self.assertEqual(root.get('role'),'img');self.assertEqual(root.get('aria-labelledby'),'title desc')
                self.assertTrue(root.find('s:title',NS).text);self.assertTrue(root.find('s:desc',NS).text)
                self.assertGreater(len(root.findall('s:text',NS)),20)
                self.assertGreater(len(root.findall('s:rect',NS)),5)
                self.assertNotIn('NaN',ET.tostring(root,encoding='unicode'))
    def test_articles_reference_the_correct_localized_responsive_assets(self):
        for topic in TOPICS:
            for locale in ('en','zh'):
                text=self.article_path(topic,locale).read_text()
                figures=re.findall(r'<figure data-text-feature-figure="'+topic+r'">(.*?)</figure>',text,re.S)
                self.assertEqual(len(figures),1)
                self.assertIn(f'srcSet="/examples/nlp/{topic}/{locale}-mobile.svg"',figures[0])
                self.assertIn(f'src="/examples/nlp/{topic}/{locale}.svg"',figures[0])
                self.assertIn('media="(max-width: 600px)"',figures[0])
                self.assertGreater(len(re.search(r'alt="([^"]+)"',figures[0])[1]),20)


if __name__=='__main__':unittest.main()
