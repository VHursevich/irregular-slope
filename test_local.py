import math
import unittest
from io import StringIO

from derivative import slopes
from differentiate import read
from series import estimate


class LocalFits(unittest.TestCase):
    def test_irregular_cubic(self):
        times = [0.01, 0.07, 0.5, 0.9, 1, 1.1, 2, 5, 9]
        values = [(t, t**3 - 3 * t + 7) for t in times]
        for s in estimate(values, window=5, degree=3):
            self.assertAlmostEqual(s.slope, 3 * s.time**2 - 3)
            self.assertAlmostEqual(s.acceleration, 6 * s.time)
            self.assertAlmostEqual(s.smooth, s.reading)

    def test_large_clock_and_offset(self):
        rows = [(1700000000 + t, 1e9 + 2 * t) for t in [0, 0.25, 0.5, 1.5, 2, 5, 20]]
        for result in estimate(rows, degree=1):
            self.assertAlmostEqual(result.slope, 2)
            self.assertIsNone(result.acceleration)

    def test_gap_isolation(self):
        data = [(t, t**2) for t in range(8)] + [(100, -1), (101, 1)]
        rows = list(estimate(data, max_gap=2))
        self.assertAlmostEqual(rows[7].slope, 14)
        self.assertEqual(rows[7].status, "edge")
        self.assertIsNone(rows[-1].slope)
        self.assertEqual(rows[-1].status, "short")

    def test_noisy_track(self):
        data = [(i / 20, (i / 20) ** 2 + 0.02 * math.sin(1.7 * i)) for i in range(75)]
        raw = slopes(data)
        smooth = list(estimate(data, window=11))
        raw_loss = sum((v - 2 * t) ** 2 for (t, _), v in zip(data, raw))
        smooth_loss = sum((row.slope - 2 * row.time) ** 2 for row in smooth)
        self.assertLess(smooth_loss, raw_loss * 0.1)

    def test_outlier(self):
        values = [(t, 2 * t + 3 + (35 if t == 8 else 0)) for t in range(13)]
        ordinary = list(estimate(values, window=13))[6]
        robust = list(estimate(values, window=13, iterations=10))[6]
        self.assertGreater(abs(ordinary.slope - 2), 0.2)
        self.assertLess(abs(robust.slope - 2), 0.001)
        self.assertGreater(robust.downweighted, 0)

    def test_near_singular(self):
        points = [(0, 0), (1e-15, 0), (1, 3)]
        self.assertEqual(next(estimate(points)).status, "singular")

    def test_invalid_input(self):
        for rows in [[(1, 1), (1, 2)], [(1, math.inf)], [(math.nan, 0)]]:
            with self.assertRaises(ValueError):
                list(estimate(rows))
        for text in ["a,a,b\n1,2,3", "a,b\nx,0", "a\n1"]:
            with self.assertRaises(ValueError):
                list(read(StringIO(text), "a", "b"))
