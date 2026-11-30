import json
from pathlib import Path
import subprocess
import sys
import unittest

class PublishedExamples(unittest.TestCase):
    def test_published_results_are_reproducible(self):
        path = Path(__file__).with_name("reproduce_managed_gain.py")
        self.assertTrue(path.exists(), "missing executable reproduction of both published examples")
        report = json.loads(subprocess.check_output([sys.executable, str(path)], text=True))
        self.assertEqual(report["interaction"]["exact_y"], ["19/124", "23/143", "47/257", "4/19"])
        self.assertAlmostEqual(report["interaction"]["extra_gain"], 0.02003358, places=7)
        self.assertAlmostEqual(report["time"]["switch_at"], 0.26039273, places=6)
        expected = [[.16023,.18212],[1.53532,1.06457],[2.76137,1.43135],[2.95685,1.46466]]
        for found, reference in zip(report["time"]["gains_percent"],expected,strict=True):
            for actual, listed in zip(found,reference,strict=True):
                self.assertAlmostEqual(actual, listed, places=5)

if __name__ == "__main__":
    unittest.main()
