"""Verify current MDX-derived values and SVG geometry; typography is separate."""
from pathlib import Path
import hashlib,importlib.util,json,math,re,unittest,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('structured_renderer',ROOT/'scripts/render-structured-nlp-examples.py')
renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)


class StructuredNlpFigureChecks(unittest.TestCase):
    production=False
    @classmethod
    def setUpClass(cls):
        cls.data={};cls.svg={}
        for topic in renderer.TOPICS:
            folder=ROOT/'public/examples/nlp'/topic
            cls.data[topic]=json.loads((folder/'data.json').read_text())
            cls.svg[topic]=[ET.parse(folder/(lang+suffix+'.svg')).getroot() for lang in ('en','zh') for suffix in ('','-mobile')]

    def test_all_numeric_json_matches_current_mdx_calculation(self):
        for topic,d in self.data.items():
            self.assertTrue(renderer.equivalent(renderer.compute(topic,self.production),d),topic)
            prefix='src/content/articles' if self.production else 'editorial/pending-010/drafts-010ac'
            path=ROOT/(f'{prefix}/zh/{topic}.mdx' if self.production else f'{prefix}/{topic}/zh.mdx')
            blocks=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S);self.assertEqual(len(blocks),1)
            self.assertEqual(hashlib.sha256((blocks[0]+'\n').encode()).hexdigest(),d['programSHA256'])

    def test_bar_widths_and_printed_values_encode_every_metric(self):
        for topic,roots in self.svg.items():
            values=self.data[topic]['metrics']
            for root in roots:
                bars={e.get('data-metric'):e for e in root if e.get('data-metric')}
                labels={e.get('data-label'):e.text for e in root if e.get('data-label')}
                self.assertEqual(set(bars),set(values));self.assertEqual(set(labels),set(values))
                for key,value in values.items():
                    e=bars[key];maximum=float(e.get('data-maximum'));track=float(e.get('data-track-width'))
                    self.assertGreater(maximum,0);self.assertGreaterEqual(value,0);self.assertLessEqual(value,maximum+1e-12)
                    self.assertAlmostEqual(float(e.get('width')),track*value/maximum,places=7)
                    self.assertEqual(float(e.get('data-value')),value);self.assertEqual(labels[key],f'{value:.6f}')

    def test_loss_polylines_include_every_actual_update(self):
        for topic,roots in self.svg.items():
            values=self.data[topic]['result'].get('loss_trace')
            for root in roots:
                traces=[e for e in root if e.get('data-trace')]
                self.assertEqual(len(traces),1 if values else 0)
                if not values:continue
                e=traces[0];points=[tuple(map(float,p.split(','))) for p in e.get('points').split()]
                self.assertEqual(len(points),len(values));x,y,w,h,maximum=[float(e.get('data-'+k)) for k in ('x','y','width','height','maximum')]
                for i,((px,py),value) in enumerate(zip(points,values)):
                    self.assertAlmostEqual(px,x+i*w/(len(values)-1),places=7)
                    self.assertAlmostEqual(py,y+h-h*value/maximum,places=7)

    def test_dependency_arcs_match_parent_arrays(self):
        d=self.data['dependency-parsing']
        for root in self.svg['dependency-parsing']:
            for key,heads in d['heads'].items():
                arcs=[e for e in root if e.get('data-arcs')==key]
                self.assertEqual([(int(e.get('data-head')),int(e.get('data-dependent'))) for e in arcs],[(h,i) for i,h in enumerate(heads,1)])
                for e in arcs:self.assertEqual(e.get('marker-end'),'url(#arrow)')

    def test_ner_span_widths_preserve_boundaries_and_types(self):
        d=self.data['named-entity-recognition']
        for root in self.svg['named-entity-recognition']:
            width=float(root.get('viewBox').split()[2]);step=(width-40)/4
            for key in ['goldSpans','shortSpans']:
                drawn=[e for e in root if e.get('data-span')==key]
                self.assertEqual(len(drawn),len(d[key]))
                for e,(a,b,kind) in zip(drawn,d[key]):
                    self.assertEqual((int(e.get('data-start')),int(e.get('data-end')),e.get('data-kind')),(a,b,kind))
                    self.assertAlmostEqual(float(e.get('x')),20+a*step);self.assertAlmostEqual(float(e.get('width')),(b-a)*step)

    def test_projective_diagrams_have_no_spurious_curve_crossings(self):
        from fractions import Fraction as Q
        from decimal import Decimal,localcontext
        for root in self.svg['dependency-parsing']:
            for key in ('projective','single','multiple'):
                arcs=[]
                for e in root:
                    if e.get('data-arcs')!=key:continue
                    x1,y,cx,cy,x2,y2=map(Q,re.findall(r'-?\d+(?:\.\d+)?',e.get('d')))
                    self.assertAlmostEqual(y,y2);self.assertAlmostEqual(cx,(x1+x2)/2)
                    lo,hi=sorted((x1,x2));height=(y-cy)/2;a=4*height/(hi-lo)**2
                    arcs.append((lo,hi,[a,-a*(lo+hi),a*lo*hi+y]))
                for i,(lo,hi,poly) in enumerate(arcs):
                    for lo2,hi2,poly2 in arcs[i+1:]:
                        left,right=max(lo,lo2),min(hi,hi2)
                        if right-left<1e-5:continue
                        aa,bb,cc=[a-b for a,b in zip(poly,poly2)]
                        with localcontext() as ctx:
                            ctx.prec=60
                            dec=lambda q:Decimal(q.numerator)/Decimal(q.denominator)
                            roots=[]
                            if aa==0:
                                if bb:roots=[dec(-cc/bb)]
                            else:
                                discriminant=bb*bb-4*aa*cc
                                if discriminant>=0:
                                    radical=dec(discriminant).sqrt()
                                    roots=[(-dec(bb)+sign*radical)/(2*dec(aa)) for sign in (-1,1)]
                            for x in roots:self.assertFalse(dec(left)+Decimal('0.00001')<x<dec(right)-Decimal('0.00001'),(key,str(left),str(right),str(x)))

    def test_phrase_tree_yields_and_node_labels_are_complete(self):
        d=self.data['constituency-parsing']
        def labels(tree):return [tree[0]]+([] if len(tree)==2 else labels(tree[1])+labels(tree[2]))
        for root in self.svg['constituency-parsing']:
            for key,tree in d['trees'].items():
                self.assertEqual([e.text for e in root if e.get('data-leaf')==key],d['result']['words'])
                self.assertEqual([e.get('data-node') for e in root if e.get('data-tree')==key],labels(tree))

    def test_known_probabilities_and_static_context_distinction(self):
        self.assertAlmostEqual(self.data['part-of-speech']['metrics']['joint'],81/3125)
        self.assertAlmostEqual(self.data['constituency-parsing']['metrics']['inside'],21/16000)
        self.assertEqual(self.data['contextual-embeddings']['metrics']['before:0'],0.)
        self.assertEqual(self.data['contextual-embeddings']['metrics']['after:0'],0.)
        self.assertLess(self.data['contextual-embeddings']['metrics']['after:1'],self.data['contextual-embeddings']['metrics']['before:1'])

    def test_assets_have_accessible_identity_and_finite_coordinates(self):
        for roots in self.svg.values():
            self.assertEqual([r.get('viewBox') for r in roots],['0 0 640 1180','0 0 360 1180']*2)
            for root in roots:
                self.assertEqual(root.get('role'),'img');self.assertEqual(root.get('aria-labelledby'),'title desc')
                for tag in ['title','desc']:self.assertTrue(root.find('{http://www.w3.org/2000/svg}'+tag).text)
                self.assertNotRegex(ET.tostring(root,encoding='unicode'),r'(?i)\b(?:nan|infinity)\b')
if __name__=='__main__':unittest.main()
