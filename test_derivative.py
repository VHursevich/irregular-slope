import unittest
from derivative import slopes


class Measurements(unittest.TestCase):
    def test_parabola(self):
        times = [-2, 0, 0.2, 5, 11]
        for x, g in zip(times, slopes((x, 2 * x * x - x + 3) for x in times)):
            self.assertAlmostEqual(g, 4 * x - 1)

    def test_repeated_time(self):
        self.assertRaises(ValueError, slopes, [(0, 1), (2, 0), (2, 5)])
