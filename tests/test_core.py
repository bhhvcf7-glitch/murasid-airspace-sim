"""اختبارات وحدة سريعة (unittest؛ تعمل أيضاً تحت pytest). تغطي الأخطاء التي ظهرت في المراجعة."""
import unittest

import numpy as np

import murasid_sim as ms


class TestSimulator(unittest.TestCase):
    def test_deterministic_by_seed(self):
        a = ms.simulate_run(7, 60, True, ms.Cfg())
        b = ms.simulate_run(7, 60, True, ms.Cfg())
        c = ms.simulate_run(8, 60, True, ms.Cfg())
        self.assertTrue(np.array_equal(a["m"], b["m"]))
        self.assertFalse(np.array_equal(a["m"], c["m"]))

    def test_quality_features_are_pure_function_of_measurements(self):
        """حارس التسريب: المؤشرات تُحسب من القياسات وحدها، لا من الحالة الخفية."""
        run = ms.simulate_run(3, 80, True, ms.Cfg(p_fault=1.0))
        self.assertTrue(np.allclose(run["qf"], ms.signal_quality_features(run["m"])))
        self.assertEqual(run["qf"].shape, (80, ms.S, 6))

    def test_background_run_has_no_target(self):
        run = ms.simulate_run(1, 100, False, ms.Cfg())
        self.assertEqual(int(run["y"].sum()), 0)
        self.assertEqual(run["t_in"], -1)

    def test_split_seed_ranges_do_not_overlap(self):
        def seeds(off, n_t, n_bgs, n_bgl):
            return set(range(off, off + n_t)) | set(range(off + 5000, off + 5000 + n_bgs)) | set(range(off + 9000, off + 9000 + n_bgl))
        train, val = seeds(0, 200, 200, 0), seeds(10_000, 100, 100, 200)
        tests = [seeds(20_000 + 1000 * i, 200, 200, 200) for i in range(4)]
        self.assertFalse(train & val)
        for t in tests:
            self.assertFalse((train | val) & t)


class TestDecisionLogic(unittest.TestCase):
    def test_confirmed_requires_n_consecutive_frames(self):
        s = np.array([0, 1, 1, 0, 1, 1, 1, 1], float)
        out = ms.confirmed(s, 0.5, 3)
        self.assertEqual(out.tolist(), [False, False, False, False, False, False, True, True])

    def test_events_merge_nearby_alerts(self):
        out = np.zeros(60, bool)
        out[5:8] = True
        out[12:15] = True      # ضمن 10 إطارات من الأول → يُدمج
        out[40:43] = True      # بعيد → حدث جديد
        self.assertEqual(ms.events(out, refractory=10), [5, 40])

    def test_far_per_hour_counts_events_per_simulated_hour(self):
        s = np.zeros(3600)
        s[100:110] = 5.0
        self.assertAlmostEqual(ms.far_per_hour([s], 1.0, 3), 1.0)

    def test_detect_stats_latency(self):
        s = np.zeros(50)
        s[20:] = 5.0
        det, lat, frac = ms.detect_stats([s], [dict(t_in=10)], 1.0, 3)
        self.assertEqual(det.tolist(), [1.0])
        self.assertEqual(lat.tolist(), [12.0])      # أول تثبيت عند الإطار 22 → 22-10


class TestStats(unittest.TestCase):
    def test_poisson_ci(self):
        lo, hi = ms.poisson_ci(0, 10.0)
        self.assertEqual(lo, 0.0)
        self.assertGreater(hi, 0.0)
        lo, hi = ms.poisson_ci(20, 10.0)
        self.assertLess(lo, 2.0)
        self.assertGreater(hi, 2.0)

    def test_mcnemar_symmetric_and_identical(self):
        a = np.array([1, 1, 0, 0, 1, 0], float)
        self.assertEqual(ms.mcnemar_exact(a, a), 1.0)
        self.assertEqual(ms.mcnemar_exact(np.r_[np.ones(10), np.zeros(10)], np.r_[np.zeros(10), np.ones(10)]), 1.0)
        self.assertLess(ms.mcnemar_exact(np.ones(30), np.zeros(30)), 1e-6)

    def test_holm_is_monotone_and_bounded(self):
        adj = ms.holm(np.array([0.001, 0.04, 0.03, 0.5]))
        self.assertTrue(np.all(adj >= np.array([0.001, 0.04, 0.03, 0.5])))
        self.assertTrue(np.all(adj <= 1.0))

    def test_froc_summary_envelope(self):
        pts = [(0.1, 0.2), (0.5, 0.5), (1.0, 0.4), (2.0, 0.8)]   # القيمة 0.4 تُرفع إلى 0.5 بالغلاف
        r = ms.froc_summary(pts)
        self.assertAlmostEqual(r["d05"], 0.5)
        self.assertAlmostEqual(r["d1"], 0.5)
        self.assertAlmostEqual(r["d2"], 0.8)

    def test_ece_perfect_and_worst(self):
        y = np.array([0, 0, 1, 1])
        self.assertAlmostEqual(ms.ece(np.array([0.0, 0.0, 0.99, 0.99]), y), 0.005, places=3)
        self.assertGreater(ms.ece(np.array([0.99, 0.99, 0.0, 0.0]), y), 0.9)


class TestFusionFit(unittest.TestCase):
    """يمنع عودة خطأ الفهرسة M[idx, [s]] الذي كان يوقف التدريب."""

    @classmethod
    def setUpClass(cls):
        cfg = ms.Cfg()
        tr = ms.build(0, cfg, 25, 25, 0)
        cls.D = ms.flat(tr["tgt"] + tr["bgs"])

    def test_fit_and_score_shapes(self):
        m = ms.Fusion(qmodel="logit").fit(self.D)
        sc = m.scores(self.D)
        n = len(self.D["Y"])
        for key in ("acoustic", "thermal", "rf", "fixed", "rule", "stacker", "learned", "noq", "oracle"):
            self.assertEqual(sc[key].shape, (n,), key)
            self.assertTrue(np.all(np.isfinite(sc[key])), key)
        q = m.quality(self.D["QF"])
        self.assertTrue(np.all((q >= 0) & (q <= 1)))

    def test_no_amplitude_columns_option(self):
        m = ms.Fusion(qcols=ms.NO_AMP_COLS, qmodel="logit").fit(self.D)
        self.assertEqual(m.quality(self.D["QF"]).shape, (len(self.D["Y"]), ms.S))


if __name__ == "__main__":
    unittest.main()
