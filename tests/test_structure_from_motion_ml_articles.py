"""Formal numerical, bilingual, figure and review checks for structure-from-motion.
The algorithm is executed from the production English MDX, never imported from
preflight modules. Historical preparation files are comparison evidence only.
"""
from pathlib import Path
import itertools,json,math,re,types,unittest,hashlib
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
PREP=ROOT/'editorial/pending-010/preflight-010t'
FOLDER=ROOT/'editorial/pending-010/structure-from-motion'
EXPECTED_REVIEW='checked'
def read(locale):return (ROOT/f'src/content/articles/{locale}/structure-from-motion.mdx').read_text()
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)
m=types.ModuleType('sfm_article')
exec(compile(program(read('en')),'sfm-article','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)


def equivalent_sfm_run(case,actual,recorded):
    """Compare numerical results, allowing only sub-tolerance accepted-loss tails.

    LM accepts strict improvements. BLAS rounding near a stationary point can
    add a few decreasing steps without changing any scientifically resolved
    loss value. Keep the 1e-12 comparison, validate the count against its actual
    history, and compare histories with only that final plateau collapsed.
    """
    def resolved_history(run):
        history=run['bundle_robust_losses']
        case.assertIsInstance(run['accepted_bundle_steps'],int)
        case.assertEqual(run['accepted_bundle_steps'],len(history))
        case.assertTrue(1<=len(history)<=35)
        case.assertTrue(all(isinstance(v,(int,float)) and math.isfinite(v) for v in history))
        case.assertTrue(all(a>b for a,b in zip(history,history[1:])))
        # The first member of the final plateau anchors the comparison; do not
        # collapse gradual drift through pairwise chaining or interior steps.
        start=len(history)-1
        while start>0 and math.isclose(history[start-1],history[-1],rel_tol=1e-12,abs_tol=1e-12):
            start-=1
        return history[:start+1]
    a=resolved_history(actual);b=resolved_history(recorded)
    equivalent(case,actual['bundle_robust_losses'][-1],recorded['bundle_robust_losses'][-1])
    equivalent(case,a,b)
    omitted={'accepted_bundle_steps','bundle_robust_losses'}
    equivalent(case,{k:v for k,v in actual.items() if k not in omitted},
                    {k:v for k,v in recorded.items() if k not in omitted})

import itertools
import unittest
import numpy as np

class SfMChecks(unittest.TestCase):
    def scene(self,noise=0):return m.synthetic_scene(noise=noise)

    def test_rotation_group_and_skew_action(self):
        a=np.array([.2,-.1,.3]);b=np.array([.5,.2,-.1])
        np.testing.assert_allclose(m.skew(a)@b,np.cross(a,b))
        for scale in [0,1e-10,1,8]:
            r=m.rotation(scale*a);np.testing.assert_allclose(r.T@r,np.eye(3),atol=1e-12);self.assertAlmostEqual(np.linalg.det(r),1)
        np.testing.assert_allclose(m.rotation(-a),m.rotation(a).T,atol=1e-12)

    def test_normalization_and_centering(self):
        r,t,x,o,k=self.scene();p=m.normalize_pixels(o[0],k)
        np.testing.assert_allclose(p,x[:,:2]/x[:,2,None],atol=1e-14)
        centered,transform=m.center_scale(p);np.testing.assert_allclose(centered.mean(0),0,atol=1e-14)
        self.assertAlmostEqual(np.linalg.norm(centered,axis=1).mean(),np.sqrt(2))
        np.testing.assert_allclose((np.c_[p,np.ones(len(p))]@transform.T)[:,:2],centered)

    def test_essential_fit_singular_values_and_residual(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k);e=m.essential(a,b)
        expected=m.skew(t[1])@r[1];expected/=np.linalg.norm(expected)
        self.assertLess(min(np.linalg.norm(e-expected),np.linalg.norm(e+expected)),1e-10)
        singular=np.linalg.svd(e,compute_uv=False);self.assertAlmostEqual(singular[0],singular[1]);self.assertLess(singular[2],1e-12)
        self.assertLess(m.sampson(a,b,e).max(),1e-20)

    def test_exact_minimum_eight_points_uses_null_vector(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0,:8],k);b=m.normalize_pixels(o[1,:8],k)
        e=m.essential(a,b);self.assertLess(m.sampson(a,b,e).max(),1e-20)

    def test_sampson_scale_and_scalar_formula(self):
        r,t,x,o,k=self.scene(.2);a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k);e=m.skew(t[1])@r[1]
        distances=[]
        for p,q in zip(a,b):
            p=np.r_[p,1];q=np.r_[q,1];left=e@p;right=e.T@q
            distances.append((q@left)**2/(left[0]**2+left[1]**2+right[0]**2+right[1]**2))
        np.testing.assert_allclose(m.sampson(a,b,e),distances,atol=1e-20)
        np.testing.assert_allclose(m.sampson(a,b,7*e),distances,atol=1e-20)
        self.assertTrue(np.isinf(m.sampson(a,b,np.zeros((3,3)))).all())

    def test_ransac_rejects_constructed_outliers(self):
        r,t,x,o,k=self.scene(.2);o[1,:4]=o[1,[7,11,15,19]]
        a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k);e,mask=m.ransac_essential(a,b,2/700)
        self.assertEqual(mask.sum(),20);self.assertFalse(mask[:4].any())
        ee,mm=m.ransac_essential(a,b,2/700);np.testing.assert_array_equal(e,ee);np.testing.assert_array_equal(mask,mm)

    def test_pose_choice_and_triangulated_scale(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(o[1],k)
        rr,tt,points,ids=m.recover_pose(a,b,m.essential(a,b));scale=np.linalg.norm(t[1])
        self.assertEqual(len(ids),len(x));np.testing.assert_allclose(rr,r[1],atol=1e-10)
        np.testing.assert_allclose(tt,t[1]/scale,atol=1e-10);np.testing.assert_allclose(points,x[ids]/scale,atol=1e-9)

    def test_pure_rotation_and_collinear_initialization_fail(self):
        r,t,x,o,k=self.scene();a=m.normalize_pixels(o[0],k);b=m.normalize_pixels(m.project(x,r[1],np.zeros(3),k),k)
        with self.assertRaises(ValueError):m.essential(a,b)
        line=np.c_[np.arange(8),np.zeros(8)]
        with self.assertRaises(ValueError):m.essential(line,line+.1)
        with self.assertRaises(ValueError):m.essential(a[:7],b[:7])

    def test_triangulation_infinity_and_behind(self):
        with self.assertRaises(ValueError):m.triangulate([0,0],[0,0],np.eye(3),[-1,0,0])
        with self.assertRaises(ValueError):m.triangulate([0,0],[.1,0],np.eye(3),[-1,0,0])

    def test_pose_dlt_recovers_third_camera(self):
        r,t,x,o,k=self.scene();rr,tt=m.pose_dlt(x,o[2],k)
        np.testing.assert_allclose(rr,r[2],atol=1e-10);np.testing.assert_allclose(tt,t[2],atol=1e-9)
        with self.assertRaises(ValueError):m.pose_dlt(x[:5],o[2,:5],k)
        flat=x.copy();flat[:,2]=5
        with self.assertRaises(ValueError):m.pose_dlt(flat,m.project(flat,r[2],t[2],k),k)

    def test_every_bundle_parameter_jacobian(self):
        r,t,x,o,k=self.scene(.1);x=x[:10];o=o[:,:10];residual,j=m.residual_jacobian(r,t,x,o,k);eps=1e-6
        for column in range(j.shape[1]):
            d=np.zeros(j.shape[1]);d[column]=eps
            plus=m.residual_jacobian(*m.retract(r,t,x,d),o,k)[0]
            minus=m.residual_jacobian(*m.retract(r,t,x,-d),o,k)[0]
            np.testing.assert_allclose((plus-minus)/(2*eps),j[:,column],rtol=2e-6,atol=2e-7)

    def test_pose_jacobian_includes_translation_rotation(self):
        r,t,x,o,k=self.scene();residual,j=m.residual_jacobian(r,t,x,o,k)
        q=r[1]@x[0]+t[1];h=k@q;projector=(k[:2]*h[2]-h[:2,None]*k[2])/h[2]**2
        actual=j[2*len(x):2*len(x)+2,:3];wrong=projector@(-m.skew(r[1]@x[0]))
        self.assertGreater(np.linalg.norm(actual-wrong),1)

    def test_seven_degree_gauge_reduces_to_scale_after_anchor(self):
        r,t,x,o,k=self.scene();_,j=m.residual_jacobian(r,t,x,o,k)
        self.assertEqual(np.linalg.matrix_rank(j[:-1]),j.shape[1]-1)
        self.assertEqual(np.linalg.matrix_rank(j),j.shape[1])
        direction=np.r_[np.r_[np.zeros(3),t[1]],np.r_[np.zeros(3),t[2]],x.ravel()]
        np.testing.assert_allclose(j[:-1]@direction,0,atol=1e-10)
        self.assertGreater(abs(j[-1]@direction),50)

    def test_similarity_gauge_preserves_all_projections(self):
        r,t,x,o,k=self.scene();q=m.rotation([.3,-.2,.1]);shift=np.array([.7,-.4,.3]);scale=3.7
        new_x=scale*x@q.T+shift;new_r=r@q.T;new_t=scale*t-np.einsum('nij,j->ni',new_r,shift)
        for i in range(3):np.testing.assert_allclose(m.project(new_x,new_r[i],new_t[i],k),o[i],atol=1e-12)

    def test_huber_gradient_matches_directional_difference(self):
        r,t,x,o,k=self.scene(.1);o[1,0]+=[30,-20];residual,j=m.residual_jacobian(r,t,x,o,k)
        _,weighted,jw=m.huber_system(residual,j,2);analytic=jw.T@weighted
        direction=np.random.default_rng(2).normal(size=j.shape[1]);direction/=np.linalg.norm(direction);h=1e-6
        losses=[]
        for sign in [1,-1]:
            rr,jj=m.residual_jacobian(*m.retract(r,t,x,sign*h*direction),o,k);losses.append(m.huber_system(rr,jj,2)[0])
        self.assertAlmostEqual((losses[0]-losses[1])/(2*h),analytic@direction,places=4)

    def test_schur_matches_dense_with_point_blocks(self):
        r,t,x,o,k=self.scene(.2);residual,j=m.residual_jacobian(r,t,x,o,k);_,rw,jw=m.huber_system(residual,j)
        for damping in [1e-4,.01,1.]:
            h=jw.T@jw+damping*np.eye(j.shape[1]);g=jw.T@rw
            np.testing.assert_allclose(m.schur_step(h,g,12),-np.linalg.solve(h,g),atol=1e-8,rtol=1e-7)

    def test_schur_refuses_coupled_points(self):
        h=np.eye(12);h[6,9]=h[9,6]=.1
        with self.assertRaises(ValueError):m.schur_step(h,np.ones(12),6)

    def test_normalization_and_fixed_reference(self):
        r,t,x,o,k=self.scene();d=np.random.default_rng(3).normal(0,.001,size=12+3*len(x))
        rr,tt,xx=m.retract(r,t,x,d,normalize=True)
        np.testing.assert_array_equal(rr[0],r[0]);np.testing.assert_array_equal(tt[0],t[0]);self.assertAlmostEqual(np.linalg.norm(tt[1]),1)
        r0,t0,x0=m.retract(r,t,x,d)
        for i in range(3):np.testing.assert_allclose(m.project(xx,rr[i],tt[i],k),m.project(x0,r0[i],t0[i],k),atol=1e-12)

    def test_complete_pipeline_improves_without_metric_claim(self):
        result=m.demo();self.assertEqual(result['wrong_matches_retained'],0);self.assertEqual(result['triangulated_points'],20)
        self.assertGreater(result['pixel_coordinate_rmse_before'],5);self.assertLess(result['pixel_coordinate_rmse_after'],.15)
        self.assertAlmostEqual(result['final_second_baseline'],1,places=12);losses=result['bundle_robust_losses'];self.assertTrue(all(a>b for a,b in zip(losses,losses[1:])))
        self.assertGreater(len(losses),5);self.assertLess(result['dense_schur_max_difference'],1e-8)

    def test_tracks_enforce_one_observation_per_image(self):
        edges=[((0,0),(1,2)),((1,2),(2,4)),((0,1),(2,4)),((0,0),(1,2))]
        groups,rejected=m.feature_tracks(edges);self.assertEqual(len(rejected),1)
        self.assertEqual(groups,[[(0,0),(1,2),(2,4)],[(0,1)]])
        converted=[(list(a),list(b)) for a,b in edges]
        self.assertEqual(m.feature_tracks(converted),(groups,rejected))
        for group in groups:self.assertEqual(len({x[0] for x in group}),len(group))

    def test_track_greedy_order_is_not_a_semantic_guarantee(self):
        bad=((0,1),(2,4));good=[((0,0),(1,2)),((1,2),(2,4))]
        a,_=m.feature_tracks(good+[bad]);b,_=m.feature_tracks([bad]+good)
        self.assertNotEqual(a,b)
        with self.assertRaises(ValueError):m.feature_tracks([((-1,0),(0,0))])

    def test_bad_numeric_and_gauge_inputs(self):
        r,t,x,o,k=self.scene()
        with self.assertRaises(ValueError):m.project([[0,0,-1]],np.eye(3),np.zeros(3),k)
        with self.assertRaises(ValueError):m.sampson([[0,0]],[[0,0]],np.full((3,3),np.nan))
        with self.assertRaises(ValueError):m.bundle_adjust(r,t,x,o,k,iterations=0)
        r[0]=m.rotation([.1,0,0])
        with self.assertRaises(ValueError):m.residual_jacobian(r,t,x,o,k)

    def test_skew_calibration_round_trip_and_bad_intrinsics(self):
        r,t,x,o,k=self.scene();k[0,1]=17
        pixels=m.project(x,np.eye(3),np.zeros(3),k)
        np.testing.assert_allclose(m.normalize_pixels(pixels,k),x[:,:2]/x[:,2,None],atol=1e-14)
        for bad in [np.zeros((3,3)),np.diag([-1.,1,1]),np.diag([1.,1,0])]:
            with self.assertRaises(ValueError):m.normalize_pixels(pixels,bad)

    def test_missing_observations_have_no_zero_padding_bias(self):
        r,t,x,o,k=self.scene(.2);o[2,:4]=np.nan
        residual,j=m.residual_jacobian(r,t,x,o,k)
        self.assertEqual(len(residual),2*(3*len(x)-4)+1)
        expected=[]
        for camera in range(3):
            prediction=m.project(x,r[camera],t[camera],k)
            for point in range(len(x)):
                if np.isfinite(o[camera,point]).all():expected.extend(prediction[point]-o[camera,point])
        np.testing.assert_allclose(residual[:-1],expected,atol=1e-12)
        eps=1e-6;direction=np.random.default_rng(4).normal(size=j.shape[1]);direction/=np.linalg.norm(direction)
        plus=m.residual_jacobian(*m.retract(r,t,x,eps*direction),o,k)[0]
        minus=m.residual_jacobian(*m.retract(r,t,x,-eps*direction),o,k)[0]
        np.testing.assert_allclose((plus-minus)/(2*eps),j@direction,atol=2e-7,rtol=2e-6)

    def test_disconnected_graph_rejected_even_with_two_views_per_point(self):
        r,t,x,o,k=self.scene();r=np.r_[r,r[2:3]];t=np.r_[t,t[2:3]];o=np.r_[o,o[2:3]]
        o[:2,12:]=np.nan;o[2:,:12]=np.nan
        with self.assertRaisesRegex(ValueError,'Disconnected'):m.residual_jacobian(r,t,x,o,k)

    def test_partial_nan_and_single_view_points_rejected(self):
        r,t,x,o,k=self.scene();o[0,0,0]=np.nan
        with self.assertRaises(ValueError):m.residual_jacobian(r,t,x,o,k)
        r,t,x,o,k=self.scene();o[1:,0]=np.nan
        with self.assertRaises(ValueError):m.residual_jacobian(r,t,x,o,k)

class SfMDraftChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body={l:read(l) for l in ['en','zh']}
        cls.meta=json.loads((FOLDER/'metadata.json').read_text())['structure-from-motion']

    def test_bilingual_anchors_formulas_code_and_answers(self):
        for locale,s in self.body.items():
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',s),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',s,re.S),[(PREP/'sfm.py').read_text().rstrip()])
            self.assertEqual(s.count('<strong>答案：</strong>' if locale=='zh' else '<strong>Answer:</strong>'),4)
            self.assertNotIn('INSERT_',s)
        a=re.findall(r'\$\$(.*?)\$\$',self.body['en'],re.S)
        self.assertEqual(len(a),15);self.assertEqual(a,re.findall(r'\$\$(.*?)\$\$',self.body['zh'],re.S))

    def test_source_definitions_and_catalogue_ids(self):
        sources=self.meta['sources'];self.assertEqual(len(sources),4)
        catalogue={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(self.meta['prerequisites']+self.meta['related'])<=catalogue)
        for locale,s in self.body.items():
            front=json.loads(s.split('---\n')[1]);self.assertEqual(set(front['sources']),{r['id'] for r in sources})
            prose=re.sub(r'```.*?```|\$\$.*?\$\$','',s,flags=re.S)
            defs=dict(re.findall(r'^\[([^\]]+)\]: (\S+)$',prose,re.M));uses=set(re.findall(r'\[[^\]\n]+\]\[([^\]]+)\]',prose))
            self.assertEqual(set(defs),uses);self.assertEqual(set(defs.values()),{r['url'] for r in sources})

    def test_actual_output_and_missing_residual_example(self):
        actual=json.loads(json.dumps(m.demo()))
        saved=json.loads((PREP/'sfm-output.json').read_text());equivalent_sfm_run(self,actual,saved)
        for s in self.body.values():self.assertEqual(json.loads(re.findall(r'```json\n(.*?)\n```',s,re.S)[0]),saved)
        self.assertEqual(saved['bundle_observations'],20*3-3)
        self.assertEqual(2*saved['bundle_observations']+1,115)
        self.assertEqual(saved['wrong_matches_retained'],0)

    def test_displayed_projection_jacobian_with_nonzero_skew(self):
        q=np.array([.7,-.3,4.]);fx,fy,skew=650.,800.,31.
        k=np.array([[fx,skew,321],[0,fy,242],[0,0,1.]])
        x,y,z=q;written=np.array([[fx/z,skew/z,-(fx*x+skew*y)/z**2],[0,fy/z,-fy*y/z**2]])
        h=1e-6;numerical=np.zeros((2,3))
        for i in range(3):
            v=np.eye(3)[i]*h;a=k@(q+v);b=k@(q-v);numerical[:,i]=(a[:2]/a[2]-b[:2]/b[2])/(2*h)
        np.testing.assert_allclose(written,numerical,atol=3e-8)

    def test_normalization_uses_mean_distance_not_rms(self):
        p=np.array([[1.,1],[2,4],[9,3],[4,8]])
        normalized,t=m.center_scale(p)
        np.testing.assert_allclose(normalized.mean(axis=0),0,atol=1e-15)
        self.assertAlmostEqual(np.linalg.norm(normalized,axis=1).mean(),np.sqrt(2))
        self.assertGreater(np.sqrt(np.mean(np.sum(normalized**2,axis=1))),np.sqrt(2))
        np.testing.assert_allclose((np.c_[p,np.ones(4)]@t.T)[:,:2],normalized)




