import importlib.util,json,unittest,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('sfm_points_renderer',ROOT/'scripts/render-sfm-points-examples.py')
renderer=importlib.util.module_from_spec(spec);spec.loader.exec_module(renderer)


class FigureChecks(unittest.TestCase):
    def test_recorded_data_agrees_with_both_programs(self):
        for topic in ['point-clouds','structure-from-motion']:
            data=json.loads((ROOT/f'public/examples/vision/{topic}/data.json').read_text())
            renderer.compare(renderer.data_for(topic),data)

    def test_eight_svg_files_match_renderer_and_have_accessible_labels(self):
        for topic in ['point-clouds','structure-from-motion']:
            folder=ROOT/f'public/examples/vision/{topic}';data=json.loads((folder/'data.json').read_text())
            for locale in ['en','zh']:
                draft=(ROOT/f'editorial/pending-010/{topic}/{locale}.mdx').read_text()
                for mobile in [False,True]:
                    name=locale+('-mobile' if mobile else '')+'.svg';svg=(folder/name).read_text()
                    self.assertEqual(svg,renderer.render(topic,data,locale,mobile))
                    root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
                    self.assertTrue(root.find('s:title',ns).text);self.assertTrue(root.find('s:desc',ns).text)
                    self.assertIn('/examples/vision/'+topic+'/'+name,draft)
                    self.assertEqual(int(root.attrib['width']),360 if mobile else 1000)

    def test_scale_and_critical_point_diagrams_have_numeric_conditions(self):
        data=json.loads((ROOT/'public/examples/vision/structure-from-motion/data.json').read_text())
        np.testing.assert_allclose(data['same_pixels_original'],data['same_pixels_scaled'],atol=1e-12)
        self.assertLess(data['scale_projection_max_difference'],1e-12)
        data=json.loads((ROOT/'public/examples/vision/point-clouds/data.json').read_text())
        self.assertEqual(len(data['critical_indices']),9);self.assertEqual(len(data['sphere']),24)
        self.assertGreater(data['duplicate_renormalization_coordinate_change'],.01)
        for locale in ['en','zh']:
            self.assertIn(f"{data['duplicate_renormalization_coordinate_change']:.6f}",(ROOT/f'editorial/pending-010/point-clouds/{locale}.mdx').read_text())
        self.assertEqual(data['demo']['test']['axis_variance_baseline_accuracy'],1)

    def test_json_tuple_normalization_preserves_values(self):
        renderer.compare({'track':[(0,1),(2,3)]},{'track':[[0,1],[2,3]]})
        with self.assertRaises(AssertionError):renderer.compare({'track':[(0,1)]},{'track':[[0,2]]})


if __name__=='__main__':unittest.main()
