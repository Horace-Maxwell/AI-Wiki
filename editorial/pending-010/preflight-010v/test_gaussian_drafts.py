from pathlib import Path
import json,math,re,types,unittest
import numpy as np
from numpy.testing import assert_allclose
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
FOLDER=HERE.parent/'gaussian-splatting'

def read(locale):
    text=(FOLDER/f'{locale}.mdx').read_text();front=re.match(r'^---\n(.*?)\n---\n',text,re.S)
    return json.loads(front[1]),text[front.end():]

def module():
    program=re.search(r'```python\n(.*?)```',read('en')[1],re.S)[1]
    m=types.ModuleType('gaussian_article');exec(compile(program,str(FOLDER/'en.mdx'),'exec'),m.__dict__)
    return m

class GaussianDraftChecks(unittest.TestCase):
    def test_full_bilingual_program_and_actual_output(self):
        code=(HERE/'gaussians.py').read_text();expected=json.loads((HERE/'gaussians-output.json').read_text())
        for locale in ['en','zh']:
            front,body=read(locale);self.assertEqual(re.findall(r'```python\n(.*?)```',body,re.S),[code])
            self.assertEqual(json.loads(re.search(r'```json\n(.*?)```',body,re.S)[1]),expected)
        actual=module().demo();self.assertEqual(actual.keys(),expected.keys())
        for key,value in actual.items():self.assertTrue(math.isclose(value,expected[key],rel_tol=1e-12,abs_tol=1e-12),key)

    def test_fourteen_formulas_six_anchors_and_four_explained_answers(self):
        formulas=[re.findall(r'\$\$\n(.*?)\n\$\$',read(l)[1],re.S) for l in ['en','zh']]
        self.assertEqual(formulas[0],formulas[1]);self.assertEqual(len(formulas[0]),14)
        for locale,label in [('en','Answer:'),('zh','答案：')]:
            _,body=read(locale);self.assertEqual(body.count(f'<strong>{label}</strong>'),4)
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"',body),['intuition','theory','implementation','limitations','exercises','research'])

    def test_nine_scoped_sources_and_existing_topic_relationships(self):
        meta=json.loads((FOLDER/'metadata.json').read_text())['gaussian-splatting'];ids=[s['id'] for s in meta['sources']]
        self.assertEqual(len(set(ids)),9)
        topics={s.split('|')[0] for s in (ROOT/'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(meta['prerequisites']+meta['related']).issubset(topics))
        for locale in ['en','zh']:
            front,body=read(locale);self.assertEqual(front['sources'],ids);self.assertEqual(front['review'],'written')
            prose=re.sub(r'```.*?```','',body,flags=re.S)
            definitions=set(re.findall(r'^\[([^\]]+)\]: https://',prose,re.M));used=set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]',prose))
            self.assertEqual(definitions,used);self.assertEqual(len(used),9)
            for target in re.findall(r'\]\((/[^)]+)\)',body):self.assertTrue(target.split('/')[3] in topics,target)

    def test_world_scale_and_camera_frame_changes_preserve_image(self):
        m=module();p=m.initialize(True);cam=m.camera(.3);original=m.render(p,cam)[0]
        scale=3.2;scaled={k:v.copy() for k,v in p.items()};scaled['mean']*=scale;scaled['log_scale']+=np.log(scale)
        assert_allclose(m.render(scaled,{**cam,'center':cam['center']*scale})[0],original,atol=1e-14)
        rotation,_=m.rotation(np.array([.9,.2,-.1,.3]));translation=np.array([.3,-.8,.2])
        # Transform both geometry and camera. Apply the same rotation to each covariance quaternion.
        # Use direct projection here to avoid inventing a quaternion-composition convention.
        cov,_=m.covariance(p['log_scale'][0],p['quaternion'][0]);uv,s,z,_=m.project(p['mean'][0],cov,cam)
        changed={**cam,'center':rotation@cam['center']+translation,'rotation':cam['rotation']@rotation.T}
        uv2,s2,z2,_=m.project(rotation@p['mean'][0]+translation,rotation@cov@rotation.T,changed)
        assert_allclose(uv2,uv,atol=1e-14);assert_allclose(s2,s,atol=1e-14);self.assertAlmostEqual(z2,z)

if __name__=='__main__':unittest.main()
