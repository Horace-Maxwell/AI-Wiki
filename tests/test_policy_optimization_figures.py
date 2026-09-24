"""Independent arithmetic and exact SVG geometry for the six 015b groups."""
from pathlib import Path
from fractions import Fraction as F
import importlib.util
import math
import unittest
from computed_figure_checks import ComputedFigureChecks, NS

R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('policy_figures',R/'scripts/render-policy-optimization-examples.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)


class PolicyOptimizationFigures(ComputedFigureChecks,unittest.TestCase):
    renderer=f

    def test_discount_curve_independent_closed_form(self):
        d=self.data['policy-gradients'];p=d['plots']['discount']
        for gamma,a,b,c in zip(p['x'],*(s['values'] for s in p['series'])):
            self.assertAlmostEqual(a,.25*(-.1+.3*gamma))
            self.assertAlmostEqual(b,-.05*gamma)
            self.assertAlmostEqual(c,.125*gamma)
        self.assertLess(d['numbers']['max_difference'],1e-10)
        self.assertLess(d['numbers']['baseline_change'],1e-14)

    def test_gradient_comparison_and_discount_omission(self):
        rows=self.data['policy-gradients']['grids']['gradient']['values']
        for a,b in zip(rows[0],rows[1]):self.assertAlmostEqual(a,b,places=9)
        self.assertAlmostEqual(rows[0][0],rows[2][0])
        for i in (1,2):self.assertAlmostEqual(rows[0][i],.9*rows[2][i])

    def test_baseline_variance_exact_fraction(self):
        p=F(4,5);want=[]
        for baseline in (F(0),F(4,5),F(1,5)):
            values=[(1-p,(-p)*(-baseline)),(p,(1-p)*(1-baseline))]
            mean=sum(w*g for w,g in values)
            want.append(float(sum(w*(g-mean)**2 for w,g in values)))
        d=self.data['reinforce']
        for a,b in zip(d['bars']['variance']['values'],want):self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(d['numbers']['variance_ratio'],9.)
        self.assertAlmostEqual(d['numbers']['mean_gradient'],.16)

    def test_all_training_seeds_retained_and_values_not_promoted(self):
        r=self.data['reinforce'];a=self.data['actor-critic']
        self.assertEqual(len(r['grids']['seeds']['values']),8)
        self.assertEqual(len(a['grids']['seeds']['values']),8)
        for row in r['grids']['seeds']['values']:
            self.assertTrue(all(.7<x<.8 for x in row))
        for row,run in zip(a['grids']['seeds']['values'],a['result']['runs']):
            self.assertEqual(row,[run['return'],run['critic_max_error']])
            self.assertGreater(row[1],0.)
        critic,exact=a['grids']['critic']['values']
        self.assertTrue(any(abs(x-y)>.01 for x,y in zip(critic,exact)))

    def test_terminal_truncation_and_next_state_bias(self):
        for topic in ('actor-critic','advantage-estimation'):
            got=self.data[topic]['bars']['boundary']['values']
            for a,b in zip(got,[2-.4,2+.9*10-.4]):self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(self.data['actor-critic']['numbers']['biased_gradient_increment'],F(9,40))

    def test_gae_explicit_fraction_sums_and_boundary(self):
        d=self.data['advantage-estimation'];delta=[F(29,25),F(107,50),F(78,25)]
        for row,lam in zip(d['grids']['horizons']['values'],(F(0),F(4,5),F(1))):
            for t,value in enumerate(row):
                expected=sum((F(9,10)*lam)**k*x for k,x in enumerate(delta[t:]))
                self.assertAlmostEqual(value,float(expected))
        self.assertAlmostEqual(d['numbers']['lambda_one'],float(F(14033,2500)))
        self.assertAlmostEqual(d['numbers']['reset_safe'],2.8)
        self.assertEqual(d['numbers']['new_episode_reward'],100.)

    def test_trpo_mean_and_maximum_kl_are_different(self):
        d=self.data['trpo'];mean,maximum=d['bars']['rare']['values']
        expected=.5*math.log(.5/.99)+.5*math.log(.5/.01)
        self.assertAlmostEqual(maximum,expected)
        self.assertAlmostEqual(mean,.001*expected)
        self.assertLess(mean,.01);self.assertGreater(maximum,.01)

    def test_trpo_backtrack_and_recorded_curve(self):
        d=self.data['trpo'];full,half,limit=d['bars']['backtrack']['values']
        self.assertGreater(full,limit);self.assertLess(half,limit)
        self.assertEqual(d['numbers']['fraction'],.5)
        points=d['plots']['returns']['series'][0]['values']
        self.assertEqual(points[0],.5)
        self.assertEqual(points[1:],[r['value'] for r in d['result']['history']])
        self.assertTrue(all(a<b for a,b in zip(points,points[1:])))
        self.assertGreater(d['numbers']['final_return'],.98)

    def test_ppo_piecewise_plot_all_points(self):
        d=self.data['ppo']
        for key,a in [('positive',2.),('negative',-2.)]:
            p=d['plots'][key];clipped,plain=p['series']
            for r,c,u in zip(p['x'],clipped['values'],plain['values']):
                self.assertAlmostEqual(c,a*min(r,1.2) if a>0 else a*max(r,.8))
                self.assertAlmostEqual(u,a*r)
                self.assertLessEqual(c,u+1e-12)

    def test_ppo_overshoot_not_erased_by_early_stopping(self):
        d=self.data['ppo'];limit,ratio=d['bars']['ratio']['values']
        self.assertAlmostEqual(ratio,2/(1+math.exp(-5)))
        self.assertGreater(ratio,limit)
        self.assertEqual(d['numbers']['overshoot_logit'],5.)
        self.assertEqual(d['numbers']['steps'],1)
        self.assertAlmostEqual(d['numbers']['overshoot_kl'],math.log(math.cosh(2.5)))

    def test_every_matrix_cell_has_exact_data_and_bounded_geometry(self):
        for (topic,lang,mobile),svg in self.trees.items():
            grids=self.data[topic]['grids'];seen=set()
            width,height=map(float,svg.attrib['viewBox'].split()[2:])
            for rect in svg.findall('.//s:rect[@data-kg-cell]',NS):
                a=rect.attrib;key,i,j=a['data-kg-cell'].split(':');i,j=int(i),int(j);seen.add((key,i,j))
                value=grids[key]['values'][i][j]
                self.assertGreaterEqual(value,grids[key]['domain'][0]);self.assertLessEqual(value,grids[key]['domain'][1])
                self.assertEqual(float(a['data-value']),value)
                self.assertAlmostEqual(float(a['fill-opacity']),abs(value)/max(map(abs,grids[key]['domain'])))
                self.assertEqual(a['fill'],f.ORANGE if value<0 else f.BLUE)
                self.assertEqual(svg.find(f'.//s:text[@data-kg-cell-label="{key}:{i}:{j}"]',NS).text,f'{value:.3g}')
                self.assertGreaterEqual(float(a['x']),0);self.assertGreaterEqual(float(a['y']),0)
                self.assertLessEqual(float(a['x'])+float(a['width']),width)
                self.assertLessEqual(float(a['y'])+float(a['height']),height)
            self.assertEqual(seen,{(k,i,j) for k,g in grids.items() for i,row in enumerate(g['values']) for j in range(len(row))})


if __name__=='__main__':unittest.main()
