"""Checks the actual unpublished bilingual NeRF manuscripts, not production."""
import json
import math
from pathlib import Path
import re
import types
import unittest

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
DRAFT = HERE.parent / 'nerf'


def manuscript(locale):
    text = (DRAFT / f'{locale}.mdx').read_text()
    front = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    return json.loads(front[1]), text[front.end():]


class NerfDraftChecks(unittest.TestCase):
    def test_actual_bilingual_program_and_displayed_results(self):
        original = (HERE / 'nerf.py').read_text()
        expected = json.loads((HERE / 'nerf-output.json').read_text())
        for locale in ('en', 'zh'):
            _, body = manuscript(locale)
            programs = re.findall(r'```python\n(.*?)```', body, re.S)
            self.assertEqual(programs, [original])
            self.assertEqual(json.loads(re.search(r'```json\n(.*?)```', body, re.S)[1]), expected)
        module = types.ModuleType('article_nerf')
        exec(compile(programs[0], str(DRAFT / 'zh.mdx'), 'exec'), module.__dict__)
        actual = module.demo()
        self.assertEqual(actual.keys(), expected.keys())
        for key, value in actual.items():
            self.assertTrue(math.isclose(value, expected[key], rel_tol=1e-12, abs_tol=1e-12), key)

    def test_math_anchors_sources_and_exercise_coverage(self):
        data = [manuscript(locale) for locale in ('en', 'zh')]
        equations = [re.findall(r'\$\$\n(.*?)\n\$\$', body, re.S) for _, body in data]
        self.assertEqual(equations[0], equations[1])
        self.assertEqual(len(equations[0]), 13)
        for locale, (front, body) in zip(('en', 'zh'), data):
            self.assertEqual(front['locale'], locale)
            self.assertEqual(front['review'], 'written')
            self.assertEqual(re.findall(r'<h2 id="([^"]+)"', body),
                             ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            label = '<strong>Answer:</strong>' if locale == 'en' else '<strong>答案：</strong>'
            self.assertEqual(body.count(label), 4)
            definitions = set(re.findall(r'^\[([^\]]+)\]: https://', body, re.M))
            used = set(re.findall(r'\[[^\]\n]+\]\[([^\]\n]+)\]', body))
            self.assertEqual(definitions, used)
        self.assertEqual(data[0][0]['sources'], data[1][0]['sources'])

    def test_metadata_references_real_topics_and_three_scoped_sources(self):
        meta = json.loads((DRAFT / 'metadata.json').read_text())['nerf']
        ids = {line.split('|')[0] for line in (ROOT / 'src/data/catalogue.txt').read_text().splitlines()}
        self.assertTrue(set(meta['prerequisites'] + meta['related']).issubset(ids))
        self.assertEqual(manuscript('en')[0]['sources'], [s['id'] for s in meta['sources']])
        self.assertEqual(len(meta['sources']), 3)
        for source in meta['sources']:
            self.assertTrue(source['note']['en'] and source['note']['zh'])
        self.assertEqual(meta['quiz']['answer'], 0)

    def test_worked_answers_from_the_manuscript_program(self):
        import numpy as np
        code = re.search(r'```python\n(.*?)```', manuscript('en')[1], re.S)[1]
        module = types.ModuleType('article_answers')
        exec(compile(code, str(DRAFT / 'en.mdx'), 'exec'), module.__dict__)
        color = module.composite([[np.log(2)]], [[[1, 0, 0]]], [[2]], [1, 1, 1])[0]
        np.testing.assert_allclose(color, [[1, .25, .25]], atol=1e-15)
        np.testing.assert_allclose(module.sample_pdf([[0, 1, 3]], [[0, 0]], 4), [[.25, .75, 1.5, 2.5]])
        p = module.initialize()
        o, d = module.camera_rays(.3, 2)
        t = module.stratified(4, 6, .7, 3.8)
        a = module.render(o, d, t, p, .7, 3.8, np.ones(3))[0]
        b = module.render(o, d * 4, t / 4, p, .7 / 4, 3.8 / 4, np.ones(3))[0]
        np.testing.assert_allclose(a, b, atol=1e-14)


if __name__ == '__main__':
    unittest.main()
