"""Independent arithmetic and semantic checks for 014g computed SVG figures."""
from pathlib import Path
import importlib.util
import math
import unittest
from computed_figure_checks import ComputedFigureChecks, NS

R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('rl_figures',R/'scripts/render-rl-foundations-examples.py')
f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)


class RLFoundationFigures(ComputedFigureChecks,unittest.TestCase):
    renderer=f

    def test_sample_model_and_work_units(self):
        d=self.data['reinforcement-learning'];r=d['result']
        self.assertEqual(d['plots']['learning']['x'],[1,5,20,50,200])
        self.assertEqual(r['training']['counts'],[200]*3)
        self.assertEqual(d['numbers']['training_steps'],2046)
        self.assertNotEqual(d['numbers']['training_steps'],sum(r['training']['counts']))
        self.assertAlmostEqual(d['bars']['comparison']['values'][2],360/79)
        self.assertAlmostEqual(d['numbers']['cutoff_bound'],4*.9**100/.1)
        self.assertNotEqual(d['bars']['comparison']['values'][0],d['bars']['comparison']['values'][1])

    def test_shift_reversal_and_endpoint(self):
        d=self.data['rewards-returns']
        self.assertEqual(d['bars']['original']['values'],[2,2.43])
        self.assertAlmostEqual(d['bars']['shifted']['values'][1],-1-.9+2*.9**2)
        self.assertLess(d['bars']['shifted']['values'][1],0)
        self.assertEqual(d['bars']['original']['domain'],d['bars']['shifted']['domain'])
        self.assertAlmostEqual(d['numbers']['zero_boundary'],-2)
        self.assertAlmostEqual(d['numbers']['nonzero_boundary'],-2+.9**2*5)
        self.assertEqual(d['numbers']['bootstrapped'],.9*4)
        self.assertEqual(d['numbers']['unbootstrapped'],0)

    def test_value_and_occupancy_oracle(self):
        d=self.data['policies-values']
        # v0=1+.45v1; v1=2.8+.18v0+.18v1.
        v1=2.98/.739;v0=1+.45*v1
        for row,v in zip(d['grids']['values']['values'],[v0,v1]):
            self.assertAlmostEqual(row[0],v);self.assertAlmostEqual(row[0],sum(row[1:])/2)
        mass=d['bars']['occupancy']['values'];self.assertAlmostEqual(sum(mass),1)
        self.assertAlmostEqual(mass[0],.1+.18*mass[1])
        self.assertAlmostEqual(mass[1],.45*mass[0]+.18*mass[1])
        self.assertAlmostEqual(d['bars']['mixtures']['values'][1],(2+360/79)/2)
        self.assertNotAlmostEqual(*d['bars']['mixtures']['values'])

    def test_full_error_traces_and_log_transform(self):
        d=self.data['policy-evaluation'];oracle=[360/79,400/79,0]
        for mode,record in d['full_traces'].items():
            trace=record['trace'];chart=d['plots'][mode]
            self.assertEqual(chart['x'],list(range(d['numbers'][mode]+1)))
            for i,row in enumerate(trace):
                v=row['value'];backup=[.9*v[1],1.6+.36*v[0]+.36*v[1],.9*v[2]]
                residual=max(abs(a-b) for a,b in zip(v,backup))
                error=max(abs(a-b) for a,b in zip(v,oracle))
                self.assertAlmostEqual(row['error_bound'],residual/.1,places=12)
                self.assertLessEqual(error,row['error_bound']+1e-14)
                self.assertAlmostEqual(10**chart['series'][0]['values'][i],error,places=13)
                self.assertAlmostEqual(10**chart['series'][1]['values'][i],row['error_bound'],places=12)
            self.assertLessEqual(trace[-1]['error_bound'],1e-9)
            self.assertGreater(trace[-2]['error_bound'],1e-9)
        self.assertEqual(d['numbers'],{'synchronous':92,'in-place':63})
        self.assertEqual(d['plots']['synchronous']['domain'],d['plots']['in-place']['domain'])

    def test_policy_chain_and_tolerance_loss(self):
        d=self.data['policy-iteration'];trace=d['result']['result']['trace']
        self.assertEqual([row['actions'][:2] for row in trace],[[0,0],[1,0],[1,1]])
        for row,want in zip(trace,[2,3.6,360/79]):self.assertAlmostEqual(row['values'][0],want)
        self.assertEqual(d['near_tie']['result']['actions'],[0])
        self.assertAlmostEqual(d['numbers']['remaining_gap'],5e-7/(1-.9))
        self.assertAlmostEqual(d['numbers']['certificate'],d['numbers']['remaining_gap'])
        self.assertGreater(d['numbers']['remaining_gap'],d['numbers']['tolerance'])

    def test_stable_actions_and_discount_scope(self):
        d=self.data['value-iteration']
        self.assertEqual(d['early_actions'],[[1,0],[1,1],[1,1]])
        self.assertEqual(d['grids']['early']['values'][1],[3.6,4])
        self.assertAlmostEqual(d['grids']['early']['values'][2][1],4.336)
        self.assertAlmostEqual(d['numbers']['early_residual'],.3024)
        self.assertEqual(d['bars']['discount']['values'],[1,1,88,160])
        self.assertAlmostEqual(d['numbers']['policy_bound']/d['numbers']['value_bound'],18)
        for (topic,lang,mobile),svg in self.trees.items():
            if topic!='value-iteration':continue
            for i,actions in enumerate(d['early_actions'],1):
                nodes=svg.findall(f'.//s:text[@data-early-actions="{i}"]',NS)
                self.assertIn(str(actions),' '.join(n.text or '' for n in nodes))

    def test_tables_and_policy_flow(self):
        for (topic,lang,mobile),svg in self.trees.items():
            d=self.data[topic];cells=svg.findall('.//s:rect[@data-kg-cell]',NS)
            self.assertEqual(len(cells),sum(len(g['values'])*len(g['columns']) for g in d['grids'].values()))
            width,height=map(float,svg.attrib['viewBox'].split()[2:])
            for node in cells:
                a=node.attrib;k,i,j=a['data-kg-cell'].split(':');value=d['grids'][k]['values'][int(i)][int(j)]
                self.assertEqual(float(a['data-value']),value)
                self.assertAlmostEqual(float(a['fill-opacity']),value/5)
                label=svg.find(f'.//s:text[@data-kg-cell-label="{k}:{i}:{j}"]',NS)
                self.assertEqual(label.text,f'{value:.3g}')
                self.assertLessEqual(float(a['x'])+float(a['width']),width)
                self.assertLessEqual(float(a['y'])+float(a['height']),height)
            for i,row in enumerate(d['flows'].get('policies',[])):
                label=svg.find(f'.//s:text[@data-flow-label="policies:{i}"]',NS)
                value=svg.find(f'.//s:text[@data-flow-value="policies:{i}"]',NS)
                self.assertEqual(label.text,row['label'][lang]);self.assertEqual(value.text,row['value'])


if __name__=='__main__':unittest.main()
