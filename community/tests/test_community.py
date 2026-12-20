import math
import unittest
from datetime import datetime, timedelta, timezone
from random import Random

from aipp_risk import Risk, forecast, historical_risk


def candles(days=180):
    start = datetime(2024, 1, 1, 23, tzinfo=timezone.utc)
    rng = Random(42)
    return [(start + timedelta(hours=i), 100 * math.exp(rng.gauss(0, 0.02)))
            for i in range(24 * days + 1)]


class RiskTests(unittest.TestCase):
    def test_fractional_tail(self):
        r = historical_risk([-.10, -.08, -.04] + [0.] * 48)
        self.assertEqual(r.var, .04)
        self.assertAlmostEqual(r.es, (.10 + .08 + .55 * .04) / 2.55)

    def test_boundary(self):
        self.assertEqual(historical_risk([-.02, -.01] + [0.] * 18), Risk(.02, .02))
        self.assertEqual(historical_risk([.02]), Risk(-.02, -.02))

    def test_invalid_inputs(self):
        for bad in ([], [None], [math.nan], [math.inf], ["1"], [True]):
            with self.assertRaises(ValueError):
                historical_risk(bad)
        for level in (0, 1, -1, math.nan, 1.5):
            with self.assertRaises(ValueError):
                historical_risk([.1], level)

    def test_native_vs_daily_closes(self):
        rows = candles()
        actual = forecast(rows, confidence=.975)
        prices = [price for _, price in rows[::24]]
        returns = [math.log(b/a) for a, b in zip(prices[22:], prices[23:])]
        expected = historical_risk(returns, confidence=.975)
        self.assertEqual(actual.origin, rows[-1][0] + timedelta(hours=1))
        self.assertEqual(actual.samples, 158)
        self.assertAlmostEqual(actual.historical.var, expected.var)
        self.assertAlmostEqual(actual.historical.es, expected.es)
        self.assertNotEqual(actual.filtered, actual.memory)
        for risk in [actual.memory, actual.filtered, actual.historical]:
            self.assertGreaterEqual(risk.es, risk.var - 1e-12)

    def test_minimum_history(self):
        result = forecast(candles(102))
        self.assertEqual(result.samples, 80)
        self.assertAlmostEqual(result.memory.es, result.filtered.es)
        self.assertEqual(result, forecast(candles(102)))

    def test_bad_candles(self):
        rows = candles(102)
        for bad in [rows[1:], rows[:-1], rows[:-24], rows[:8]+rows[9:],
                    rows + rows[-1:], [(t, 1.) for t, _ in rows],
                    [(t.replace(tzinfo=None), p) for t, p in rows],
                    [(t + timedelta(days=36500), p) for t, p in rows],
                    rows[:-1] + [(rows[-1][0], 0.)]]:
            with self.assertRaises(ValueError):
                forecast(bad)
