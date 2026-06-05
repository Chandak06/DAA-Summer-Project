from __future__ import annotations

import unittest

from engine.confidence import (
    ConfidenceEstimator,
    ConfidenceProfile,
    estimate_confidence_level_from_time,
    estimate_confidence_score,
)


class ConfidenceTests(unittest.TestCase):
    def test_high_confidence_for_fast_correct_answer(self):
        result = estimate_confidence_score(True, 95, False, difficulty="easy")
        self.assertEqual(result["level"], "high")
        self.assertGreaterEqual(result["score"], 70)

    def test_low_confidence_for_slow_wrong_answer(self):
        result = estimate_confidence_score(False, 900, True, difficulty="hard")
        self.assertEqual(result["level"], "low")
        self.assertLess(result["score"], 40)

    def test_time_only_confidence(self):
        self.assertEqual(estimate_confidence_level_from_time(110, 120), "high")
        self.assertEqual(estimate_confidence_level_from_time(250, 120), "medium")
        self.assertEqual(estimate_confidence_level_from_time(350, 120), "low")

    def test_confidence_profile_uses_personalization(self):
        profile = ConfidenceProfile(expected_time_seconds=300, speed_factor=0.8)
        result = profile.estimate(True, 180, False, difficulty="medium")
        self.assertIn(result["level"], {"high", "medium"})
        self.assertGreater(result["expected_time"], 0)

    def test_confidence_estimator_class(self):
        estimator = ConfidenceEstimator(speed_factor=0.9)
        result = estimator.estimate(True, 150, False, difficulty="medium")
        self.assertIn(result["level"], {"high", "medium"})


if __name__ == "__main__":
    unittest.main()
