"""Formal checks execute the production Gaussian splatting article, not a preflight import."""
from pathlib import Path
import hashlib,json,math,re,types,unittest
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'editorial/pending-010/gaussian-splatting'
PREP=ROOT/'editorial/pending-010/preflight-010v'
EXPECTED_REVIEW='checked'
def read(locale):return (ROOT/f'src/content/articles/{locale}/gaussian-splatting.mdx').read_text()
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)+'\n'
def front(text):return json.loads(re.match(r'^---\n(.*?)\n---',text,re.S).group(1))
m=types.ModuleType('gaussian_article')
exec(compile(program(read('en')),'gaussian-article','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal


def difference(function,parameter,step=1e-6):
    result=np.empty_like(parameter)
    for index in np.ndindex(parameter.shape):
        saved=parameter[index].copy()
        try:
            parameter[index]=saved+step;hi=function();parameter[index]=saved-step;lo=function()
            result[index]=(hi-lo)/(2*step)
        finally:parameter[index]=saved
    return result


class GaussianChecks(unittest.TestCase):
    def test_rotation_is_proper_and_sign_scale_invariant(self):
        q=np.array([.9,.2,-.3,.1]);r,_=m.rotation(q)
        assert_allclose(r@r.T,np.eye(3),atol=1e-15);self.assertAlmostEqual(np.linalg.det(r),1)
        assert_allclose(m.rotation(-q)[0],r,atol=1e-15);assert_allclose(m.rotation(4*q)[0],r,atol=1e-15)
        r,_=m.rotation(np.array([np.sqrt(.5),0,0,np.sqrt(.5)]));assert_allclose(r@[1.,0,0],[0,1,0],atol=1e-15)

    def test_rotation_vjp_all_four_raw_coordinates(self):
        q=np.array([.9,.2,-.3,.1]);g=np.arange(9).reshape(3,3)/10;r,cache=m.rotation(q)
        actual=m.rotation_vjp(g,cache);numerical=difference(lambda:float(np.sum(m.rotation(q)[0]*g)),q)
        assert_allclose(actual,numerical,atol=1e-9,rtol=1e-6);self.assertAlmostEqual(actual@q,0,places=12)

    def test_anisotropic_covariance_eigenvalues_and_all_seven_derivatives(self):
        logs=np.log([.2,.4,.3]);q=np.array([1.,.3,-.2,.1]);g=np.array([[.2,.3,-.1],[.5,-.3,.7],[.4,.1,.6]])
        cov,cache=m.covariance(logs,q);assert_allclose(np.linalg.eigvalsh(cov),[.04,.09,.16],atol=1e-14)
        dl,dq=m.covariance_vjp(g,cache);f=lambda:float(np.sum(m.covariance(logs,q)[0]*g))
        assert_allclose(dl,difference(f,logs),atol=1e-9);assert_allclose(dq,difference(f,q),atol=1e-9)

    def test_isotropic_covariance_has_no_rotation_gradient(self):
        q=np.array([1.,.3,-.2,.1]);cov,cache=m.covariance(np.log([.3]*3),q)
        assert_allclose(cov,np.eye(3)*.09,atol=1e-15)
        _,dq=m.covariance_vjp(np.arange(9).reshape(3,3),cache);assert_allclose(dq,0,atol=1e-14)

    def test_camera_projection_of_origin_and_world_frame(self):
        for angle in [0.,1.2,3.4]:
            cam=m.camera(angle,size=8);uv,screen,z,_=m.project(np.zeros(3),np.eye(3)*.04,cam)
            assert_allclose(uv,[3.5,3.5],atol=1e-14);self.assertGreater(z,0)
            self.assertAlmostEqual(np.linalg.det(cam['rotation']),1)
            self.assertTrue((np.linalg.eigvalsh(screen)>.3).all())

    def test_projection_derivatives_include_jacobian_change_with_mean(self):
        cam=m.camera(.37);mean=np.array([.2,-.1,.15]);cov=np.array([[.1,.01,.02],[.01,.07,-.01],[.02,-.01,.12]])
        du=np.array([.3,-.2]);gs=np.array([[.2,.13],[.13,-.3]]);_,_,_,cache=m.project(mean,cov,cam)
        dm,dc=m.project_vjp(du,gs,cache)
        def f():
            uv,screen,_,_=m.project(mean,cov,cam);return float(uv@du+np.sum(screen*gs))
        assert_allclose(dm,difference(f,mean),atol=2e-9,rtol=1e-6)
        for i in range(3):
            for j in range(i,3):
                step=np.zeros((3,3));step[i,j]=1
                if i!=j:step[j,i]=1
                old=cov.copy();cov[:]=old+step*1e-6;hi=f();cov[:]=old-step*1e-6;lo=f();cov[:]=old
                self.assertAlmostEqual((hi-lo)/2e-6,np.sum(dc*step),places=7)
        naive=cam['rotation'].T@cache[3].T@du
        self.assertGreater(np.linalg.norm(dm-naive),.01)

    def test_projection_covariance_matches_small_cloud_linearization(self):
        cam=m.camera(.2);mean=np.array([.1,-.1,0]);cov=np.eye(3)*1e-8;uv,screen,z,cache=m.project(mean,cov,cam)
        rng=np.random.default_rng(9);points=mean+rng.normal(size=(20000,3))*1e-4
        q=(points-cam['center'])@cam['rotation'].T;pixels=q[:,:2]/q[:,2,None]*cam['focal']+cam['principal']
        empirical=np.cov(pixels.T,bias=True)
        assert_allclose(empirical,screen-.3*np.eye(2),atol=3e-9,rtol=.03)

    def test_degree_one_basis_direction_sign_and_color_gradients(self):
        coeff=np.random.default_rng(2).normal(size=(4,3));mean=np.array([.2,.1,.4]);center=np.array([1.,.3,2.]);g=np.array([.3,-.2,.8])
        rgb,cache=m.color(mean,coeff,center);dm,ds=m.color_vjp(g,cache)
        f=lambda:float(m.color(mean,coeff,center)[0]@g)
        assert_allclose(dm,difference(f,mean),atol=1e-9);assert_allclose(ds,difference(f,coeff),atol=1e-9)
        _,along=m.color(np.array([1.,0,0]),coeff,np.zeros(3))
        assert_allclose(along[0],[1/np.sqrt(4*np.pi),0,0,-np.sqrt(3/(4*np.pi))],atol=1e-15)

    def test_full_render_all_69_parameter_derivatives_and_background(self):
        p=m.initialize(True);cam=m.camera(.39,size=4);background=np.array([.8,.7,.9]);u=np.random.default_rng(6).normal(size=(16,3))
        prediction,cache=m.render(p,cam,background);grad,dbg=m.render_vjp(u,cache)
        self.assertEqual(sum(v.size for v in p.values()),69)
        f=lambda:float(np.sum(m.render(p,cam,background)[0]*u))
        for key in p:assert_allclose(grad[key],difference(f,p[key]),atol=2e-8,rtol=3e-5,err_msg=key)
        assert_allclose(dbg,difference(f,background),atol=2e-8,rtol=1e-6)

    def test_69_parameters_through_multiview_mse(self):
        p=m.initialize(True);cameras=[m.camera(.4,size=3),m.camera(2.,size=3)]
        targets=[np.full((9,3),.6),np.full((9,3),.4)];loss,gradient=m.scene_loss(p,cameras,targets)
        for key in p:assert_allclose(gradient[key],difference(lambda:m.scene_loss(p,cameras,targets)[0],p[key]),atol=2e-9,rtol=5e-5,err_msg=key)

    def test_empty_scene_returns_background_and_background_gradient(self):
        p=m.prune(m.initialize(),np.zeros(3,dtype=bool));bg=np.array([.2,.4,.8]);pred,cache=m.render(p,m.camera(0,size=3),bg)
        assert_array_equal(pred,np.broadcast_to(bg,(9,3)));g,dbg=m.render_vjp(np.ones((9,3)),cache)
        assert_array_equal(dbg,[9,9,9]);self.assertTrue(all(a.size==0 for a in g.values()))

    def test_opaque_cap_has_exact_zero_geometry_and_opacity_gradient(self):
        p=m.prune(m.initialize(True),np.array([True,False,False]));cam=m.camera(0,size=3)
        p['mean'][:]=0;p['opacity'][:]=20;p['sh'][:,1:]=0
        pred,cache=m.render(p,cam);self.assertEqual(cache[1][0][2][4],.99)
        u=np.zeros((9,3));u[4]=[.4,-.3,.2];g,_=m.render_vjp(u,cache)
        for key in ['mean','log_scale','quaternion','opacity']:assert_allclose(g[key],0,atol=1e-15)
        self.assertGreater(np.linalg.norm(g['sh']),0)
        f=lambda:float(np.sum(m.render(p,cam)[0]*u))
        assert_allclose(g['opacity'],difference(f,p['opacity']),atol=1e-9)

    def test_reordering_rows_preserves_render_when_depths_are_distinct(self):
        p=m.initialize(True);cam=m.camera(.4);a=m.render(p,cam)[0]
        perm=np.array([2,0,1]);b=m.render({k:v[perm] for k,v in p.items()},cam)[0];assert_allclose(a,b,atol=1e-15)

    def test_depth_ties_are_stable_order_dependent(self):
        p=m.prune(m.initialize(True),np.array([True,True,False]));p['mean'][:]=0;p['log_scale'][:]=np.log(.3);p['quaternion'][:]=[1,0,0,0]
        cam=m.camera(0,size=3);a=m.render(p,cam)[0];b=m.render({k:v[::-1].copy() for k,v in p.items()},cam)[0]
        self.assertGreater(np.linalg.norm(a[4]-b[4]),.1)

    def test_clone_changes_opacity_instead_of_conserving_image(self):
        p=m.prune(m.initialize(True),np.array([True,False,False]));cam=m.camera(0,size=3);p['mean'][:]=0;p['sh'][:,1:]=0
        a,ca=m.render(p,cam);copy=m.clone(p,0);b,cb=m.render(copy,cam)
        alpha=ca[1][0][2][4];self.assertAlmostEqual(cb[4][4],(1-alpha)**2)
        self.assertGreater(np.linalg.norm(a-b),.01)
        for key in p:assert_array_equal(copy[key][0],copy[key][1])
        copy['mean'][0,0]+=1;self.assertEqual(p['mean'][0,0],0)

    def test_split_removes_parent_and_is_not_volume_preserving(self):
        p=m.initialize(True);before={k:v.copy() for k,v in p.items()};out=m.split(p,1)
        self.assertEqual(m.validate(out),4)
        parent=np.exp(p['log_scale'][1]).prod();children=np.exp(out['log_scale'][-2:]).prod(axis=1).sum()
        self.assertAlmostEqual(children/parent,2/1.6**3)
        self.assertLess(children/parent,.5)
        for key in p:
            assert_array_equal(p[key],before[key]);assert_array_equal(out[key],m.split(p,1)[key])
        assert_array_equal(out['opacity'][-2:],np.repeat(p['opacity'][1],2))

    def test_training_reduces_error_on_distinct_camera_views(self):
        result=m.demo();self.assertEqual(result['parameters'],69)
        self.assertLess(result['final_train_mse'],result['initial_train_mse']/20)
        self.assertLess(result['heldout_mse'],result['training_mean_baseline_mse']/20)
        self.assertAlmostEqual(result['heldout_psnr'],-10*np.log10(result['heldout_mse']))
        centers=[m.camera(a)['center'] for a in [0.,1.6,3.3,4.9]]
        self.assertFalse(any(np.allclose(m.camera(a)['center'],c) for a in [.8,4.1] for c in centers))

    def test_invalid_inputs_fail_explicitly(self):
        p=m.initialize();cam=m.camera(0)
        for q in [np.zeros(4),np.array([np.nan,0,0,1])]:
            with self.assertRaises(ValueError):m.rotation(q)
        with self.assertRaises(ValueError):m.project(cam['center'],np.eye(3),cam)
        with self.assertRaises(ValueError):m.project(np.zeros(3),np.diag([1.,1,-1]),cam)
        with self.assertRaises(ValueError):m.project(np.zeros(3),np.eye(3),cam,blur=0)
        for size in [True,1,3.5]:
            with self.assertRaises(ValueError):m.camera(0,size)
        with self.assertRaises(ValueError):m.render(p,{**cam,'size':False})
        with self.assertRaises(ValueError):m.prune(p,[1,0,0])
        with self.assertRaises(ValueError):m.clone(p,-1)
        with self.assertRaises(ValueError):m.split(p,True)
        with self.assertRaises(ValueError):m.scene_loss(p,[],[])
        with self.assertRaises(ValueError):m.scene_loss(p,[cam],[])
        with self.assertRaises(ValueError):m.scene_loss(p,[cam],[np.zeros((1,3))])
        with self.assertRaises(ValueError):m.validate({k:v.tolist() for k,v in p.items()})



class GaussianPublicationChecks(unittest.TestCase):
    def test_bilingual_full_program_and_real_output(self):
        code=program(read('en'));self.assertEqual(code,program(read('zh')))
        self.assertEqual(code,(PREP/'gaussians.py').read_text())
        expected=json.loads((PREP/'gaussians-output.json').read_text())
        for locale in ['en','zh']:
            shown=json.loads(re.search(r'```json\n(.*?)```',read(locale),re.S)[1])
            self.assertEqual(shown,expected)
        equivalent(self,m.demo(),expected)

    def test_fourteen_equations_six_anchors_and_explained_answers(self):
        equations=[re.findall(r'\$\$\n(.*?)\n\$\$',read(l),re.S) for l in ['en','zh']]
        self.assertEqual(len(equations[0]),14);self.assertEqual(*equations)
        for locale,label in [('en','Answer:'),('zh','答案：')]:
            text=read(locale)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',text),['intuition','theory','implementation','limitations','exercises','research'])
            self.assertEqual(text.count(f'<strong>{label}</strong>'),4)

    def test_metadata_and_production_guidance_are_consistent(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())['gaussian-splatting']
        guide=json.loads((ROOT/'src/data/topic-guides.json').read_text())['gaussian-splatting']
        aliases=json.loads((ROOT/'src/data/aliases.json').read_text())['gaussian-splatting']
        self.assertEqual(aliases,meta['aliases']);self.assertEqual(guide['objectives'],meta['objectives'])
        ids=[s['id'] for s in meta['sources']];self.assertEqual(len(ids),9);self.assertEqual(guide['sources'],ids)
        for locale in ['en','zh']:
            data=front(read(locale));self.assertEqual(data['sources'],ids)
            self.assertEqual(data['review'],EXPECTED_REVIEW);self.assertEqual(data['locale'],locale)
        catalogue={x.split('|')[0] for x in (ROOT/'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(meta['prerequisites']+meta['related']).issubset(catalogue))

    def test_reference_definitions_are_used_and_versioned(self):
        for locale in ['en','zh']:
            text=re.sub(r'```.*?```','',read(locale),flags=re.S)
            defined=dict(re.findall(r'^\[([^\]]+)\]: (https://\S+)',text,re.M))
            used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',text));self.assertEqual(set(defined),used);self.assertEqual(len(used),9)
            self.assertEqual(defined['paper'],'https://arxiv.org/pdf/2308.04079v1')
            for key in ['model','rotation','sh','renderer','license']:self.assertIn('54c035f7834b564019656c3e3fcc3646292f727d',defined[key])
            for key in ['forward','backward']:self.assertIn('9c5c2028f6fbee2be239bc4c9421ff894fe4fbe0',defined[key])

    def test_first_submission_date_and_scope(self):
        event=json.loads((FOLDER/'metadata.json').read_text())['gaussian-splatting']['timeline'][0]
        self.assertEqual(event[0],2023);self.assertEqual(event[1],'gaussian-splatting-first-submission')
        self.assertEqual(event[-1],'2023-08-08');self.assertEqual(event[7],['gs-history'])
        for locale in ['en','zh']:self.assertIn('06:37:06 UTC',read(locale))

    def test_figures_show_actual_predictions_losses_and_projected_ellipses(self):
        saved=json.loads((ROOT/'public/examples/vision/gaussian-splatting/data.json').read_text())
        fields,cameras,targets,history=m.train();cam=m.camera(.8)
        expected=m.render(m.initialize(True),cam)[0];prediction=m.render(fields,cam)[0]
        equivalent(self,saved['target'],expected.tolist());equivalent(self,saved['prediction'],prediction.tolist())
        equivalent(self,saved['training_loss'],history);equivalent(self,saved['kernel_integral_ratios'],[1.,2.,2/1.6**3])
        for i,ellipse in enumerate(saved['projected_ellipses']):
            cov,_=m.covariance(fields['log_scale'][i],fields['quaternion'][i]);uv,screen,_,_=m.project(fields['mean'][i],cov,cam)
            equivalent(self,ellipse['center'],uv.tolist());equivalent(self,ellipse['screen_covariance'],screen.tolist())
            delta=np.array(ellipse['points'])-uv;radius=np.sum(delta*np.linalg.solve(screen,delta.T).T,axis=1)
            assert_allclose(radius,1,atol=1e-12)

    def test_svg_assets_have_responsive_links_and_accessible_identity(self):
        for locale in ['en','zh']:
            text=read(locale)
            for suffix in ['', '-mobile']:
                path=f'/examples/vision/gaussian-splatting/{locale}{suffix}.svg';self.assertIn(path,text)
                svg=ET.parse(ROOT/'public'/path.lstrip('/')).getroot();ns={'s':'http://www.w3.org/2000/svg'}
                self.assertEqual(svg.attrib['role'],'img');self.assertIsNotNone(svg.find('s:title',ns));self.assertIsNotNone(svg.find('s:desc',ns))
                self.assertGreater(len(svg.findall('s:rect',ns)),128)

    def test_world_scale_and_coincident_clone_exercises(self):
        p=m.initialize(True);cam=m.camera(.3);original=m.render(p,cam)[0]
        scaled={k:v.copy() for k,v in p.items()};scaled['mean']*=3.2;scaled['log_scale']+=np.log(3.2)
        assert_allclose(m.render(scaled,{**cam,'center':cam['center']*3.2})[0],original,atol=1e-14)
        self.assertEqual(sum(v.size for v in p.values()),69)
        one=m.prune(p,np.array([True,False,False]));one['mean'][:]=0;one['opacity'][:]=0
        _,cache=m.render(m.clone(one,0),m.camera(0,size=3));self.assertAlmostEqual(1-cache[4][4],.75)

    def test_frozen_originals_and_final_review_bindings(self):
        if EXPECTED_REVIEW=='written':self.skipTest('Final freeze and technical review not yet recorded')
        hashes=json.loads((FOLDER/'sha256.json').read_text());self.assertEqual(len(hashes),6)
        for name,digest in hashes.items():self.assertEqual(hashlib.sha256((FOLDER/name).read_bytes()).hexdigest(),digest,name)
        review=json.loads((ROOT/'src/data/reviews.json').read_text())['gaussian-splatting'];self.assertEqual(review['kind'],'ai-technical-check')
        for locale in ['en','zh']:
            self.assertEqual(review['files'][locale],hashlib.sha256(read(locale).encode()).hexdigest())
        self.assertEqual({x['source'] for x in review['sourceChecks']},set(front(read('en'))['sources']))
        self.assertEqual(len(review['dependencies']),5)
        for path,digest in review['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)

if __name__=='__main__':unittest.main()
