import unittest
import numpy as np
from risk_lab import blocks, compare, es95, load


class ScoreTests(unittest.TestCase):
    def test_tail_fraction_and_missing_weeks(self):
        losses = np.r_[10, 8, 4, np.zeros(48), np.nan]
        self.assertAlmostEqual(es95(losses), (18 + .55 * 4) / 2.55)
        with self.assertRaises(ValueError):
            es95([np.nan])

    def test_circular_blocks(self):
        ix = blocks(11, 4, repeats=20)
        self.assertEqual(ix.shape, (20, 11))
        self.assertTrue((np.diff(ix[:, :8].reshape(-1, 4)) % 11 == 1).all())
        np.testing.assert_array_equal(ix, blocks(11, 4, repeats=20))

    def test_daily_bounds(self):
        pairs = [(x, "pattern") for x in ("pool", "recent", "ewma")]
        result = compare(load("volatility"), pairs, 7)
        np.testing.assert_allclose(result.lower, [-.066925, .124756, .056331], atol=1e-6)

    def test_event_weighting(self):
        result = compare(load("tail"), [("empirical_q90", "q90")], 7, "events")
        self.assertAlmostEqual(result.gain.iloc[0], .00221014, places=8)

    def test_weekly_pairing(self):
        d = load("joint")
        self.assertEqual(len(d.dropna()), 85)
        self.assertTrue((d.index.to_series().diff().dropna().dt.days == 7).all())
        self.assertAlmostEqual(1 - d.joint_crps.mean()/d.fixed_crps.mean(), .05679345, places=7)
