"""Volume-weighted moving average: hand-checked values and agreement with a plain loop."""
import random
import unittest

from backend.vwma import vwma


def loop_vwma(closes, volumes, window):
    out = [None] * len(closes)
    for i in range(window - 1, len(closes)):
        c = closes[i - window + 1:i + 1]
        v = volumes[i - window + 1:i + 1]
        if sum(v) > 0:
            out[i] = sum(x * w for x, w in zip(c, v)) / sum(v)
    return out


class VwmaTests(unittest.TestCase):
    def test_equal_volumes_give_a_simple_average(self):
        self.assertEqual(vwma([1, 2, 3, 4], [1, 1, 1, 1], 2), [None, 1.5, 2.5, 3.5])

    def test_larger_volume_pulls_the_average_towards_its_close(self):
        # (10 * 1 + 20 * 3) / (1 + 3)
        self.assertEqual(vwma([10, 20], [1, 3], 2), [None, 17.5])

    def test_window_longer_than_the_series_gives_no_values(self):
        self.assertEqual(vwma([1, 2], [1, 1], 3), [None, None])

    def test_empty_series(self):
        self.assertEqual(vwma([], [], 2), [])

    def test_zero_volume_in_the_window_gives_none(self):
        # Window 2: the first value covers two zero volumes, the second covers 0 and 2.
        self.assertEqual(vwma([5, 6, 7], [0, 0, 2], 2), [None, None, 7.0])

    def test_matches_a_plain_loop_on_random_data(self):
        rng = random.Random(7)
        closes = [rng.uniform(50, 150) for _ in range(300)]
        volumes = [rng.choice([0, rng.randint(1, 10_000)]) for _ in range(300)]
        for window in (1, 5, 20, 120):
            got = vwma(closes, volumes, window)
            want = loop_vwma(closes, volumes, window)
            self.assertEqual(len(got), len(want))
            for g, w in zip(got, want):
                if w is None:
                    self.assertIsNone(g)
                else:
                    self.assertAlmostEqual(g, w, places=9)


if __name__ == "__main__":
    unittest.main()
