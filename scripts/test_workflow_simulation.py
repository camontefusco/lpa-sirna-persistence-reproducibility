"""Known-answer tests for the synthetic evaluation design."""
import math
import unittest
from validate_workflow_simulation import (curves,response,true_average,
    true_downward_crossings,sample,schedules,build,true_status)
from explore_recovery_robustness import average,threshold_result


class SimulationTests(unittest.TestCase):
    def test_linear_truth_against_hand_calculation(self):
        segments=curves()['linear_recovery']
        self.assertAlmostEqual(true_average(segments,15,225),
            (15*(47.5+95)/2+195*(95+36.5)/2)/210)
        self.assertAlmostEqual(true_downward_crossings(segments,50,0,365)[-1],180)

    def test_exponential_truth(self):
        segments=curves()['exponential_90']
        self.assertAlmostEqual(response(segments,120),47.5)
        self.assertAlmostEqual(true_downward_crossings(segments,50,0,365)[-1],
                               30+90*math.log2(95/50))

    def test_missing_followup_not_extrapolated(self):
        segments=curves()['exponential_90']
        for coverage in ('ends_day197','starts_day29'):
            points=sample(segments,schedules()['monthly'],coverage,'exact')
            self.assertIsNone(average(points,15,225))

    def test_sparse_sampling_can_miss_true_peak(self):
        segments=curves()['exponential_90']
        points=sample(segments,schedules()['sparse_60_day'],'complete','exact')
        self.assertEqual(threshold_result(points,90)[0],'not_reached')
        self.assertGreater(response(segments,30),90)

    def test_design_inventory(self):
        thresholds,areas,summary,checks=build()
        self.assertEqual((len(thresholds),len(areas),len(summary)),(432,288,8))
        self.assertEqual(checks['unsupported_windows_withheld'],192)

    def test_continuous_truth_is_not_labelled_interpolated(self):
        self.assertEqual(true_status(curves()['exponential_90'],50,0,365),'crossed')


if __name__ == '__main__':
    unittest.main()
