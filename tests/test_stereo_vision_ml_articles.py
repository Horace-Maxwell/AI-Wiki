"""Independent numerical, bilingual and figure checks for stereo-vision."""
from pathlib import Path
import itertools,json,math,re,types,unittest
import numpy as np
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
DRAFTS=ROOT/'editorial/pending-010/stereo-vision'
PREP=ROOT/'editorial/pending-010/preflight-010s'
def read(locale):return (ROOT/'src/content/articles'/locale/'stereo-vision.mdx').read_text()
def header(text):return json.loads(text.split('---',2)[1])
def code(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)
m=types.ModuleType('stereo_formal')
exec(compile(code(read('en')),'stereo-formal','exec'),m.__dict__)

def check_values(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:check_values(case,a[key],b[key])
    elif isinstance(a,list):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):check_values(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

import unittest,itertools
import numpy as np


def penalty(a,b,p1,p2):return 0 if a==b else (p1 if abs(a-b)==1 else p2)

def exhaustive_path(costs,p1,p2):
    n,d=costs.shape
    def energy(labels):return sum(costs[i,v] for i,v in enumerate(labels))+sum(penalty(a,b,p1,p2) for a,b in zip(labels,labels[1:]))
    raw=np.array([min(energy(labels+(end,)) for labels in itertools.product(range(d),repeat=n-1)) for end in range(d)])
    if n==1:return raw
    previous=costs[:-1]
    minimum=min(sum(previous[i,v] for i,v in enumerate(labels))+sum(penalty(a,b,p1,p2) for a,b in zip(labels,labels[1:])) for labels in itertools.product(range(d),repeat=n-1))
    return raw-minimum


class StereoChecks(unittest.TestCase):
    def cameras(self):
        k=np.array([[700.,0,320],[0,710,240],[0,0,1.]])
        a=.07;r=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
        t=np.array([-.2,.01,.03]);return k,r,t,k@np.c_[np.eye(3),np.zeros(3)],k@np.c_[r,t]

    def test_epipolar_and_dlt_nonrectified_geometry(self):
        k,r,t,pl,pr=self.cameras();f=m.fundamental(k,k,r,t)
        self.assertEqual(np.linalg.matrix_rank(f),2)
        rng=np.random.default_rng(91)
        for _ in range(10):
            x=np.r_[rng.uniform(-.5,.5,2),rng.uniform(2,8),1]
            l=pl@x;q=pr@x;l=l/l[2];q=q/q[2]
            self.assertAlmostEqual(q@f@l,0,places=10)
            np.testing.assert_allclose(m.triangulate(l[:2],q[:2],pl,pr),x[:3],atol=1e-10)

    def test_triangulation_degeneracy_and_cheirality(self):
        k=np.eye(3);pl=np.c_[k,np.zeros(3)];pr=np.c_[k,[-1,0,0]]
        with self.assertRaises(ValueError):m.triangulate([0,0],[0,0],pl,pl)
        with self.assertRaises(ValueError):m.triangulate([0,0],[0,0],pl,pr)
        with self.assertRaises(ValueError):m.triangulate([0,0],[.5,0],pl,pr)
        with self.assertRaises(ValueError):m.fundamental(k,k,k,[0,0,0])

    def test_rectified_depth_offset_and_image_scale(self):
        z,_,valid=m.disparity_depth([40],800,.1,20)
        np.testing.assert_allclose(z,[4]);self.assertTrue(valid.all())
        self.assertEqual(m.disparity_depth([40],800,.1)[0][0],2)
        np.testing.assert_allclose(m.disparity_depth([20],400,.1,10)[0],z)
        self.assertEqual(m.disparity_depth([-10],800,.1,-30)[0][0],4)

    def test_depth_error_propagation_finite_difference(self):
        d=np.array([5.,20.,100.]);_,sigma,_=m.disparity_depth(d,800,.1);h=1e-5
        actual=(m.disparity_depth(d+h,800,.1)[0]-m.disparity_depth(d-h,800,.1)[0])/(2*h)
        np.testing.assert_allclose(np.abs(actual),sigma,rtol=1e-8)
        self.assertAlmostEqual(sigma[0]/sigma[1],16)

    def test_invalid_disparity_is_not_a_finite_depth(self):
        z,s,valid=m.disparity_depth([0,-1,np.nan,2],800,.1)
        np.testing.assert_array_equal(valid,[False,False,False,True]);self.assertTrue(np.isnan(z[:3]).all());self.assertTrue(np.isnan(s[:3]).all())

    def test_cost_volume_scalar_patch_reference(self):
        rng=np.random.default_rng(4);a=rng.normal(size=(4,6,3));b=rng.normal(size=a.shape)
        c=m.cost_volume(a,b,3,radius=1)
        for y,x,d in np.ndindex(c.shape):
            valid=1<=y<3 and 1<=x<5 and 1<=x-d<5
            if not valid:self.assertTrue(np.isinf(c[y,x,d]));continue
            expected=sum((a[y+i,x+j,k]-b[y+i,x-d+j,k])**2 for i,j,k in itertools.product([-1,0,1],[-1,0,1],range(3)))/27
            self.assertAlmostEqual(c[y,x,d],expected)

    def test_both_reference_directions(self):
        a=np.array([[.1,.7,.2,.9,.4]]);b=np.array([[.7,.2,.9,.4,.6]])
        left=m.cost_volume(a,b,2);right=m.cost_volume(b,a,2,direction=1)
        np.testing.assert_allclose(left[:,1:,1],0);np.testing.assert_allclose(right[:,:-1,1],0)
        self.assertTrue(np.isinf(left[0,0,1]));self.assertTrue(np.isinf(right[0,-1,1]))

    def test_sgm_every_direction_against_exhaustive_paths(self):
        c=np.random.default_rng(18).integers(0,9,(3,3,3)).astype(float);expected_total=np.zeros_like(c)
        for direction in m.DIRECTIONS:
            actual=m.path_costs(c,direction,1,3);dy,dx=direction
            for y,x in np.ndindex(c.shape[:2]):
                path=[];py,px=y,x
                while 0<=py<3 and 0<=px<3:
                    path.append(c[py,px]);py-=dy;px-=dx
                exact=exhaustive_path(np.array(path[::-1]),1,3)
                np.testing.assert_allclose(actual[y,x],exact)
                expected_total[y,x]+=exact
        disparity,total=m.sgm(c,1,3)
        np.testing.assert_allclose(total,expected_total);np.testing.assert_array_equal(disparity,expected_total.argmin(2))

    def test_zero_penalties_and_stable_ties(self):
        c=np.random.default_rng(8).uniform(size=(3,4,5));d,total=m.sgm(c,0,0)
        np.testing.assert_allclose(total,8*c);np.testing.assert_array_equal(d,c.argmin(2))
        d,_=m.sgm(np.zeros((2,3,4)))
        np.testing.assert_array_equal(d,0)

    def test_invalid_costs_reset_paths_without_nan(self):
        c=np.full((3,4,3),np.inf);c[1,1:3]=[[1,0,2],[0,2,1]]
        d,total=m.sgm(c)
        self.assertFalse(np.isnan(total).any());self.assertTrue(np.isnan(d[0]).all());self.assertTrue(np.isfinite(d[1,1:3]).all())

    def test_sgm_is_not_exact_2d_energy_minimization(self):
        c=np.array([[[0.,5,1],[2,7,0]],[[4,2,3],[7,1,6]]]);d,_=m.sgm(c,2,3)
        # Eight-neighbor graph on this 2x2 image has all six undirected edges.
        edges=list(itertools.combinations(range(4),2))
        def energy(labels):return sum(c.reshape(4,3)[i,v] for i,v in enumerate(labels))+sum(penalty(labels[a],labels[b],2,3) for a,b in edges)
        exact=min((energy(l),l) for l in itertools.product(range(3),repeat=4))
        self.assertEqual(exact,(10.,(2,2,2,2)))
        self.assertEqual(energy(tuple(d.astype(int).flat)),14)

    def test_left_right_sign_bounds_and_tolerance(self):
        l=np.array([[0.,1.,2.]]);r=np.array([[1.,0.,0.]])
        mask=m.left_right_check(l,r,0)
        np.testing.assert_array_equal(mask,[[False,True,False]])
        relaxed=m.left_right_check(l,r,1)
        self.assertTrue(relaxed[0,1] and relaxed[0,2])
        # Both are mapped to x_right=0: tolerance need not enforce uniqueness.
        with self.assertRaises(ValueError):m.left_right_check([[.5]],[[.5]])
        self.assertFalse(m.left_right_check([[2]],[[0]])[0,0])

    def test_soft_argmin_full_cost_gradient(self):
        c=np.array([.2,1.,-.5,.7]);mean,prob,g,valid=m.soft_argmin(c,.7);h=1e-6
        self.assertTrue(valid);self.assertAlmostEqual(prob.sum(),1)
        for i in range(4):
            a=c.copy();b=c.copy();a[i]+=h;b[i]-=h
            self.assertAlmostEqual((m.soft_argmin(a,.7)[0]-m.soft_argmin(b,.7)[0])/(2*h),g[i],places=7)

    def test_bimodal_expectation_is_not_supported_mode(self):
        mean,p,_,_=m.soft_argmin([0,10,0],.2)
        self.assertEqual(mean,1);self.assertLess(p[1],1e-20)
        self.assertEqual(m.soft_argmin([0,10,0],.01)[0],1)

    def test_soft_cost_shift_temperature_and_invalid_rows(self):
        c=np.array([[1.,2.,3.],[np.inf,np.inf,np.inf]])
        mean,p,g,valid=m.soft_argmin(c,.7)
        np.testing.assert_allclose(m.soft_argmin(c+5,.7)[1],p)
        np.testing.assert_allclose(m.soft_argmin(2*c,1.4)[1],p)
        self.assertFalse(valid[1]);self.assertTrue(np.isnan(mean[1]));np.testing.assert_array_equal(g[1],0)

    def test_all_six_learned_parameters_and_60_input_values(self):
        rng=np.random.default_rng(37);a=rng.normal(size=(2,5,3));b=rng.normal(size=a.shape);w=rng.normal(0,.3,(3,2));target=np.ones((2,5));mask=np.ones((2,5),bool);mask[:,0]=False
        loss,dw,da,db,_=m.learned_cost_loss(a,b,w,target,mask);h=1e-6
        args=[a,b,w];grad=[da,db,dw]
        for group,value in enumerate(args):
            for idx in np.ndindex(value.shape):
                plus=[x.copy() for x in args];minus=[x.copy() for x in args];plus[group][idx]+=h;minus[group][idx]-=h
                f=lambda v:m.learned_cost_loss(*v,target,mask)[0]
                self.assertAlmostEqual((f(plus)-f(minus))/(2*h),grad[group][idx],places=7)

    def test_shared_feature_update_is_real(self):
        d=m.demo();self.assertEqual(d['learned_feature_parameters'],6);self.assertLess(d['learned_loss_after'],d['learned_loss_before'])

    def test_scene_zbuffer_visibility_and_consistency_false_acceptance(self):
        a,b,d,visible=m.render_scene()
        self.assertEqual(visible.sum(),84);self.assertFalse(visible[:,:2].any());self.assertFalse(visible[:,6:8].any())
        for y,x in np.argwhere(visible):self.assertEqual(a[y,x],b[y,x-d[y,x]])
        result=m.demo();self.assertEqual(result['consistent_but_occluded'],2)
        self.assertEqual(result['consistency_retained'],83)
        self.assertGreater(result['sgm_visible_mae'],0)

    def test_positive_projection_matrix_rescaling(self):
        k,r,t,pl,pr=self.cameras();x=np.array([.1,.2,4.,1]);a=pl@x;b=pr@x
        result=m.triangulate(a[:2]/a[2],b[:2]/b[2],7*pl,3*pr)
        np.testing.assert_allclose(result,x[:3],atol=1e-10)

    def test_invalid_inputs(self):
        cases=[(m.disparity_depth,([1],0,1)),(m.cost_volume,(np.ones((2,2)),np.ones((2,2)),-1)),
               (m.sgm,(np.ones((1,1,2)),2,1)),(m.sgm,(np.full((1,1,2),np.nan),)),
               (m.sgm,(np.ones((1,1,2)),.1,.2,())),(m.soft_argmin,([1,2],0)),
               (m.soft_argmin,([np.nan],)),(m.path_costs,(np.ones((1,1,2)),(0,0),.1,.2))]
        for f,args in cases:
            with self.assertRaises(ValueError):f(*args)

if __name__=='__main__':unittest.main()

class StereoDraftChecks(unittest.TestCase):
    def test_bilingual_structure_equations_and_answers(self):
        en,zh=read('en'),read('zh');anchors=['intuition','theory','implementation','limitations','exercises','research']
        formulas=lambda t:re.findall(r'^\$\$\n(.*?)\n\$\$$',t,re.S|re.M)
        self.assertEqual(len(formulas(en)),12);self.assertEqual(formulas(en),formulas(zh))
        for locale,text,label in [('en',en,'Answer:'),('zh',zh,'答案：')]:
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),anchors)
            exercise=text.split('<h2 id="exercises">',1)[1].split('<h2 id="research">',1)[0]
            self.assertEqual(re.findall(r'^(\d)\. ',exercise,re.M),['1','2','3','4'])
            self.assertEqual(exercise.count(f'<strong>{label}</strong>'),4)
            self.assertEqual(header(text)['locale'],locale);self.assertEqual(header(text)['review'],'checked')
            self.assertNotIn('@@',text)

    def test_complete_code_and_actual_output(self):
        program=code(read('en'));self.assertEqual(program,code(read('zh')));self.assertEqual(program,(PREP/'stereo.py').read_text().rstrip())
        api=types.ModuleType('stereo_draft');exec(compile(program,'stereo-draft','exec'),api.__dict__);actual=api.demo()
        check_values(self,actual,json.loads((PREP/'stereo-output.json').read_text()))
        for locale in ['en','zh']:check_values(self,actual,json.loads(re.search(r'```json\n(.*?)\n```',read(locale),re.S).group(1)))
        self.assertEqual(actual['consistent_but_occluded'],2);self.assertEqual(actual['soft_bimodal_mean'],1)
        self.assertEqual(actual['learned_feature_parameters'],6);self.assertLess(actual['learned_loss_after'],actual['learned_loss_before'])

    def test_sources_and_topic_relationships(self):
        meta=json.loads((DRAFTS/'metadata.json').read_text())['stereo-vision'];sources={r['id']:r for r in meta['sources']}
        shared=next(r for r in json.loads((ROOT/'editorial/pending-010/depth-estimation/metadata.json').read_text())['depth-estimation']['sources'] if r['id']=='depth-camera')
        self.assertEqual(sources['depth-camera'],shared);self.assertEqual(len(sources),7)
        known={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(meta['prerequisites']+meta['related'])<=known);self.assertNotIn('stereo-vision',meta['prerequisites'])
        for locale in ['en','zh']:
            text=read(locale);refs=dict(re.findall(r'^\[([^\]]+)\]: (https?://\S+)$',text,re.M));self.assertEqual(set(refs),set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',text)))
            self.assertEqual(set(header(text)['sources']),set(sources))
            self.assertEqual({'depth-camera' if k=='camera' else 'stereo-'+k:v for k,v in refs.items()},{k:s['url'] for k,s in sources.items()})

    def test_exercise_numbers_and_explicit_energy_convention(self):
        api=types.ModuleType('stereo_answers');exec(code(read('en')),api.__dict__)
        self.assertEqual(api.disparity_depth([40],800,.1,20)[0][0],4)
        self.assertEqual(api.disparity_depth([20],400,.1,10)[0][0],4)
        self.assertEqual(api.soft_argmin([0,10,0],.01)[0],1)
        self.assertTrue(api.left_right_check([[0,1,2]],[[1,0,0]],1)[0,2])
        costs=[[0,5,1],[2,7,0],[4,2,3],[7,1,6]]
        def penalty(a,b):return 0 if a==b else 2 if abs(a-b)==1 else 3
        def energy(labels):return sum(c[d] for c,d in zip(costs,labels))+sum(penalty(labels[a],labels[b]) for a,b in itertools.combinations(range(4),2))
        best=min((energy(labels),labels) for labels in itertools.product(range(3),repeat=4))
        self.assertEqual(best,(10,(2,2,2,2)))
        labels,_=api.sgm(api.np.array(costs).reshape(2,2,3),2,3)
        self.assertEqual(energy(tuple(labels.astype(int).flat)),14)

    def test_event_date_precision_and_histories(self):
        meta=json.loads((DRAFTS/'metadata.json').read_text())['stereo-vision'];events=meta['timeline'];self.assertEqual(len(events),4)
        sources={r['id']:r for r in meta['sources']};e=json.loads((ROOT/'editorial/pending-010/source-evidence-010s.json').read_text());history={r['url']:r['firstSubmitted'] for r in e['histories']}
        self.assertEqual(events[0][9],'2001-11');self.assertEqual(events[1][0],2005);self.assertIsNone(events[1][9])
        for event in events:
            self.assertEqual(event[6],['stereo-vision']);self.assertTrue(set(event[7])<=sources.keys())
        for event in events[2:]:
            self.assertEqual(event[9],history[sources[event[7][0]]['url']])
            for locale in ['en','zh']:self.assertIn(event[9],read(locale))

class StereoFigureChecks(unittest.TestCase):
    def test_program_data_and_accessible_bilingual_figure_links(self):
        for topic,stem in [('stereo-vision', 'stereo')]:
            folder=ROOT/f'public/examples/vision/{topic}'
            self.assertEqual((folder/'data.json').read_bytes(),(ROOT/f'editorial/pending-010/preflight-010s/{stem}-output.json').read_bytes())
            for locale in ['en','zh']:
                article=(ROOT/f'src/content/articles/{locale}/{topic}.mdx').read_text()
                for suffix,width in [('-mobile',320),('',960)]:
                    path=folder/f'{locale}{suffix}.svg';svg=ET.fromstring(path.read_text());self.assertEqual(svg.attrib['role'],'img')
                    self.assertEqual(float(svg.attrib['viewBox'].split()[2]),width)
                    for tag in ['title','desc']:self.assertTrue(svg.find('{http://www.w3.org/2000/svg}'+tag).text)
                    self.assertIn(f'/examples/vision/{topic}/{locale}{suffix}.svg',article)
                    for rect in svg.findall('{http://www.w3.org/2000/svg}rect'):
                        self.assertGreaterEqual(float(rect.attrib['width']),0)
                        self.assertLessEqual(float(rect.attrib.get('x',0))+float(rect.attrib['width']),width+1e-6)
                self.assertEqual(article.count('<figure>'),1)
                self.assertIn('not benchmark performance' if locale=='en' else '不是基准成绩',article)
