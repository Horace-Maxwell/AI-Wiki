"""011a computed figure checks; subclass with production=True for formal MDX."""
from pathlib import Path
import hashlib, importlib.util, json, math, re, unittest, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('figures',ROOT/'scripts/render-language-task-examples.py')
figures=importlib.util.module_from_spec(spec);spec.loader.exec_module(figures)
NS={'s':'http://www.w3.org/2000/svg'}


class LanguageTaskFigureChecks(unittest.TestCase):
    production=False
    @classmethod
    def setUpClass(cls):
        cls.data={topic:figures.compute(topic,cls.production) for topic in figures.TOPICS}
        cls.trees={(topic,lang,mobile):ET.fromstring((ROOT/'public/examples/nlp'/topic/(lang+('-mobile' if mobile else '')+'.svg')).read_text()) for topic in figures.TOPICS for lang in ('en','zh') for mobile in (False,True)}
    def test_exact_current_bilingual_program_and_saved_data(self):
        for topic,d in self.data.items():
            with self.subTest(topic=topic):self.assertTrue(figures.drawing.equivalent(d,json.loads((ROOT/'public/examples/nlp'/topic/'data.json').read_text())))
    def test_every_svg_matches_current_renderer(self):
        for (topic,lang,mobile),tree in self.trees.items():
            expected=figures.render(topic,self.data[topic],lang=='zh',mobile)
            self.assertEqual(expected,(ROOT/'public/examples/nlp'/topic/(lang+('-mobile' if mobile else '')+'.svg')).read_text())
    def test_bar_numbers_labels_and_geometry(self):
        for (topic,lang,mobile),tree in self.trees.items():
            metrics=self.data[topic]['metrics'];seen=set()
            for rect in tree.findall('.//s:rect[@data-metric]',NS):
                key=rect.attrib['data-metric'];value=metrics[key];seen.add(key)
                self.assertAlmostEqual(value,float(rect.attrib['data-value']),places=12)
                maximum=float(rect.attrib['data-maximum']);track=float(rect.attrib['data-track-width'])
                self.assertGreater(maximum,0);self.assertGreaterEqual(value,0);self.assertLessEqual(value,maximum)
                self.assertAlmostEqual(float(rect.attrib['width']),track*value/maximum,places=7)
                label=tree.find(f'.//s:text[@data-label="{key}"]',NS);self.assertEqual(label.text,f'{value:.6f}')
            self.assertGreaterEqual(len(seen),2)
    def test_loss_trace_every_point_and_axes(self):
        for (topic,lang,mobile),tree in self.trees.items():
            line=tree.find('.//s:polyline[@data-trace="loss_trace"]',NS)
            if topic not in ('semantic-role-labeling','coreference','relation-extraction'):
                self.assertIsNone(line);continue
            values=self.data[topic]['result']['loss_trace'];points=[list(map(float,p.split(','))) for p in line.attrib['points'].split()]
            self.assertEqual(len(values),len(points));a=line.attrib;x=float(a['data-x']);y=float(a['data-y']);w=float(a['data-width']);h=float(a['data-height']);maximum=float(a['data-maximum'])
            for i,(px,py) in enumerate(points):
                self.assertAlmostEqual(px,x+i*w/(len(values)-1),places=7);self.assertAlmostEqual(py,y+h-h*values[i]/maximum,places=7)
                self.assertGreaterEqual(py,y);self.assertLessEqual(py,y+h)
    def test_accessible_valid_svg_and_rect_bounds(self):
        for (topic,lang,mobile),tree in self.trees.items():
            x,y,w,h=map(float,tree.attrib['viewBox'].split());self.assertEqual(w,360 if mobile else 640);self.assertGreater(h,500)
            self.assertEqual(tree.attrib['role'],'img');self.assertEqual(tree.attrib['aria-labelledby'],'title desc')
            for tag in ('title','desc'):self.assertTrue(tree.find('s:'+tag,NS).text)
            self.assertIsNone(tree.find('.//s:script',NS))
            for rect in tree.findall('.//s:rect',NS):
                rx=float(rect.attrib.get('x',0));ry=float(rect.attrib.get('y',0));rw=float(rect.attrib['width']);rh=float(rect.attrib['height'])
                self.assertGreaterEqual(rx,0);self.assertGreaterEqual(ry,0);self.assertLessEqual(rx+rw,w);self.assertLessEqual(ry+rh,h)
    def test_srl_scores_selection_and_independent_masses(self):
        d=self.data['semantic-role-labeling'];r=d['result'];self.assertEqual(r['initial']['selected'],[0,2,3,6]);self.assertEqual(d['candidateScores'],[4,5,3.5,3,3.8,5,1]);self.assertAlmostEqual(r['initial']['best_score'],sum(d['candidateScores'][i] for i in r['initial']['selected']))
        for got,want in zip(r['hand']['marginals'],[12/21,3/21,15/21]):self.assertAlmostEqual(got,want)
        for (topic,lang,mobile),tree in self.trees.items():
            if topic!='semantic-role-labeling':continue
            for i in range(7):self.assertEqual(tree.find(f'.//s:rect[@data-metric="candidate:{i}"]',NS).attrib['fill'],figures.BLUE if i in [0,2,3,6] else figures.GRAY)
    def test_coref_forest_vs_partition_counterexample(self):
        d=self.data['coreference'];self.assertEqual(len(d['forests']),6);self.assertAlmostEqual(sum(f['mass'] for f in d['forests']),1);self.assertAlmostEqual(sum(p['mass'] for p in d['partitions']),1)
        self.assertAlmostEqual(d['metrics']['best_forest'],.55*.4);self.assertAlmostEqual(d['metrics']['one_cluster'],.55*(.3+.3));self.assertGreater(d['metrics']['one_cluster'],d['metrics']['best_forest'])
        for key,want in [('muc',2/3),('b3',5/7),('ceaf_e',8/15)]:self.assertAlmostEqual(d['metrics'][key],want)
        for (topic,lang,mobile),tree in self.trees.items():
            if topic=='coreference':self.assertEqual(len(tree.findall('.//s:text[@data-forest]',NS)),6)
    def test_ie_qualifiers_source_offsets_and_complete_record_counts(self):
        d=self.data['information-extraction'];r=d['result'];docs={x['id']:x['text'] for x in r['documents']}
        self.assertEqual(len(r['extraction']['claims']),5);self.assertEqual(len(r['extraction']['rejected']),2)
        for claim in r['extraction']['claims']:
            self.assertEqual(docs[claim['document']][slice(*claim['span'])],claim['text'])
            for field in claim['fields'].values():self.assertEqual(docs[claim['document']][slice(*field['span'])],field['surface'])
        self.assertTrue(r['groups'][0]['opposing_assertions']);self.assertTrue(all(not g['verified_real_world_fact'] for g in r['groups']))
        for key,want,counts in [('qualified',10/11,(5,0,1)),('stripped',4/11,(2,3,4))]:
            self.assertAlmostEqual(d['metrics'][key],want);score=r['qualified_score' if key=='qualified' else 'context_stripped_score'];self.assertEqual(tuple(score[k] for k in ('tp','fp','fn')),counts)
        for (topic,lang,mobile),tree in self.trees.items():
            if topic!='information-extraction':continue
            for claim in r['extraction']['claims']:
                texts=tree.findall(f'.//s:text[@data-claim="{claim["document"]}"]',NS);self.assertTrue(texts)
                for text in texts:self.assertEqual([int(text.attrib['data-start']),int(text.attrib['data-end'])],claim['span'])
                self.assertIsNotNone(tree.find(f'.//s:text[@data-qualifiers="{claim["document"]}"]',NS))
    def test_relation_direction_and_other_denominator(self):
        d=self.data['relation-extraction'];r=d['result'];self.assertEqual(d['labels'],['employment:e1-e2','employment:e2-e1','location:e1-e2','location:e2-e1','other'])
        self.assertAlmostEqual(sum(r['probabilities'][0]),1);self.assertEqual(r['predictions'][0],'employment:e1-e2')
        self.assertAlmostEqual(d['metrics']['direction_error:accuracy'],1/4);self.assertAlmostEqual(d['metrics']['other_inflation:accuracy'],21/24)
        self.assertEqual(r['direction_error']['families'],r['other_inflation']['families'])
        self.assertEqual(d['metrics']['direction_error:macro_f1'],.25);self.assertEqual(d['metrics']['other_inflation:macro_f1'],.25)
    def test_sentiment_conflict_sarcasm_and_negation(self):
        r=self.data['sentiment-analysis']['result'];conflict=r['cases'][3]['analysis']['aspects']['food'];neutral=r['cases'][2]['analysis']['aspects']['battery']
        self.assertEqual(conflict['net'],neutral['net']);self.assertEqual(conflict['label'],'conflict');self.assertEqual(neutral['label'],'neutral')
        for i in (4,5):self.assertNotEqual(r['cases'][i]['prediction'],r['cases'][i]['gold_intent'])
        self.assertAlmostEqual(r['with_negation']['accuracy'],4/6);self.assertEqual(r['with_negation']['accuracy'],r['without_negation']['accuracy']);self.assertEqual(r['with_negation']['macro_f1'],.75);self.assertAlmostEqual(r['without_negation']['macro_f1'],2/3)
        self.assertEqual(r['intensifier']['evidence'][0]['value'],2*1.5*-1)
    def test_classifier_abstention_and_prior_only_cases(self):
        r=self.data['text-classification']['result'];accepted=[i for i,p in enumerate(r['selective']) if p['label'] is not None];self.assertEqual(accepted,[0,1,2]);correct=sum(r['selective'][i]['label']==r['test'][i]['label'] for i in accepted)
        self.assertEqual(correct,3);s=r['selective_metrics'];self.assertEqual(s['coverage'],len(accepted)/6);self.assertEqual(s['accuracy_all'],correct/6);self.assertEqual(s['accuracy_accepted'],correct/len(accepted))
        for i in (4,5):self.assertEqual(r['automatic'][i]['known_tokens'],0);self.assertEqual(r['automatic'][i]['probabilities'],[1/3]*3)
        self.assertEqual(r['alpha'],.25);self.assertEqual([x['macro_f1'] for x in r['validation_trials']],[1,1,1])
if __name__=='__main__':unittest.main()
