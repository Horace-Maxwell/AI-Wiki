"""MC/TD semantic arithmetic and SVG geometry checks on actual manuscript data."""
from pathlib import Path
import importlib.util
import unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('mc_td_figures',R/'scripts/render-mc-td-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)


class MCTDFigures(ComputedFigureChecks,unittest.TestCase):
    renderer=f

    def test_first_and_every_visit_mean_denominators(self):
        d=self.data['monte-carlo-rl'];a,b=d['bars']['means']['values']
        self.assertAlmostEqual(a,.9*1.6+.81*2);self.assertAlmostEqual(b,(a+2)/2)
        self.assertEqual(d['numbers'],dict(first_count=1,every_count=2))
        r=d['result'];self.assertEqual(r['trained']['first']['counts'][:2],[5000,5000])
        self.assertEqual(r['trained']['every']['counts'][:2],[14816,24696])
        self.assertAlmostEqual(d['bars']['training']['values'][-1],360/79)

    def test_td_propagation_and_boundary(self):
        d=self.data['temporal-difference'];self.assertEqual(d['grids']['propagation']['values'],[[0,2],[.9,3]])
        self.assertEqual(d['bars']['boundary']['values'],[3.6,0])
        self.assertAlmostEqual(d['numbers']['reference'],360/79)
        self.assertNotEqual(d['numbers']['trained_entry'],d['numbers']['reference'])

    def test_sarsa_sample_target_and_policy_reference(self):
        d=self.data['sarsa'];self.assertEqual(d['bars']['targets']['values'],[.9,3.6])
        self.assertAlmostEqual(d['numbers']['updated_q'],5+.5*(.9-5))
        self.assertAlmostEqual(d['bars']['policies']['values'][0],.2+.81*(1.84+.324*.2)/(.676-.324*.81))
        self.assertAlmostEqual(d['bars']['policies']['values'][1],360/79)
        q=d['grids']['trained_q']['values'];self.assertAlmostEqual(q[0][0],2);self.assertAlmostEqual(q[1][0],4)

    def test_n_step_fixed_table_and_availability(self):
        d=self.data['n-step-returns'];want=[[1.8,2.5,2],[2.25,3.4,2],[3.06,3.4,2]]
        for a,b in zip(d['grids']['targets']['values'],want):
            for x,y in zip(a,b):self.assertAlmostEqual(x,y)
        rows=d['result']['online']['2']['trace'];self.assertEqual([r['available'] for r in rows],[2,3,3])
        self.assertEqual([r['time'] for r in rows],[0,1,2]);self.assertEqual(d['numbers'],dict(cutoff=3.6,terminal=0))

    def test_traces_repeat_and_final_error(self):
        d=self.data['eligibility-traces'];curves=d['plots']['traces']['series']
        for curve,expected in zip(curves,[[1,.72,1+.72**2],[1,.72,1]]):
            for x,y in zip(curve['values'],expected):self.assertAlmostEqual(x,y)
        for k in ['accumulating','replacing']:self.assertAlmostEqual(d['result']['results'][k]['history'][-1]['delta'],.2904)
        for value,expected in zip(d['bars']['values']['values'],[1.93007168,1.8548]):self.assertAlmostEqual(value,expected)
        self.assertEqual(d['numbers'],dict(lambda_zero=1.7,new_episode_state0=0))

    def test_lambda_tail_and_non_equivalent_timings(self):
        d=self.data['td-lambda'];weights=d['bars']['weights']['values']
        for a,b in zip(weights,[.2,.16,.64]):self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(sum(weights),1);self.assertLess(d['numbers']['offline_gap'],1e-14)
        for row in d['result']['rows']:
            for a,b in zip(row['forward']['values'],row['backward']['values']):self.assertAlmostEqual(a,b)
        rows=d['plots']['timing']['series'];self.assertEqual(d['plots']['timing']['x'],[0,.5,.8,1])
        self.assertAlmostEqual(rows[0]['values'][2],2.3392);self.assertAlmostEqual(rows[1]['values'][2],1.93007168)
        self.assertNotAlmostEqual(rows[0]['values'][0],rows[1]['values'][0])

    def test_tables_and_update_flow_match_values(self):
        for (topic,lang,mobile),svg in self.trees.items():
            d=self.data[topic];w,h=map(float,svg.attrib['viewBox'].split()[2:]);seen=set()
            for node in svg.findall('.//s:rect[@data-kg-cell]',NS):
                a=node.attrib;k,i,j=a['data-kg-cell'].split(':');i=int(i);j=int(j);seen.add((k,i,j));g=d['grids'][k];v=g['values'][i][j]
                self.assertEqual(float(a['data-value']),v);self.assertAlmostEqual(float(a['fill-opacity']),abs(v)/max(map(abs,g['domain'])))
                label=svg.find(f'.//s:text[@data-kg-cell-label="{k}:{i}:{j}"]',NS);self.assertEqual(label.text,f'{v:.3g}')
                self.assertLessEqual(float(a['x'])+float(a['width']),w+1e-6);self.assertLessEqual(float(a['y'])+float(a['height']),h)
            self.assertEqual(seen,{(k,i,j) for k,g in d['grids'].items() for i,row in enumerate(g['values']) for j in range(len(row))})
            for i,row in enumerate(d['flows'].get('schedule',[])):
                self.assertEqual(svg.find(f'.//s:text[@data-flow-label="schedule:{i}"]',NS).text,row['label'][lang])
                self.assertEqual(svg.find(f'.//s:text[@data-flow-value="schedule:{i}"]',NS).text,row['value'])


if __name__=='__main__':unittest.main()
