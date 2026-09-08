"""Run the numerical suite against code extracted from the bilingual draft."""
from pathlib import Path
import json
import re
import types
import unittest
import numpy as np
import test_image_retrieval as operators

ROOT = Path(__file__).resolve().parents[3]
DRAFT = ROOT/'editorial/pending-010/image-retrieval'


def article(locale):
    return (DRAFT/f'{locale}.mdx').read_text()


def block(text, language):
    return re.findall(r'```'+language+r'\n(.*?)\n```', text, re.S)


api = {'__name__': 'image_retrieval_article_example'}
exec(block(article('en'), 'python')[0], api)
operators.m = types.SimpleNamespace(**api)


class DraftChecks(unittest.TestCase):
    def test_bilingual_contract_and_references(self):
        en, zh = article('en'), article('zh')
        for language in ['python', 'text']:
            self.assertEqual(len(block(en, language)), 1)
            self.assertEqual(block(en, language), block(zh, language))
        for pattern in [r'\$\$(.*?)\$\$', r'^\[([a-z0-9-]+)\]: (https://\S+)$', r'\]\[([a-z0-9-]+)\]']:
            self.assertEqual(re.findall(pattern, en, re.S | re.M), re.findall(pattern, zh, re.S | re.M))
        for text in [en, zh]:
            self.assertEqual(re.findall(r'<h2 id="([a-z0-9-]+)">', text), ['intuition', 'theory', 'implementation', 'limitations', 'exercises', 'research'])
            self.assertEqual(len(re.findall(r'\$\$(.*?)\$\$', text, re.S)), 8)
            exercise = text.split('<h2 id="exercises">')[1].split('<h2 id="research">')[0]
            self.assertEqual(len(re.findall(r'^### ', exercise, re.M)), 4)
            self.assertEqual(exercise.count('<strong>'), 4)
            definitions = dict(re.findall(r'^\[([a-z0-9-]+)\]: (https://\S+)$', text, re.M))
            self.assertEqual(len(definitions), 12)
            prose = re.sub(r'```.*?```', '', text, flags=re.S)
            self.assertTrue(set(re.findall(r'\]\[([a-z0-9-]+)\]', prose)) <= definitions.keys())
            self.assertNotIn('@@', text)

    def test_embedded_result_is_actual_program_output(self):
        recorded = json.loads(block(article('en'), 'text')[0])
        actual = {k:v for k,v in api['demo']().items() if not k.endswith('_pixels')}
        self.assertEqual(recorded.keys(), actual.keys())
        def compare(a,b):
            if isinstance(a,dict):
                self.assertEqual(a.keys(),b.keys())
                for key in a:compare(a[key],b[key])
            elif isinstance(a,list):
                self.assertEqual(len(a),len(b))
                for x,y in zip(a,b):compare(x,y)
            elif a is None or isinstance(a,str):self.assertEqual(a,b)
            else:np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
        compare(recorded,actual)
        standalone = (Path(__file__).parent/'image_retrieval.py').read_text().rstrip()
        self.assertEqual(block(article('en'), 'python')[0], standalone)

    def test_metadata_sources_and_topic_links(self):
        metadata = json.loads((DRAFT/'metadata.json').read_text())['image-retrieval']
        sources = {s['id']: s for s in metadata['sources']}
        self.assertEqual(len(sources), 12)
        catalogue = {line.split('|')[0] for line in (ROOT/'src/data/catalogue.txt').read_text().splitlines() if '|' in line}
        self.assertTrue(set(metadata['prerequisites']+metadata['related']) <= catalogue)
        self.assertEqual({c['source'] for c in metadata['sourceChecks']}, sources.keys())
        for locale in ['en', 'zh']:
            header = json.loads(article(locale).split('---', 2)[1])
            self.assertEqual(set(header['sources']), sources.keys())
            self.assertEqual(header['locale'], locale)
            self.assertEqual(header['review'], 'written')
        self.assertEqual(metadata['quiz']['answer'], 0)


def load_tests(loader, tests, pattern):
    return unittest.TestSuite([
        loader.loadTestsFromTestCase(operators.RetrievalChecks),
        loader.loadTestsFromTestCase(DraftChecks),
    ])


if __name__ == '__main__':
    unittest.main()
