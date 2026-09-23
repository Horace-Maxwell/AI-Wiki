"""Numerical meaning and visible geometry of the actual bilingual bandit figures."""
from pathlib import Path
import ast,importlib.util,math,re,unittest
from computed_figure_checks import ComputedFigureChecks,NS
R=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('bandit_figures',R/'scripts/render-bandit-examples.py');f=importlib.util.module_from_spec(spec);spec.loader.exec_module(f)
class BanditFigures(ComputedFigureChecks,unittest.TestCase):
    renderer=f
    def test_epsilon_probability_and_uncertainty_labels(self):
        d=self.data['exploration-exploitation']
        for actual,expected in zip(d['bars']['policy']['values'],[.1,.45,.45]):self.assertAlmostEqual(actual,expected,delta=1e-12)
        self.assertAlmostEqual(sum(d['bars']['policy']['values']),1)
        self.assertEqual(d['numbers']['lock_pulls'],20);self.assertAlmostEqual(d['numbers']['floor'],7/300)
        for i,k in enumerate(['greedy','constant','slow','fast']):
            r=d['result']['comparisons'][k]['pseudoregret'];self.assertEqual(d['bars']['loss']['values'][i],r['mean'])
            for lang in ['en','zh']:self.assertIn(f"SE {r['se']:.4g}",d['bars']['loss']['labels'][i][lang])

    def test_reward_noise_accounting_retains_negative_values(self):
        d=self.data['multi-armed-bandits'];v=d['bars']['accounting']['values']
        for a,b in zip(v,[1.15,-.95,.2]):self.assertAlmostEqual(a,b)
        self.assertAlmostEqual(v[0]+v[1],v[2])
        for actual,expected in zip(d['bars']['lucky']['values'],[0,-.9]):self.assertAlmostEqual(actual,expected,delta=1e-12)
        self.assertAlmostEqual(d['numbers']['round_robin'],140,delta=1e-12)
        self.assertAlmostEqual(d['numbers']['observed_mean'],137.75)

    def test_ucb_components_clock_and_three_different_quantities(self):
        d=self.data['ucb'];rows=d['grids']['components']['values']
        for row,mean,count,index in zip(rows,[.55,.4],[90,10],d['bars']['index']['values']):
            self.assertAlmostEqual(row[0],mean);self.assertAlmostEqual(row[1],math.sqrt(2*math.log(100)/count));self.assertAlmostEqual(sum(row),index)
        self.assertGreater(d['bars']['index']['values'][1],d['bars']['index']['values'][0])
        self.assertEqual(d['numbers']['fourth_clock'],3)
        _,bound,path=d['bars']['guarantees']['values'];self.assertAlmostEqual(bound,8*math.log(800)*(1/.45+1/.25)+(1+math.pi**2/3)*.7)
        self.assertEqual(path,360)

    def test_thompson_density_and_selection_probability_are_distinct(self):
        d=self.data['thompson-sampling'];p=d['plots']['density'];xs=p['x'];a,b=p['series']
        for x,y,z in zip(xs,a['values'],b['values']):self.assertAlmostEqual(y,2*x);self.assertEqual(z,1)
        for line in [a,b]:
            area=sum((xs[i+1]-xs[i])*(line['values'][i]+line['values'][i+1])/2 for i in range(len(xs)-1));self.assertAlmostEqual(area,1)
        exact,sampled=d['bars']['selection']['values'];self.assertAlmostEqual(exact,2/3);self.assertAlmostEqual(sampled,.6635)
        self.assertEqual(d['result']['posterior_example']['alpha'],[2,1]);self.assertEqual(d['result']['posterior_example']['beta'],[1,1])

    def test_context_policy_baselines_and_log_selection(self):
        d=self.data['contextual-bandits'];table=d['grids']['rewards']['values']
        self.assertEqual(table,[[.8,.3],[.2,.9]])
        for a,b in zip(d['bars']['policy']['values'],[sum(row[0] for row in table)/2,sum(row[1] for row in table)/2,sum(max(row) for row in table)/2]):self.assertAlmostEqual(a,b)
        self.assertEqual(d['numbers']['matches'],400);self.assertAlmostEqual(d['numbers']['replay_mean'],.854)
        biased,target=d['bars']['bias']['values'];self.assertAlmostEqual(biased,.9*.8+.1*.9);self.assertAlmostEqual(target,(.8+.9)/2)

    def test_reward_table_is_read_from_actual_manuscript(self):
        path=R/('src/content/articles/en/contextual-bandits.mdx' if self.production else 'editorial/pending-014/drafts-014i/contextual-bandits/en.mdx')
        code=re.findall(r'```python\n(.*?)\n```',path.read_text(),re.S)[0]
        train=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name=='train')
        assignment=next(n for n in train.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='means' for t in n.targets))
        self.assertEqual(self.data['contextual-bandits']['grids']['rewards']['values'],ast.literal_eval(assignment.value))

    def test_matrix_cells_and_unconnected_arm_cards(self):
        for (topic,lang,mobile),svg in self.trees.items():
            d=self.data[topic];seen=set();w,h=map(float,svg.attrib['viewBox'].split()[2:])
            for node in svg.findall('.//s:rect[@data-kg-cell]',NS):
                a=node.attrib;k,i,j=a['data-kg-cell'].split(':');i=int(i);j=int(j);seen.add((k,i,j));grid=d['grids'][k];v=grid['values'][i][j]
                self.assertEqual(float(a['data-value']),v);self.assertAlmostEqual(float(a['fill-opacity']),abs(v)/max(map(abs,grid['domain'])))
                self.assertEqual(svg.find(f'.//s:text[@data-kg-cell-label="{k}:{i}:{j}"]',NS).text,f'{v:.3g}')
                self.assertLessEqual(float(a['x'])+float(a['width']),w);self.assertLessEqual(float(a['y'])+float(a['height']),h)
            self.assertEqual(seen,{(k,i,j) for k,g in d['grids'].items() for i,row in enumerate(g['values']) for j in range(len(row))})
            if topic=='multi-armed-bandits':
                self.assertEqual(svg.findall('.//s:path[@data-flow-edge]',NS),[])
                for i,row in enumerate(d['flows']['observed']):
                    self.assertEqual(svg.find(f'.//s:text[@data-flow-label="observed:{i}"]',NS).text,row['label'][lang])
                    self.assertEqual(svg.find(f'.//s:text[@data-flow-value="observed:{i}"]',NS).text,row['value'].replace('mean = ','均值 = ') if lang=='zh' else row['value'])
if __name__=='__main__':unittest.main()
