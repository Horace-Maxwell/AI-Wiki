"""Guard field-specific output comparisons without relaxing algorithm tests."""
from pathlib import Path
import copy
import json
import unittest
import test_structure_from_motion_ml_articles as sfm
import test_super_resolution_ml_articles as sr

ROOT = Path(__file__).resolve().parents[1]


class NumericalOutputContractChecks(unittest.TestCase):
    def sfm_record(self):
        return json.loads((ROOT / 'editorial/pending-010/preflight-010t/sfm-output.json').read_text())

    def sr_record(self):
        return json.loads((ROOT / 'editorial/pending-010/super-resolution/example.stdout.txt').read_text())

    def test_actual_three_thread_observations_match_sfm_result_contract(self):
        path = ROOT / 'editorial/corrections/010z-vision-numerics/local-thread-observations.json'
        observations = json.loads(path.read_text())['observations']
        counts = set()
        for observation in observations:
            output = observation['results']['structure-from-motion']['output']
            counts.add(output['accepted_bundle_steps'])
            sfm.equivalent_sfm_run(self, output, self.sfm_record())
        self.assertEqual(counts, {15, 16})

    def test_sfm_rejects_count_mismatch_nonmonotone_or_missing_resolved_step(self):
        saved = self.sfm_record()
        changes = []
        bad = copy.deepcopy(saved); bad['accepted_bundle_steps'] -= 1; changes.append(bad)
        bad = copy.deepcopy(saved); bad['bundle_robust_losses'][-1] = bad['bundle_robust_losses'][-2]; changes.append(bad)
        bad = copy.deepcopy(saved); bad['bundle_robust_losses'].pop(4); bad['accepted_bundle_steps'] -= 1; changes.append(bad)
        bad = copy.deepcopy(saved); bad['bundle_observations'] -= 1; changes.append(bad)
        bad = copy.deepcopy(saved); bad['pixel_coordinate_rmse_after'] += 1e-5; changes.append(bad)
        for bad in changes:
            with self.assertRaises(AssertionError):
                sfm.equivalent_sfm_run(self, bad, saved)

    def test_sfm_rejects_tail_drift_and_nonfinite_results(self):
        saved = self.sfm_record()
        for value in (saved['bundle_robust_losses'][-1] - 1e-8, float('nan'), float('inf')):
            bad = copy.deepcopy(saved)
            bad['bundle_robust_losses'][-1] = value
            with self.assertRaises(AssertionError):
                sfm.equivalent_sfm_run(self, bad, saved)

    def test_sr_accepts_the_exact_ci_reported_mean_image_psnr_difference(self):
        saved = self.sr_record(); changed = copy.deepcopy(saved)
        self.assertEqual(saved['learned']['mean_image_psnr'], 43.08310340684193)
        changed['learned']['mean_image_psnr'] = 43.083103406891695
        sr.equivalent_sr_run(self, changed, saved)
        # Only this field comes from the CI failure; the rest is the saved
        # fixture, not a fabricated full Linux run.

    def test_sr_rejects_metric_drift_and_nonfinite_values(self):
        saved = self.sr_record()
        for value in (saved['learned']['mean_image_psnr'] + 1e-7, float('nan'), float('inf')):
            changed = copy.deepcopy(saved); changed['learned']['mean_image_psnr'] = value
            with self.assertRaises(AssertionError):
                sr.equivalent_sr_run(self, changed, saved)

    def test_sr_retains_mse_other_metric_and_structure_checks(self):
        saved = self.sr_record()
        for field in ('mse', 'psnr_from_global_mse'):
            changed = copy.deepcopy(saved); changed['learned'][field] += 1e-7
            with self.assertRaises(AssertionError):
                sr.equivalent_sr_run(self, changed, saved)
        changed = copy.deepcopy(saved); changed['extra'] = 1
        with self.assertRaises(AssertionError):
            sr.equivalent_sr_run(self, changed, saved)


if __name__ == '__main__':
    unittest.main()
