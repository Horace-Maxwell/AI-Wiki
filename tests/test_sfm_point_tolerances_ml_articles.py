"""Regression for consistent, narrow comparison of archival floating outputs."""
import unittest
import test_point_clouds_ml_articles as point_checks
import test_structure_from_motion_ml_articles as sfm_checks


class OutputToleranceChecks(unittest.TestCase):
    def test_documented_roundoff_is_accepted_by_both_existing_helpers(self):
        saved={'count':20,'history':[.768965447,{'rmse':6.241101814975324}]}
        ci={'count':20,'history':[.7689654469999999,{'rmse':6.241101814974837}]}
        for module in [point_checks,sfm_checks]:
            with self.subTest(module=module.__name__):module.equivalent(self,saved,ci)

    def test_bad_values_shapes_counts_keys_and_nonfinite_still_fail(self):
        saved={'count':20,'values':[1.,.12]}
        wrong=[{'count':21,'values':[1.,.12]},
               {'count':20,'values':[1.,.1201]},
               {'count':20,'values':[1.]},
               {'count':20,'values':[1.,.12],'extra':0},
               {'count':20,'values':[1.,float('nan')]},
               {'count':20,'values':[1.,float('inf')]}]
        for module in [point_checks,sfm_checks]:
            for value in wrong:
                with self.subTest(module=module.__name__,value=value):
                    with self.assertRaises(AssertionError):module.equivalent(self,saved,value)


if __name__=='__main__':unittest.main()
