import importlib.util
import io
import json
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location('projects', Path(__file__).parents[1]/'projects/aiwiki_projects.py')
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class ProjectTests(unittest.TestCase):
    def test_all_projects_are_deterministic(self):
        for name, run in p.PROJECTS.items():
            with self.subTest(project=name):
                self.assertEqual(run(42), run(42))

    def test_tabular_baseline(self):
        result = p.tabular(42)
        self.assertGreater(result['test_accuracy'], result['majority_baseline'] + .2)

    def test_images(self):
        self.assertGreater(p.image_classification(42)['test_accuracy'], .9)

    def test_text(self):
        self.assertEqual(p.text_classification(42)['test_accuracy'], 1)

    def test_temporal_baseline(self):
        r = p.time_series(42)
        self.assertLess(r['seasonal_naive_mse'], r['last_value_mse'])

    def test_recommendation(self):
        r = p.recommendation(42)
        self.assertLess(r['test_rmse'], r['global_mean_rmse'])

    def test_retrieval(self):
        self.assertEqual(p.retrieval(42)['recall_at_1'], 1)

    def test_language_model(self):
        r = p.small_language_model(42)
        self.assertLess(r['test_perplexity'], r['uniform_perplexity'])

    def test_generative_fit(self):
        r = p.generative(42)
        self.assertAlmostEqual(r['fitted_mean'], 2, delta=.1)
        self.assertAlmostEqual(r['fitted_std'], .7, delta=.1)

    def test_q_learning(self):
        r = p.reinforcement_learning(42)
        self.assertTrue(r['goal_reached'])
        self.assertEqual(r['greedy_steps'], r['optimal_steps'])

    def test_causal_adjustment(self):
        r = p.causal(42)
        self.assertAlmostEqual(r['adjusted_effect'], 2, delta=.1)
        self.assertGreater(r['unadjusted_difference'], 4)

    def test_service_validation(self):
        self.assertEqual(p.model_service(42)['http_status'], '200 OK')
        for payload in [b'bad json', b'{"features":[true,0]}', b'{"features":[1]}', b'{"features":[1e999,0]}']:
            status = []
            p.prediction_app({'PATH_INFO': '/predict', 'REQUEST_METHOD': 'POST',
                              'CONTENT_LENGTH': str(len(payload)), 'wsgi.input': io.BytesIO(payload)},
                             lambda s, h: status.append(s))
            self.assertEqual(status[0], '400 Bad Request')

    def test_ablation(self):
        self.assertGreater(p.reproduction(42)['difference'], .15)


if __name__ == '__main__':
    unittest.main()
