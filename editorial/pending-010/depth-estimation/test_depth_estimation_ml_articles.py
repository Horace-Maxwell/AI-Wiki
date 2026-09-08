"""Independent numerical, bilingual and figure checks for depth-estimation."""
from pathlib import Path
import itertools,json,math,re,types,unittest
import numpy as np
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
DRAFTS=ROOT/'editorial/pending-010/depth-estimation'
PREP=ROOT/'editorial/pending-010/preflight-010s'
def read(locale):return (ROOT/'src/content/articles'/locale/'depth-estimation.mdx').read_text()
def header(text):return json.loads(text.split('---',2)[1])
def code(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)
m=types.ModuleType('depth_formal')
exec(compile(code(read('en')),'depth-formal','exec'),m.__dict__)

def check_values(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:check_values(case,a[key],b[key])
    elif isinstance(a,list):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):check_values(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

import unittest
import numpy as np


class DepthChecks(unittest.TestCase):
    def setup_camera(self):
        k=np.array([[4.,.2,3],[0,5,2],[0,0,1.]])
        p=np.array([[1.2,1.3],[2.1,1.4],[3.3,2.2]])
        return k,p,np.array([2.,3.,4.])

    def test_projection_backprojection_and_depth_not_range(self):
        k,p,z=self.setup_camera();x=m.backproject(p,z,k)
        np.testing.assert_allclose(m.project(x,k),p,atol=1e-12)
        np.testing.assert_allclose(x[:,2],z)
        self.assertTrue(np.all(np.linalg.norm(x,axis=1)>z))
        np.testing.assert_allclose(m.project(5*x,k),p)

    def test_resize_and_crop_intrinsics(self):
        k,p,z=self.setup_camera();x=m.backproject(p,z,k)
        resized=k.copy();resized[:2]*=.5
        np.testing.assert_allclose(m.project(x,resized),.5*p)
        cropped=k.copy();cropped[:2,2]-=[.3,.7]
        np.testing.assert_allclose(m.project(x,cropped),p-[.3,.7])

    def test_scale_gauge_changes_depth_and_translation_together(self):
        k,p,z=self.setup_camera();r=np.eye(3);t=np.array([.2,-.1,.3])
        uv,_,_=m.warp_coordinates(p,z,k,r,t)
        scaled,_,_=m.warp_coordinates(p,11*z,k,r,11*t)
        np.testing.assert_allclose(uv,scaled,atol=1e-12)
        changed,_,_=m.warp_coordinates(p,11*z,k,r,t)
        self.assertGreater(np.max(np.abs(uv-changed)),.05)

    def test_nontrivial_pure_rotation_has_no_depth_information(self):
        k,p,z=self.setup_camera();a=.17;r=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
        uv,gradient,front=m.warp_coordinates(p,z,k,r,np.zeros(3))
        other,_,_=m.warp_coordinates(p,z*np.array([3,5,7]),k,r,np.zeros(3))
        np.testing.assert_allclose(uv,other,atol=1e-12)
        np.testing.assert_allclose(gradient,0,atol=1e-12);self.assertTrue(front.all())

    def test_warp_depth_jacobian_finite_difference(self):
        k,p,z=self.setup_camera();t=[.2,-.1,.3];r=np.eye(3)
        uv,gradient,_=m.warp_coordinates(p,z,k.tolist(),r,t);h=1e-6
        for i in range(len(z)):
            a=z.copy();b=z.copy();a[i]+=h;b[i]-=h
            ua=m.warp_coordinates(p,a,k,r,t)[0];ub=m.warp_coordinates(p,b,k,r,t)[0]
            np.testing.assert_allclose((ua[i]-ub[i])/(2*h),gradient[i],rtol=1e-6,atol=1e-9)

    def test_bilinear_affine_plane_and_image_gradient(self):
        yy,xx=np.mgrid[:5,:7];image=2*xx+3*yy+1;p=np.array([[1.3,2.4],[5.8,3.9]])
        value,gradient,valid=m.bilinear(image,p)
        np.testing.assert_allclose(value,2*p[:,0]+3*p[:,1]+1)
        np.testing.assert_allclose(gradient,[[2,3],[2,3]]);self.assertTrue(valid.all())

    def test_bilinear_invalid_boundaries(self):
        p=np.array([[0.,0.],[3.,1.],[1.,3.],[-.01,1.],[np.nan,1.]])
        value,gradient,valid=m.bilinear(np.ones((4,4)),p)
        np.testing.assert_array_equal(valid,[True,False,False,False,False])
        np.testing.assert_array_equal(value,[1,0,0,0,0]);np.testing.assert_allclose(gradient,0)

    def test_photometric_gradient_and_mask(self):
        k,p,z=self.setup_camera();yy,xx=np.mgrid[:5,:7];image=.1*xx**2+.07*yy**2;target=np.array([.2,.3,.4])
        loss,g,valid=m.photometric_depth_loss(p,z,target,image,k,np.eye(3),[.2,-.1,.3]);self.assertTrue(valid.all());h=1e-6
        for i in range(len(z)):
            a=z.copy();b=z.copy();a[i]+=h;b[i]-=h
            f=lambda d:m.photometric_depth_loss(p,d,target,image,k,np.eye(3),[.2,-.1,.3])[0]
            self.assertAlmostEqual((f(a)-f(b))/(2*h),g[i],places=7)
        p=np.vstack([p,[100,100]]);z=np.r_[z,2.];target=np.r_[target,0.]
        new,grad,valid=m.photometric_depth_loss(p,z,target,image,k,np.eye(3),[.2,-.1,.3])
        self.assertAlmostEqual(new,loss);self.assertFalse(valid[-1]);self.assertEqual(grad[-1],0)

    def test_empty_photometric_support_is_not_zero_loss(self):
        with self.assertRaises(ValueError):m.photometric_depth_loss([[100,100]],[2],[0],np.ones((4,4)),np.eye(3),np.eye(3),[0,0,0])
        uv,g,valid=m.warp_coordinates([[1,1]],[1],np.eye(3),np.eye(3),[0,0,-2])
        self.assertFalse(valid[0]);self.assertTrue(np.isnan(uv).all());np.testing.assert_array_equal(g,0)

    def test_minimum_and_strict_automask_ties(self):
        value,mask=m.reprojection_selection([[.1,10],[5,.2]],[[.3,.1],[.4,.8]])
        np.testing.assert_allclose(value,[.1,.2]);np.testing.assert_array_equal(mask,[True,False])
        _,mask=m.reprojection_selection([[.1,.2]],[[.1,.2]])
        self.assertFalse(mask.any())

    def test_log_scale_invariance_only_at_lambda_one(self):
        p=np.array([.1,.2,.5]);y=np.array([1.,2.,4.])
        self.assertAlmostEqual(m.log_depth_loss(p,y,lam=1)[0],m.log_depth_loss(p+3,y,lam=1)[0])
        self.assertAlmostEqual(m.log_depth_loss(p,y,lam=1)[1].sum(),0)
        self.assertNotAlmostEqual(m.log_depth_loss(p,y,lam=.5)[0],m.log_depth_loss(p+3,y,lam=.5)[0])

    def test_ordered_pair_form_requires_half_factor(self):
        # Eigen arXiv v1 p4 Eq2 uses 1/n^2 with sum i,j. With ordered
        # pairs the factor must be 1/(2*n^2) to equal Eq1 and Eq3.
        for error in [np.array([0.,1.]), np.array([-.3,1.1,2.,-.8])]:
            n=len(error)
            ordered=sum((a-b)**2 for a in error for b in error)/(2*n*n)
            centered=np.mean((error-error.mean())**2)
            actual=m.log_depth_loss(error,np.ones(n),lam=1)[0]
            self.assertAlmostEqual(actual,ordered)
            self.assertAlmostEqual(actual,centered)
        self.assertAlmostEqual(m.log_depth_loss([0.,1.],[1.,1.],lam=1)[0],.25)
        self.assertEqual(sum((a-b)**2 for a in [0,1] for b in [0,1])/4,.5)

    def test_camera_to_world_rays_preserve_optical_depth(self):
        k,p,z=self.setup_camera();theta=.3
        rotation=np.array([[np.cos(theta),0,np.sin(theta)],[0,1,0],[-np.sin(theta),0,np.cos(theta)]])
        origin=np.array([.1,.3,-.2])
        homogeneous=np.column_stack([p,np.ones(len(p))])
        world_rays=np.linalg.solve(k,homogeneous.T).T@rotation.T
        world=origin+z[:,None]*world_rays
        np.testing.assert_allclose((world-origin)@rotation,m.backproject(p,z,k),atol=1e-12)
        unit_rays=world_rays/np.linalg.norm(world_rays,axis=1,keepdims=True)
        self.assertGreater(np.max(np.abs(origin+z[:,None]*unit_rays-world)),.1)
        # Under this explicitly stated convention K R p is not R inv(K) p.
        incompatible=(k@rotation@homogeneous.T).T
        self.assertGreater(np.max(np.linalg.norm(np.cross(incompatible,world_rays),axis=1)),1)

    def test_log_loss_gradient_and_missing_truth(self):
        p=np.array([.1,.2,.3,.4]);y=np.array([1.,2.,np.nan,4.]);mask=np.array([1,1,0,1],dtype=bool)
        loss,g=m.log_depth_loss(p,y,mask,.5);h=1e-6
        for i in range(4):
            a=p.copy();b=p.copy();a[i]+=h;b[i]-=h
            self.assertAlmostEqual((m.log_depth_loss(a,y,mask)[0]-m.log_depth_loss(b,y,mask)[0])/(2*h),g[i],places=8)
        self.assertEqual(g[2],0)

    def test_network_forward_scalar_reference(self):
        x=np.arange(36).reshape(3,4,3)/36;p=m.initialize();result,_=m.forward(x,p)
        expected=np.zeros((2,3))
        for y,z in np.ndindex(expected.shape):
            channels=[]
            for c in range(2):
                value=p['bias'][c]+sum(x[y+i,z+j,k]*p['kernel'][i,j,k,c] for i,j,k in np.ndindex(2,2,3))
                channels.append(np.tanh(value))
            expected[y,z]=sum(v*w for v,w in zip(channels,p['head']))+p['offset'][0]
        np.testing.assert_allclose(result,expected,atol=1e-12)

    def test_all_29_parameters_and_36_pixels(self):
        x=np.random.default_rng(5).normal(size=(3,4,3));p=m.initialize();truth=np.array([[1.,2.,3.],[2.,3.,4.]])
        pred,cache=m.forward(x,p);_,g=m.log_depth_loss(pred,truth);dx,dp=m.backward(g,cache);h=1e-6
        objective=lambda x,p:m.log_depth_loss(m.forward(x,p)[0],truth)[0]
        for key,value in p.items():
            for idx in np.ndindex(value.shape):
                a={k:v.copy() for k,v in p.items()};b={k:v.copy() for k,v in p.items()};a[key][idx]+=h;b[key][idx]-=h
                self.assertAlmostEqual((objective(x,a)-objective(x,b))/(2*h),dp[key][idx],places=7)
        for idx in np.ndindex(x.shape):
            a=x.copy();b=x.copy();a[idx]+=h;b[idx]-=h
            self.assertAlmostEqual((objective(a,p)-objective(b,p))/(2*h),dx[idx],places=7)
        self.assertEqual(sum(v.size for v in p.values()),29)

    def test_real_update_and_raw_scale_error(self):
        d=m.demo();self.assertLess(d['supervised_loss_after'],d['supervised_loss_before'])
        self.assertLess(d['photometric_loss_after_depth_update'],d['photometric_loss_before'])
        self.assertEqual(d['raw_twice_depth']['AbsRel'],1)
        self.assertEqual(d['aligned_twice_depth']['AbsRel'],0)

    def test_depth_metrics_threshold_units_and_masks(self):
        r=m.depth_metrics([1.25,2],[1,2]);self.assertEqual(r['delta1'],.5)
        self.assertAlmostEqual(r['AbsRel'],.125);self.assertAlmostEqual(r['RMSE'],np.sqrt(.25**2/2))
        doubled=m.depth_metrics([2.5,4],[2,4]);self.assertEqual(doubled['AbsRel'],r['AbsRel']);self.assertAlmostEqual(doubled['RMSE'],2*r['RMSE'])
        self.assertEqual(m.depth_metrics([1,np.nan],[1,0],[1,0])['delta1'],1)

    def test_median_ratio_is_not_median_of_ratios(self):
        p=np.array([1.,1.,100.]);y=np.array([1.,10.,10.]);aligned,scale=m.median_scale(p,y)
        self.assertEqual(scale,10);self.assertEqual(np.median(y/p),1)
        self.assertGreater(m.depth_metrics(aligned,y)['AbsRel'],0)

    def test_affine_alignment_matches_lstsq_in_stated_domain(self):
        p=np.array([1.,2.,4.,8.]);y=np.array([3.,6.,7.,17.]);aligned,s,b=m.affine_alignment(p,y)
        expected=np.linalg.lstsq(np.c_[p,np.ones(4)],y,rcond=None)[0]
        np.testing.assert_allclose([s,b],expected)
        np.testing.assert_allclose(aligned,np.c_[p,np.ones(4)]@expected)
        inv=2*p+1;depth=1/inv
        self.assertGreater(np.max(np.abs(depth-1/(2*p))),.05)

    def test_degenerate_affine_fit(self):
        with self.assertRaises(ValueError):m.affine_alignment([1,1,1],[1,2,3])

    def test_invalid_domains(self):
        cases=[(m.intrinsics,([[0,0,0],[0,1,0],[0,0,1]],)),(m.backproject,([[1,1]],[-1],np.eye(3))),
               (m.project,([[0,0,-1]],np.eye(3))),(m.log_depth_loss,([0],[0])),
               (m.log_depth_loss,([0],[1],[False])),(m.log_depth_loss,([0],[1],None,2)),
               (m.depth_metrics,([0],[1])),(m.median_scale,([],[])),(m.forward,(np.zeros((1,1,3)),m.initialize()))]
        for f,args in cases:
            with self.assertRaises(ValueError):f(*args)

if __name__=='__main__':unittest.main()

class DepthDraftChecks(unittest.TestCase):
    def test_bilingual_structure_and_equations(self):
        en,zh=read('en'),read('zh')
        anchors=['intuition','theory','implementation','limitations','exercises','research']
        for text in [en,zh]:self.assertEqual(re.findall(r'<h2 id="([^"]+)">',text),anchors)
        equations=lambda t:re.findall(r'^\$\$\n(.*?)\n\$\$$',t,re.S|re.M)
        self.assertEqual(len(equations(en)),12);self.assertEqual(equations(en),equations(zh))
        self.assertEqual(header(en)['sources'],header(zh)['sources'])
        for text in [en,zh]:self.assertEqual(header(text)['review'],'checked');self.assertNotIn('@@',text)

    def test_complete_code_and_displayed_output_are_real(self):
        en,zh=read('en'),read('zh');program=code(en)
        self.assertEqual(program,code(zh));self.assertEqual(program,(PREP/'depth.py').read_text().rstrip())
        api=types.ModuleType('depth_draft_check');exec(compile(program,'depth-draft','exec'),api.__dict__)
        actual=api.demo();saved=json.loads((PREP/'depth-output.json').read_text())
        check_values(self,actual,saved)
        for text in [en,zh]:check_values(self,json.loads(re.search(r'```json\n(.*?)\n```',text,re.S).group(1)),actual)
        self.assertEqual(actual['network_parameters'],29)
        self.assertLess(actual['supervised_loss_after'],actual['supervised_loss_before'])
        self.assertEqual(actual['auto_mask'],[True,False])

    def test_reference_registry_and_topic_links(self):
        metadata=json.loads((DRAFTS/'metadata.json').read_text())['depth-estimation']
        sources={s['id']:s for s in metadata['sources']};self.assertEqual(len(sources),14)
        known={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(metadata['prerequisites']+metadata['related'])<=known)
        self.assertNotIn('depth-estimation',metadata['prerequisites'])
        for locale in ['en','zh']:
            text=read(locale);refs=dict(re.findall(r'^\[([^\]]+)\]: (https?://\S+)$',text,re.M))
            self.assertEqual(set(header(text)['sources']),set(sources))
            self.assertEqual({'depth-'+k:v for k,v in refs.items()},{k:s['url'] for k,s in sources.items()})
            uses=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',text));self.assertEqual(uses,set(refs))

    def test_explained_exercises_and_computed_answers(self):
        for locale,label in [('en','Answer:'),('zh','答案：')]:
            section=read(locale).split('<h2 id="exercises">',1)[1].split('<h2 id="research">',1)[0]
            self.assertEqual(re.findall(r'^(\d)\. ',section,re.M),['1','2','3','4'])
            self.assertEqual(section.count(f'<strong>{label}</strong>'),4)
        api=types.ModuleType('depth_answers');exec(code(read('en')),api.__dict__)
        self.assertAlmostEqual(math.sqrt(sum(x*x for x in [1,0,2])),math.sqrt(5))
        self.assertAlmostEqual(api.log_depth_loss([0,1],[1,1],lam=.5)[0],.375)
        self.assertAlmostEqual(api.log_depth_loss([3,4],[1,1],lam=.5)[0],6.375)
        metrics=api.depth_metrics([2,4],[1,2]);self.assertEqual(metrics['AbsRel'],1);self.assertEqual(metrics['delta1'],0)

    def test_events_match_inspected_submission_histories(self):
        metadata=json.loads((DRAFTS/'metadata.json').read_text())['depth-estimation'];e=json.loads((ROOT/'editorial/pending-010/source-evidence-010s.json').read_text())
        history={r['url']:r['firstSubmitted'] for r in e['histories']};sources={s['id']:s for s in metadata['sources']}
        self.assertEqual(len(metadata['timeline']),5)
        for event in metadata['timeline']:
            self.assertEqual(event[9],history[sources[event[7][0]]['url']]);self.assertEqual(event[0],int(event[9][:4]))
            self.assertEqual(event[6],['depth-estimation'])
            for locale in ['en','zh']:self.assertIn(event[9],read(locale))

class DepthFigureChecks(unittest.TestCase):
    def test_program_data_and_accessible_bilingual_figure_links(self):
        for topic,stem in [('depth-estimation', 'depth')]:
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
