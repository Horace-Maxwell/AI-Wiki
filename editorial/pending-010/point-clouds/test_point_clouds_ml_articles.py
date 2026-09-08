"""Formal numerical, bilingual, figure and review checks for point-clouds.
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
FOLDER=ROOT/'editorial/pending-010/point-clouds'
EXPECTED_REVIEW='checked'
def read(locale):return (ROOT/f'src/content/articles/{locale}/point-clouds.mdx').read_text()
def program(text):return re.search(r'```python\n(.*?)\n```',text,re.S).group(1)
m=types.ModuleType('points_article')
exec(compile(program(read('en')),'points-article','exec'),m.__dict__)
def equivalent(case,a,b):
    if isinstance(a,dict):
        case.assertEqual(set(a),set(b))
        for key in a:equivalent(case,a[key],b[key])
    elif isinstance(a,(list,tuple)):
        case.assertEqual(len(a),len(b))
        for x,y in zip(a,b):equivalent(case,x,y)
    elif isinstance(a,float):case.assertTrue(math.isclose(a,b,rel_tol=1e-12,abs_tol=1e-12),(a,b))
    else:case.assertEqual(a,b)

"""Independent invariants, counterexamples, derivatives, and toy training checks."""
import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal


def derivative(f,a,h=1e-6):
    result=np.zeros_like(a)
    for index in np.ndindex(a.shape):
        old=a[index];a[index]=old+h;high=f();a[index]=old-h;low=f();a[index]=old
        result[index]=(high-low)/(2*h)
    return result


class PointChecks(unittest.TestCase):
    def test_normalization_and_inverse(self):
        x=np.array([[1.,2,3],[4,2,3],[-2,0,1]])
        y,c,s=m.normalize(x)
        assert_allclose(y*s+c,x);assert_allclose(y.mean(axis=0),0,atol=1e-15)
        self.assertAlmostEqual(np.linalg.norm(y,axis=1).max(),1)
        assert_allclose(m.normalize(3*x+[9,-2,7])[0],y,atol=1e-15)
        with self.assertRaises(ValueError):m.normalize(np.ones((4,3)))

    def test_normalization_is_not_duplicate_invariant(self):
        x=np.array([[0.,0,0],[1,0,0],[0,2,0]])
        self.assertGreater(np.linalg.norm(m.normalize(x)[0]-m.normalize(np.r_[x,x[:1]])[0][:3]),.1)

    def test_voxel_negative_floor_centroid_and_order(self):
        x=np.array([[-.1,0,0],[.1,0,0],[.9,0,0],[1.,0,0]])
        keys,c=m.voxel_centroids(x,1)
        assert_array_equal(keys[:,0],[-1,0,1]);assert_allclose(c[:,0],[-.1,.5,1])
        assert_allclose(m.voxel_centroids(x[::-1],1)[1],c)
        with self.assertRaises(ValueError):m.voxel_centroids(x,0)

    def test_plane_normal_sign_and_rank(self):
        uv=np.array([[-1.,-1],[1,-1],[-1,1],[1,1]])
        x=np.c_[uv,2*uv[:,0]-3*uv[:,1]+4];n,values,gap=m.normal_pca(x)
        expected=np.array([-2,3,1])/np.sqrt(14)
        self.assertAlmostEqual(abs(n@expected),1);self.assertLess(abs(values[0]),1e-12)
        self.assertGreater(gap,0)
        with self.assertRaises(ValueError):m.normal_pca(np.array([[0.,0,0],[1,0,0],[2,0,0]]))

    def test_isotropic_points_do_not_define_stable_normal(self):
        _,_,gap=m.normal_pca(np.r_[np.eye(3),-np.eye(3)])
        self.assertAlmostEqual(gap,0)

    def test_fps_matches_hand_distances(self):
        x=np.array([[0.],[1],[4],[10]])
        assert_array_equal(m.fps(x,4),[0,3,2,1])
        # Distinct array entries even if coordinates coincide: explicit teaching convention.
        assert_array_equal(m.fps(np.zeros((3,1)),3),[0,1,2])
        with self.assertRaises(ValueError):m.fps(x,5)

    def test_fps_start_is_order_dependent(self):
        x=np.array([[0.],[1],[4],[10]])
        self.assertNotEqual(x[m.fps(x,1)][0,0],x[::-1][m.fps(x[::-1],1)][0,0])

    def test_ball_strict_radius_empty_and_cap(self):
        x=np.array([[0.],[1],[2],[3]])
        groups=m.ball_query(x,np.array([[0.],[10.]]),2,3)
        assert_array_equal(groups[0],[0,1]);self.assertEqual(len(groups[1]),0)
        chosen=x[m.ball_query(x,np.array([[0.]]),10,2)[0]]
        reversed_chosen=x[::-1][m.ball_query(x[::-1],np.array([[0.]]),10,2)[0]]
        self.assertFalse(np.array_equal(chosen,reversed_chosen))

    def test_knn_excludes_self_and_handles_ties_by_index(self):
        x=np.array([[0.],[-1],[1],[8]])
        assert_array_equal(m.knn(x,2)[0],[1,2])
        self.assertFalse(np.any(m.knn(x,2)==np.arange(4)[:,None]))
        # Reversing equidistant candidate indices changes which geometric point wins.
        perm=np.array([0,2,1,3]);self.assertEqual(x[perm][m.knn(x[perm],1)[0,0],0],1)
        with self.assertRaises(ValueError):m.knn(x,4)

    def test_max_pool_tie_subgradient_and_duplicates(self):
        g,weights=m.max_pool(np.array([[1.,3],[1,2],[0,3]]))
        assert_array_equal(g,[1,3]);assert_allclose(weights,[[.5,.5],[.5,0],[0,.5]])
        assert_allclose(weights.sum(axis=0),1)

    def test_classification_invariance_segmentation_equivariance(self):
        x=np.random.default_rng(4).normal(size=(9,3));p=m.init_model(4)
        a,b,_=m.predict(x,p);perm=np.array([4,2,0,8,6,7,1,5,3]);aa,bb,_=m.predict(x[perm],p)
        assert_allclose(a,aa,atol=1e-14);assert_allclose(b[perm],bb,atol=1e-14)
        assert_allclose(m.predict(np.r_[x,x[:3]],p)[0],a,atol=1e-14)

    def test_critical_subset_and_outlier_counterexample(self):
        x=np.array([[0.,0,0],[1,0,0],[0,1,0]]);p=m.init_model(4)
        h=np.tanh(x@p['w']+p['b']);critical=np.unique(h.argmax(axis=0))
        assert_allclose(m.predict(x[critical],p)[0],m.predict(x,p)[0])
        # An arbitrary extra point can create a new maximum, unlike a dominated point.
        simple=lambda z:np.tanh(z[:,0]).max()
        self.assertGreater(simple(np.r_[x,[[5.,0,0]]]),simple(x))

    def test_rotation_is_not_guaranteed(self):
        x=np.array([[2.,0,0],[0,.1,0],[0,0,.2]]);p=m.init_model(4)
        rotation=np.array([[0,-1.,0],[1,0,0],[0,0,1]])
        self.assertGreater(np.linalg.norm(m.predict(x,p)[0]-m.predict(x@rotation,p)[0]),.01)

    def test_cross_entropy_reference_large_logits_and_shift(self):
        a=np.array([[1000.,999],[-1000,-999]])
        loss,d=m.cross_entropy(a,np.array([0,1]))
        self.assertAlmostEqual(loss,np.log1p(np.exp(-1)))
        self.assertAlmostEqual(m.cross_entropy(a+555,np.array([0,1]))[0],loss)
        assert_allclose(d.sum(axis=1),0,atol=1e-15)
        with self.assertRaises(ValueError):m.cross_entropy(a,np.array([0.,1.]))

    def test_all_44_parameters_and_21_inputs(self):
        x=np.random.default_rng(8).normal(size=(7,3));p=m.init_model(4)
        parts=np.array([0,1,1,0,1,0,1]);loss,grad,dx=m.loss_grad(x,1,parts,p)
        self.assertEqual(sum(v.size for v in p.values()),44)
        f=lambda:m.loss_grad(x,1,parts,p)[0]
        for key in p:assert_allclose(grad[key],derivative(f,p[key]),rtol=1e-5,atol=2e-9,err_msg=key)
        assert_allclose(dx,derivative(f,x),rtol=1e-5,atol=2e-9)

    def test_classification_only_sparse_input_gradient(self):
        x=np.random.default_rng(8).normal(size=(9,3));p=m.init_model(4)
        _,_,dx=m.loss_grad(x,1,np.zeros(9,dtype=int),p,seg_weight=0)
        critical=np.unique(np.tanh(x@p['w']+p['b']).argmax(axis=0))
        assert_allclose(dx[np.setdiff1d(np.arange(9),critical)],0)

    def test_orthogonality_penalty_derivative_and_reflection(self):
        a=np.array([[1.,.2],[.1,.8]])
        loss,d=m.orthogonal_penalty(a,.3)
        assert_allclose(d,derivative(lambda:m.orthogonal_penalty(a,.3)[0],a),atol=1e-9)
        self.assertGreater(loss,0)
        reflection=np.diag([1.,1.,-1.]);self.assertEqual(m.orthogonal_penalty(reflection)[0],0)
        self.assertEqual(np.linalg.det(reflection),-1)  # O(3) does not imply SO(3).

    def test_edgeconv_scalar_reference(self):
        x=np.array([[0.],[2.],[5.]]);w=np.array([[.2],[.4]]);b=np.array([.1])
        out,_=m.edgeconv(x,w,b,1)
        assert_allclose(out[:,0],np.tanh([.9,-.3,-.1]))

    def test_all_27_edgeconv_derivatives(self):
        rng=np.random.default_rng(18);x=rng.normal(size=(6,2));w=rng.normal(size=(4,3));b=rng.normal(size=3)
        upstream=rng.normal(size=(6,3));neighbors=m.knn(x,2)
        out,cache=m.edgeconv(x,w,b,2,neighbors);dx,dw,db=m.edge_backward(upstream,cache)
        f=lambda:float(np.sum(m.edgeconv(x,w,b,2,neighbors)[0]*upstream))
        for a,d in [(x,dx),(w,dw),(b,db)]:assert_allclose(d,derivative(f,a),rtol=1e-5,atol=2e-9)
        # Same result with graph recomputation here, away from neighbor-distance ties.
        f=lambda:float(np.sum(m.edgeconv(x,w,b,2)[0]*upstream))
        assert_allclose(dx,derivative(f,x),rtol=1e-5,atol=2e-9)

    def test_edgeconv_equivariance_and_translation_caveat(self):
        rng=np.random.default_rng(24);x=rng.normal(size=(8,3));w=rng.normal(size=(6,4));b=np.zeros(4)
        y,_=m.edgeconv(x,w,b,2);perm=rng.permutation(8)
        assert_allclose(m.edgeconv(x[perm],w,b,2)[0],y[perm],atol=1e-14)
        self.assertGreater(np.linalg.norm(m.edgeconv(x+2,w,b,2)[0]-y),.1)
        w[:3]=0;assert_allclose(m.edgeconv(x+2,w,b,2)[0],m.edgeconv(x,w,b,2)[0],atol=1e-14)

    def test_dynamic_graph_really_changes_in_feature_space(self):
        x=np.array([[0.,0],[1,0],[0,2],[2,2]])
        # Strongly weight second axis; nearest point to row zero changes 1 -> 2.
        features=x*np.array([10.,.1])
        self.assertEqual(m.knn(x,1)[0,0],1);self.assertEqual(m.knn(features,1)[0,0],2)

    def test_training_and_separate_object_split(self):
        train=m.dataset(24,17);test=m.dataset(16,29)
        self.assertFalse(any(np.array_equal(a[0],b[0]) for a in train for b in test))
        p,history=m.train(train)
        final=np.mean([m.loss_grad(*item,p)[0] for item in train]);self.assertLess(final,history[0]/3)
        result=m.evaluate(test,p)
        self.assertEqual(result['object_accuracy'],1)
        self.assertEqual(result['axis_variance_baseline_accuracy'],1)
        self.assertGreater(result['part_accuracy'],.85)

    def test_bad_shapes_empty_nonfinite_and_counts(self):
        for x in [[],np.ones(3),[[np.nan]],[[np.inf]]]:
            with self.assertRaises(ValueError):m.cloud(x)
        for n in [True,0,-1,1.2]:
            with self.assertRaises(ValueError):m.fps(np.ones((4,3)),n)
        with self.assertRaises(ValueError):m.ball_query(np.ones((4,3)),np.ones((2,2)),1,2)
        with self.assertRaises(ValueError):m.edgeconv(np.ones((4,3)),np.ones((5,2)),np.ones(2),2)
        with self.assertRaises(ValueError):m.loss_grad(np.ones((4,3)),0,np.zeros(4,dtype=int),m.init_model(),-1)



class PointDraftChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.body={l:read(l) for l in ['en','zh']}
        cls.meta=json.loads((FOLDER/'metadata.json').read_text())['point-clouds']

    def test_bilingual_anchors_formulas_and_full_program(self):
        expected=['intuition','theory','implementation','limitations','exercises','research']
        for lang,s in self.body.items():
            self.assertEqual(re.findall(r'<h2 id="([^"]+)">',s),expected)
            self.assertEqual(re.findall(r'```python\n(.*?)\n```',s,re.S),[(ROOT/'editorial/pending-010/preflight-010t/points.py').read_text().rstrip()])
            self.assertNotIn('INSERT_',s)
            self.assertEqual(s.count('<strong>答案：</strong>' if lang=='zh' else '<strong>Answer:</strong>'),4)
        en=re.findall(r'\$\$(.*?)\$\$',self.body['en'],re.S)
        self.assertGreaterEqual(len(en),14)
        self.assertEqual(en,re.findall(r'\$\$(.*?)\$\$',self.body['zh'],re.S))

    def test_metadata_references_and_catalogue_relations(self):
        catalogue={line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(self.meta['prerequisites']+self.meta['related'])<=catalogue)
        sources=self.meta['sources'];self.assertEqual(len(sources),len({s['id'] for s in sources}))
        self.assertEqual(len(sources),11)
        for lang,s in self.body.items():
            front=json.loads(s.split('---\n')[1]);self.assertEqual(set(front['sources']),{v['id'] for v in sources})
            definitions=dict(re.findall(r'^\[([^\]]+)\]: (\S+)$',s,re.M))
            uses=set(re.findall(r'\[[^\]\n]+\]\[([^\]]+)\]',s))
            self.assertEqual(set(definitions),uses)
            self.assertEqual(set(definitions.values()),{v['url'] for v in sources})

    def test_bilingual_actual_output_and_denominators(self):
        saved=json.loads((PREP/'points-output.json').read_text());actual=m.demo()
        self.assertEqual(saved,actual)
        summary={k:v for k,v in saved.items() if k!='training_losses'}
        for lang,s in self.body.items():
            self.assertEqual(json.loads(re.findall(r'```json\n(.*?)\n```',s,re.S)[0]),summary)
        self.assertEqual(actual['test']['part_accuracy']*16*24,351)
        self.assertEqual(actual['test']['axis_variance_baseline_accuracy'],actual['test']['object_accuracy'])

    def test_objective_and_pooling_example(self):
        _,pool=m.max_pool(np.array([[1.,3],[1,2],[0,3]]))
        np.testing.assert_array_equal(pool*np.array([4.,6]),[[2,3],[2,0],[0,3]])
        self.assertIn('January 24, 2018',self.body['en'])
        self.assertIn('2018 年 1 月 24 日',self.body['zh'])
        self.assertNotIn('January 23, 2018',self.body['en'])




class PointProductionChecks(unittest.TestCase):
    def test_checked_state_and_review_bindings(self):
        for locale in ['zh','en']:
            text=read(locale);front=json.loads(text.split('---',2)[1]);self.assertEqual(front['review'],EXPECTED_REVIEW)
            if EXPECTED_REVIEW=='checked':
                record=json.loads((ROOT/'src/data/reviews.json').read_text())['point-clouds']
                self.assertEqual(record['files'][locale],hashlib.sha256(text.encode()).hexdigest())
                self.assertEqual(record['kind'],'ai-technical-check')
                self.assertEqual({r['source'] for r in record['sourceChecks']},set(front['sources']))
                for path,value in record['dependencies'].items():self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),value)

    def test_figure_data_matches_embedded_program(self):
        data=json.loads((ROOT/'public/examples/vision/point-clouds/data.json').read_text())
        equivalent(self,m.demo(),data['demo'])
        model,_=m.train(m.dataset(24,17));x=m.dataset(16,29)[0][0]
        critical=np.unique(np.argmax(np.tanh(x@model['w']+model['b']),axis=0))
        self.assertEqual(critical.tolist(),data['critical_indices'])
        moved=m.normalize(np.r_[x,x[:1]])[0][:len(x)]
        self.assertAlmostEqual(np.linalg.norm(moved-x),data['duplicate_renormalization_coordinate_change'])

    def test_four_svg_variants_and_article_integration(self):
        for locale in ['zh','en']:
            text=read(locale)
            for mobile in [False,True]:
                name=locale+('-mobile' if mobile else '')+'.svg';path=ROOT/'public/examples/vision/point-clouds'/name
                svg=ET.fromstring(path.read_text());ns={'s':'http://www.w3.org/2000/svg'}
                self.assertTrue(svg.find('s:title',ns).text);self.assertTrue(svg.find('s:desc',ns).text)
                self.assertEqual(int(svg.attrib['width']),360 if mobile else 1000)
                self.assertIn('/examples/vision/point-clouds/'+name,text)
                self.assertGreater(len(svg.findall('.//s:circle',ns)),20)

if __name__=='__main__':unittest.main()