class SfMProductionChecks(unittest.TestCase):
    def test_checked_state_and_review_bindings(self):
        for locale in ['zh','en']:
            text=read(locale);front=json.loads(text.split('---',2)[1]);self.assertEqual(front['review'],EXPECTED_REVIEW)
            if EXPECTED_REVIEW=='checked':
                record=json.loads((ROOT/'src/data/reviews.json').read_text())['structure-from-motion']
                self.assertEqual(record['files'][locale],hashlib.sha256(text.encode()).hexdigest())
                self.assertEqual(record['kind'],'ai-technical-check')
                self.assertEqual({r['source'] for r in record['sourceChecks']},set(front['sources']))
                for path,value in record['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),value)

    def test_figure_data_matches_embedded_program(self):
        data=json.loads((ROOT/'public/examples/vision/structure-from-motion/data.json').read_text())
        equivalent_sfm_run(self,m.demo(),data['demo'])
        r,t,x,_,k=m.synthetic_scene();a=m.project(x,r[1],t[1],k);b=m.project(x*3,r[1],t[1]*3,k)
        np.testing.assert_allclose(a,data['same_pixels_original'],atol=1e-12)
        np.testing.assert_allclose(b,data['same_pixels_scaled'],atol=1e-12)
        self.assertLess(np.max(np.abs(a-b)),1e-12)

    def test_four_svg_variants_and_article_integration(self):
        for locale in ['zh','en']:
            text=read(locale)
            for mobile in [False,True]:
                name=locale+('-mobile' if mobile else '')+'.svg';path=ROOT/'public/examples/vision/structure-from-motion'/name
                svg=ET.fromstring(path.read_text());ns={'s':'http://www.w3.org/2000/svg'}
                self.assertTrue(svg.find('s:title',ns).text);self.assertTrue(svg.find('s:desc',ns).text)
                self.assertEqual(int(svg.attrib['width']),360 if mobile else 1000)
                self.assertIn('/examples/vision/structure-from-motion/'+name,text)
                self.assertGreater(len(svg.findall('.//s:circle',ns)),20)

if __name__=='__main__':unittest.main()
