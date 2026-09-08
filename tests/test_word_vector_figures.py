"""Numerical and geometric checks for original word-vector teaching figures.

Default executes complete drafts. Production subclass must use production paths
without fallback. Browser typography and full pages require separate evidence.
"""
from pathlib import Path
import hashlib,json,math,re,types,unittest,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
TOPICS=('word2vec','glove','fasttext')


class WordVectorFigureChecks(unittest.TestCase):
    production=False
    @classmethod
    def article_path(cls,topic,locale):
        return ROOT/(f'src/content/articles/{locale}/{topic}.mdx' if cls.production else f'editorial/pending-010/drafts-010ab/{topic}/{locale}.mdx')
    @classmethod
    def setUpClass(cls):
        cls.actual={};cls.data={};cls.code={};cls.svgs={}
        for topic in TOPICS:
            path=cls.article_path(topic,'en');blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)
            if len(blocks)!=1:raise ValueError('Expected one complete MDX program')
            code=blocks[0]+'\n';m=types.ModuleType(topic);exec(compile(code,str(path),'exec'),m.__dict__)
            cls.actual[topic]=m.demo();cls.code[topic]=code;folder=ROOT/'public/examples/nlp'/topic
            cls.data[topic]=json.loads((folder/'data.json').read_text())
            cls.svgs[topic]=[ET.parse(folder/f'{lang}{suffix}.svg').getroot() for lang in ('en','zh') for suffix in ('','-mobile')]
    def equal_nested(self,a,b):
        if isinstance(a,dict):
            self.assertEqual(set(a),set(b))
            for k in a:self.equal_nested(a[k],b[k])
        elif isinstance(a,list):
            self.assertEqual(len(a),len(b))
            for x,y in zip(a,b):self.equal_nested(x,y)
        elif isinstance(a,float):self.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
        else:self.assertEqual(a,b)
    def test_every_data_value_matches_executed_mdx_and_bilingual_code(self):
        for t in TOPICS:
            self.equal_nested(self.actual[t],self.data[t]['result'])
            self.assertEqual(hashlib.sha256(self.code[t].encode()).hexdigest(),self.data[t]['programSHA256'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',self.article_path(t,'zh').read_text(),re.S),[self.code[t].rstrip('\n')])
    def test_all_loss_polyline_points_encode_actual_iteration_values(self):
        for t in TOPICS:
            traces={k:v['loss_trace'] for k,v in self.actual[t]['runs'].items()} if t=='word2vec' else {t:self.actual[t]['loss_trace']}
            for root in self.svgs[t]:
                drawn={e.get('data-trace'):e for e in root if e.get('data-trace')};self.assertEqual(set(drawn),set(traces))
                for k,values in traces.items():
                    e=drawn[k];xy=[tuple(map(float,p.split(','))) for p in e.get('points').split()]
                    self.assertEqual(len(xy),len(values));maximum=6 if t=='glove' else 2.5
                    self.assertEqual(float(e.get('data-maximum')),maximum)
                    x,y,w,h=[float(e.get('data-'+a)) for a in ['x','y','width','height']]
                    for i,(px,py) in enumerate(xy):
                        self.assertAlmostEqual((px-x)/w,i/(len(values)-1),places=7)
                        self.assertAlmostEqual((y+h-py)*maximum/h,values[i],places=7)
                    labels=[n.text for n in root if n.get('data-endpoints')==k]
                    self.assertEqual(labels,[f'{values[0]:.6f} → {values[-1]:.6f}'])
    def test_noise_laws_and_duplicate_gradient_hand_values(self):
        wanted={'1.0':[1/17,16/17],'0.75':[1/9,8/9],'0.5':[1/5,4/5]}
        self.equal_nested(self.data['word2vec']['noise_comparison'],wanted)
        for root in self.svgs['word2vec']:
            bars={e.get('data-bar'):float(e.get('data-value')) for e in root if e.get('data-bar')}
            self.equal_nested(bars,{'noise:'+k:v[1] for k,v in wanted.items()})
            self.assertEqual([float(e.get('data-duplicate-gradient')) for e in root if e.get('data-duplicate-gradient')],[1.])
        self.assertEqual(self.actual['word2vec']['hand']['sgns']['binary_scores'],[.5,.5,.5])
        self.assertAlmostEqual(self.actual['word2vec']['hand']['sgns_loss'],3*math.log(2))
    def test_cooccurrence_cells_are_recounted_from_sentence_positions(self):
        r=self.actual['glove'];vocab=r['vocabulary'];expected=[[0.]*len(vocab) for _ in vocab]
        for row in r['training']:
            for i,word in enumerate(row):
                for j,other in enumerate(row):
                    if 0<abs(i-j)<=2:expected[vocab.index(word)][vocab.index(other)]+=1/abs(i-j)
        self.equal_nested(r['cooccurrences'],expected)
        for root in self.svgs['glove']:
            values={e.get('data-cell'):float(e.text) for e in root if e.get('data-cell')}
            self.assertEqual(values,{f'{i}:{j}':x for i,row in enumerate(expected) for j,x in enumerate(row)})
        self.assertEqual(self.data['glove']['aba_counts'],[[1,2],[2,0]])
        self.assertEqual(sum(x>0 for row in expected for x in row),20)
    def test_glove_weight_and_nonidentifiability_hand_values(self):
        samples=self.data['glove']['weight_samples'];self.assertEqual(samples['x'],[0,.5,1,2,3,5])
        wanted=[0]+[(x/3)**.75 for x in [.5,1,2]]+[1,1];self.equal_nested(samples['f'],wanted)
        for root in self.svgs['glove']:
            bars={e.get('data-bar'):float(e.get('data-value')) for e in root if e.get('data-bar')}
            self.equal_nested({k:bars[k] for k in bars if k.startswith('weight:')},{f'weight:{x:g}':f for x,f in zip(samples['x'],wanted)})
            self.assertAlmostEqual(bars['cos:old_word_cosine'],1/math.sqrt(2))
            self.assertAlmostEqual(bars['cos:new_word_cosine'],4/math.sqrt(17))
        self.equal_nested(self.actual['glove']['nonidentifiability']['old_pair_scores'],self.actual['glove']['nonidentifiability']['new_pair_scores'])
    def test_fasttext_occurrences_collision_and_legacy_byte_example(self):
        tokens=['cats','<ca','<cat','cat','cats','ats','ats>','ts>'];rows=[1,36,18,8,32,43,14,54]
        for root in self.svgs['fasttext']:
            features=[e for e in root if e.get('data-feature') is not None]
            self.assertEqual([e.get('data-token') for e in features],tokens);self.assertEqual([int(e.text) for e in features],rows)
            self.assertEqual({e.get('data-coverage'):e.text for e in root if e.get('data-coverage')},{'cats':'8 / 8 / 7','catlike':'13 / 6 / 3','東京':'3 / 2 / 0'})
            self.assertEqual([e.get('data-collision') for e in root if e.get('data-collision')],['true'])
            self.assertEqual([e.text for e in root if e.get('data-hash')],['é: 1023043777 / 513665217'])
        r=self.actual['fasttext'];self.equal_nested(r['known_sum']['vector'],[8*v for v in r['known_mean']['vector']])
        self.assertFalse(r['collision']['shared_raw_grams']);self.assertEqual(r['collision']['left']['vector'],r['collision']['right']['vector'])
        self.assertEqual(r['short_oov']['vector'],[0,0,0])
    def test_bar_geometry_and_accessibility(self):
        ns='{http://www.w3.org/2000/svg}'
        for t,roots in self.svgs.items():
            for root in roots:
                self.assertEqual(root.get('role'),'img');self.assertEqual(root.get('aria-labelledby'),'title desc')
                self.assertTrue(root.find(ns+'title').text);self.assertTrue(root.find(ns+'desc').text)
                width,height=map(float,root.get('viewBox').split()[2:]);self.assertIn(width,[360,640])
                self.assertFalse(root.findall('.//'+ns+'script'));self.assertFalse(root.findall('.//'+ns+'foreignObject'))
                bars={e.get('data-bar'):e for e in root if e.get('data-bar')};tracks={e.get('data-track'):e for e in root if e.get('data-track')}
                self.assertEqual(set(bars),set(tracks))
                for k,e in bars.items():
                    self.assertEqual(float(e.get('data-maximum')),1)
                    self.assertAlmostEqual(float(e.get('width'))/float(tracks[k].get('width')),float(e.get('data-value')),places=7)
                for e in root.findall(ns+'rect'):
                    x=float(e.get('x',0));y=float(e.get('y',0));w=float(e.get('width'));h=float(e.get('height'))
                    self.assertGreaterEqual(min(x,y,w,h),0);self.assertLessEqual(x+w,width+1e-6);self.assertLessEqual(y+h,height+1e-6)
    def test_article_figure_links_are_paired_and_responsive(self):
        for t in TOPICS:
            for lang in ['en','zh']:
                text=self.article_path(t,lang).read_text()
                self.assertEqual(text.count('data-word-vector-figure="'+t+'"'),1)
                self.assertIn(f'srcSet="/examples/nlp/{t}/{lang}-mobile.svg"',text)
                self.assertIn(f'src="/examples/nlp/{t}/{lang}.svg"',text)
                self.assertIn('<figcaption>',text)
if __name__=='__main__':unittest.main()
