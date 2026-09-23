"""014f computed values and missingness, plus shared SVG geometry checks."""
from pathlib import Path
import importlib.util
import math
import unittest
from computed_figure_checks import ComputedFigureChecks, NS

R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('retrieval_figures',R/'scripts/render-retrieval-evaluation-examples.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)


class RetrievalEvaluationFigures(ComputedFigureChecks, unittest.TestCase):
    renderer=f

    def test_hand_metric_values(self):
        d=self.data['retrieval-metrics']
        for a,b in zip(d['bars']['metrics']['values'],[.5,.5,5/6,1]):self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(d['numbers']['macro_recall'],.35)
        self.assertAlmostEqual(d['numbers']['micro_recall'],2/7)
        self.assertAlmostEqual(d['numbers']['map'],31/60)
        self.assertAlmostEqual(d['bars']['gain']['values'][0],(1+7/math.log2(3))/(7+1/math.log2(3)))
        self.assertAlmostEqual(d['bars']['gain']['values'][1],(1+3/math.log2(3))/(3+1/math.log2(3)))

    def test_unknown_and_zero_are_distinct(self):
        d=self.data['search-relevance-judgments']
        self.assertEqual(d['grids']['judgments']['values'],[[2,0,1,None,None],[2,0,1,2,0]])
        self.assertEqual(d['bars']['policies']['values'],[0,1,.5])
        self.assertEqual(d['numbers'],dict(before=0,after=1,agreement=2/3))

    def test_matrix_geometry_and_missing_labels(self):
        for (topic,lang,mobile),svg in self.trees.items():
            if topic!='search-relevance-judgments':continue
            cells=svg.findall('.//s:rect[@data-kg-cell]',NS);self.assertEqual(len(cells),10)
            w,h=map(float,svg.attrib['viewBox'].split()[2:])
            for node in cells:
                a=node.attrib;_,i,j=a['data-kg-cell'].split(':');v=self.data[topic]['grids']['judgments']['values'][int(i)][int(j)]
                self.assertEqual(a['data-missing'],str(v is None).lower())
                label=svg.find(f'.//s:text[@data-kg-cell-label="judgments:{i}:{j}"]',NS)
                self.assertEqual(label.text,'—' if v is None else f'{v:.3g}')
                self.assertAlmostEqual(float(a['fill-opacity']),0 if v is None else v/2)
                self.assertGreaterEqual(float(a['x']),0);self.assertLessEqual(float(a['x'])+float(a['width']),w+1e-6)
                self.assertLessEqual(float(a['y'])+float(a['height']),h)
                if v is None:self.assertNotIn('data-value',a)
                else:self.assertEqual(float(a['data-value']),v)

    def test_condensed_positions_are_explicit(self):
        for (topic,lang,mobile),svg in self.trees.items():
            if topic!='search-relevance-judgments':continue
            for key,selected in [('newcomer_zero','e → f'),('newcomer_condensed','a → c'),('newcomer_expanded','e → f')]:
                nodes=svg.findall(f'.//s:text[@data-selected="{key}"]',NS)
                self.assertIn(selected,' '.join(n.text or '' for n in nodes))


if __name__=='__main__':unittest.main()
