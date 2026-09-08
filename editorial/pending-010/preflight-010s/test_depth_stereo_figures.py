from pathlib import Path
import json
import unittest
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[3]
class DepthStereoFigureChecks(unittest.TestCase):
    def test_program_data_and_accessible_bilingual_figure_links(self):
        for topic,stem in [('depth-estimation','depth'),('stereo-vision','stereo')]:
            folder=ROOT/f'public/examples/vision/{topic}'
            self.assertEqual((folder/'data.json').read_bytes(),(ROOT/f'editorial/pending-010/preflight-010s/{stem}-output.json').read_bytes())
            for locale in ['en','zh']:
                article=(ROOT/f'editorial/pending-010/{topic}/{locale}.mdx').read_text()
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
