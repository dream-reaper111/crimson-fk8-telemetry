import unittest

from vehicle_health import dropouts, evaluate, learn_baseline, measured_points


def row(t, value, key="coolant", quality="MEASURED", age=0):
    return {"vehicle": {"timestamp": t, "fields": {key: value},
            "quality": {key: quality}, "ages": {key: age}}}


class HealthTests(unittest.TestCase):
    def test_persistent_outlier_explained(self):
        rows = [row(t, 250) for t in range(10)]
        result = evaluate(rows, min_duration=5)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["signal"], "coolant")
        self.assertEqual(result[0]["observed"], 250)
        self.assertEqual(result[0]["confidence"], "MEDIUM")
        self.assertIn("not a fault diagnosis", result[0]["recommendation"])

    def test_no_simulated_or_duplicate_measurements(self):
        rows = [row(100.1, 250, age=.1), row(100.2, 250, age=.2)]
        self.assertEqual(len(measured_points(rows, "coolant")), 1)
        self.assertEqual(evaluate([row(t, 300, quality="SIMULATED") for t in range(20)]), [])
        self.assertEqual(learn_baseline([rows]), {})
        self.assertEqual(dropouts([row(1, None, quality="STALE")], ("coolant",))["coolant"], 1)

    def test_baseline_requires_history(self):
        prior = [row(t, 190 + t % 3) for t in range(30)]
        baseline = learn_baseline([prior])
        self.assertEqual(baseline["coolant"]["count"], 30)
        self.assertEqual(evaluate([row(t, 210) for t in range(10)], baseline, min_duration=5)[0]["expected_source"], "historical baseline")
