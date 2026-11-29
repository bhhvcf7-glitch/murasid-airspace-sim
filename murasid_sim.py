"""
murasid_sim.py -- محاكي "مرصد": دمج حساسات واعٍ بالموثوقية (محاكاة رصد وسلامة جوية، غير تشغيلية)

الحساسات: 0 صوت، 1 حراري، 2 RF
الأنظمة: acoustic / thermal / rf (منفرد)، fixed (دمج ثابت)، rule (دمج بالجودة)،
         stacker (دمج متعلم)، oracle (مرجع مثالي يعرف الموثوقية الحقيقية)

قواعد المنهج المطبقة:
  1) المحاكي يُخرج إشارات (m, qf) منفصلة عن الحقيقة الخفية (y, rel). مقدّر الجودة لا يرى إلا الإشارات.
  2) التقسيم حسب التشغيلة (seed) لا الإطار: تدريب / تحقق / اختبار ببذور منفصلة.
  3) الـ Stacker يُدرَّب على جودة out-of-fold؛ التحقق للمعايرة والعتبات فقط؛ الاختبار مرة واحدة.
  4) الإنذارات/ساعة من تشغيلات خلفية طويلة بلا أهداف، بعد دمج التنبيهات المتقاربة.
  5) الإحصاء على مستوى التشغيلة: Bootstrap + Wilcoxon مزدوج + تصحيح Holm.

التشغيل:  python murasid_sim.py --out results
"""
import argparse
import os
import numpy as np
from dataclasses import dataclass
from scipy.stats import binomtest, spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

S = 3
SENSORS = ["acoustic", "thermal", "rf"]
# (الاسم المعروض، مفتاح الدرجة، نافذة W، تثبيت N أو None = الافتراضي)
VARIANTS = [
    ("acoustic", "acoustic", None, None), ("thermal", "thermal", None, None), ("rf", "rf", None, None),
    ("fixed", "fixed", None, None), ("rule", "rule", None, None),
    ("learned", "learned", None, None),
    ("abl:no_quality", "noq", None, None),
    ("abl:no_temporal", "learned", 1, 1),
    ("abl:no_dropout", "stacker", None, None),
    ("oracle", "oracle", None, None),
]
MAIN = ["acoustic", "thermal", "rf", "fixed", "rule", "learned", "oracle"]
CALIBRATED = {"stacker", "learned", "noq", "oracle"}


# ----------------------------------------------------------------------------
# 1) المحاكي
# ----------------------------------------------------------------------------
@dataclass
class Cfg:
    dust: tuple = (0.0, 0.5)     # شدة الغبار (خفي)
    wind: tuple = (0.0, 0.5)     # شدة الرياح (خفي)
    p_fault: float = 0.3         # احتمال عطل حساس في التشغيلة
    p_silent: float = 0.3        # احتمال أن الهدف لا يرسل RF


def cma(x, w):
    """متوسط متحرك سببي (يستخدم الماضي فقط)."""
    n = len(x)
    c = np.concatenate([[0.0], np.cumsum(x)])
    i = np.arange(1, n + 1)
    lo = np.maximum(0, i - w)
    return (c[i] - c[lo]) / (i - lo)


def signal_quality_features(m, window=7):
    """Features derived only from observed scalar measurements; never from weather state."""
    t_count, sensors = m.shape
    raw = np.zeros((t_count, sensors, 5), dtype=float)
    scale = np.zeros((t_count, sensors), dtype=float)
    for s in range(sensors):
        x = m[:, s]
        dx = np.diff(x, prepend=x[0])
        local_mean = cma(x, window)
        local_var = np.maximum(cma(x * x, window) - local_mean * local_mean, 0.0)
        noise_proxy = np.sqrt(cma(dx * dx, window) / 2.0 + 1e-6)
        rms = np.sqrt(cma(x * x, window) + 1e-6)
        flat = cma((np.abs(dx) < 0.02).astype(float), window)
        raw[:, s, :] = np.column_stack([
            np.abs(x), noise_proxy, np.sqrt(local_var),
            rms / (noise_proxy + 0.05), flat,
        ])
        scale[:, s] = (x - local_mean) / (noise_proxy + 0.05)
    # Cross-sensor disagreement is also calculated from measured channels only.
    agreement = np.zeros((t_count, sensors), dtype=float)
    for s in range(sensors):
        other = np.delete(scale, s, axis=1)
        agreement[:, s] = np.abs(scale[:, s] - np.median(other, axis=1))
    return np.concatenate([raw, agreement[:, :, None]], axis=2)


def draw_target(rng, T, cfg):
    return dict(t_in=int(rng.integers(10, T // 2)), r0=rng.uniform(800, 1500),
                silent=bool(rng.random() < cfg.p_silent))


def simulate_run(seed, T, has_target, cfg, tg=None, r_off=0.0):
    rng = np.random.default_rng(seed)
    t = np.arange(T)

    # --- الحالة الخفية (لا يراها أي مقدّر جودة) ---
    dust = rng.uniform(*cfg.dust)
    wind = rng.uniform(*cfg.wind)
    intf = rng.uniform(0, 0.4)
    sig = np.array([1 + 3 * wind, 1 + 1.5 * dust, 1 + 2 * intf])   # ضجيج كل حساس
    atten_t = 1 - 0.7 * dust                                       # تخميد الحراري بالغبار

    # --- الإشارة الحقيقية ---
    y = np.zeros(T, int)
    amp = np.zeros((T, 3))
    t_in = -1
    if has_target:
        if tg is None:
            tg = draw_target(rng, T, cfg)
        t_in = tg["t_in"]
        y[t_in:] = 1
        r = np.maximum(300, tg["r0"] + r_off - 6 * (t - t_in))
        rf = np.zeros(T) if tg["silent"] else 5 * np.exp(-r / 1500)
        # الصوت كان ضعيفاً جداً في v1؛ رُفعت سعته ليكون له دور
        amp += y[:, None] * np.stack(
            [8 * np.exp(-r / 700), 6 * np.exp(-r / 900) * atten_t, rf], axis=1)

    # مصادر مضللة غير ضارة: طيور (حراري قوي)، طائرات مدنية (صوت قوي)
    for rate, prof in ((1 / 60, (0.5, 3.0 * atten_t, 0.0)),
                       (1 / 200, (3.5, 0.5 * atten_t, 0.0))):
        for _ in range(rng.poisson(rate * T)):
            s = int(rng.integers(0, T))
            d = int(rng.integers(5, 16))
            amp[s:s + d] += np.array(prof) * rng.uniform(0.6, 1.2)

    # --- القياسات (ما يراه النظام) ---
    m = amp + sig * rng.standard_normal((T, 3))

    # --- الأعطال ---
    rel_mult = np.ones((T, 3))
    fault_kind = "none"
    if rng.random() < cfg.p_fault:
        k = int(rng.integers(0, 3))
        fault_kind = str(rng.choice(["dropout", "drift", "stuck", "burst"]))
        tf = int(rng.integers(10, T // 2))
        if fault_kind == "dropout":
            m[tf:, k] = 0.0
            rel_mult[tf:, k] = 0.0
        elif fault_kind == "drift":
            m[tf:, k] += np.minimum(0.1 * (t[tf:] - tf), 4.0)
            rel_mult[tf:, k] = 0.5
        elif fault_kind == "stuck":
            m[tf:, k] = m[tf, k]
            rel_mult[tf:, k] = 0.0
        else:  # burst
            end = min(T, tf + int(rng.integers(10, 30)))
            m[tf:end, k] += 3 * sig[k] * rng.standard_normal(end - tf)
            rel_mult[tf:end, k] = 0.2

    # Quality features use only the observed measurements, never dust/wind/interference.
    qf = signal_quality_features(m)

    # --- الحقيقة الخفية (للتقييم ومرجع Oracle فقط) ---
    snr = np.array([3.0, 3.0 * atten_t, 3.0]) / sig
    rel = (snr / (1 + snr)) * rel_mult

    return dict(m=m, qf=qf, y=y, rel=rel, t_in=t_in, fault=fault_kind)


def build(seed0, cfg, n_t, n_bgs, n_bgl, T=120, T_long=600):
    tgt = [simulate_run(seed0 + i, T, True, cfg) for i in range(n_t)]
    bgs = [simulate_run(seed0 + 5000 + i, T, False, cfg) for i in range(n_bgs)]
    bgl = [simulate_run(seed0 + 9000 + i, T_long, False, cfg) for i in range(n_bgl)]
    return dict(tgt=tgt, bgs=bgs, bgl=bgl)


def flat(runs):
    return dict(
        M=np.concatenate([r["m"] for r in runs]),
        QF=np.concatenate([r["qf"] for r in runs]),
        Y=np.concatenate([r["y"] for r in runs]),
        REL=np.concatenate([r["rel"] for r in runs]),
        G=np.concatenate([np.full(len(r["y"]), i) for i, r in enumerate(runs)]),
    )


# ----------------------------------------------------------------------------
# 2) نماذج الدمج
# ----------------------------------------------------------------------------
def feats(llr, q):
    return np.hstack([llr, q, llr * q])


def hgb():
    return HGB(max_iter=80, max_depth=3, random_state=0)


class Fusion:
    def fit(self, D, seed=0):
        Y = D["Y"]
        self.pl = np.log(Y.mean() / (1 - Y.mean()))
        groups = D["G"]
        n_splits = min(5, len(np.unique(groups)))

        def crossfit_llr(M, y, group_ids):
            out = np.zeros((len(y), S), dtype=float)
            n = min(5, len(np.unique(group_ids)))
            for train_idx, held_idx in GroupKFold(n).split(M, y, group_ids):
                prior = np.log(y[train_idx].mean() / (1 - y[train_idx].mean()))
                for sensor in range(S):
                    base = LogisticRegression().fit(M[train_idx, [sensor]], y[train_idx])
                    out[held_idx, sensor] = base.decision_function(M[held_idx, [sensor]]) - prior
            return out

        # Outer grouped cross-fitting produces the stacker's held-out base features.
        llr_oof = np.zeros((len(Y), S), dtype=float)
        qoof = np.zeros_like(llr_oof)
        for tr, te in GroupKFold(n_splits).split(D["M"], Y, groups):
            fold_prior = np.log(Y[tr].mean() / (1 - Y[tr].mean()))
            for s in range(S):
                mdl = LogisticRegression().fit(D["M"][tr, [s]], Y[tr])
                llr_oof[te, s] = mdl.decision_function(D["M"][te, [s]]) - fold_prior
            # Train quality estimators on inner-fold correctness labels from tr only.
            inner_llr = crossfit_llr(D["M"][tr], Y[tr], groups[tr])
            inner_correct = (inner_llr > 0) == (Y[tr, None] == 1)
            for s in range(S):
                q_model = hgb().fit(D["QF"][tr, s], inner_correct[:, s])
                qoof_te = q_model.predict_proba(D["QF"][te, s])[:, 1]
                qoof[te, s] = qoof_te

        # Full-training quality labels still come from held-out base predictions.
        correct_oof = (llr_oof > 0) == (Y[:, None] == 1)
        self.qm = [hgb().fit(D["QF"][:, s], correct_oof[:, s]) for s in range(S)]
        self.q_corr = [spearmanr(qoof[:, s], correct_oof[:, s]).statistic for s in range(S)]
        self.q_brier = [np.mean((qoof[:, s] - correct_oof[:, s]) ** 2) for s in range(S)]
        self.q_ece = [ece(qoof[:, s], correct_oof[:, s]) for s in range(S)]

        # Refit sensor models on all training episodes for validation/test inference.
        self.sens = [LogisticRegression().fit(D["M"][:, [s]], Y) for s in range(S)]

        def lr():
            return make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))

        # The meta-classifier sees out-of-fold base evidence and quality estimates.
        X0 = feats(llr_oof, qoof)
        self.stack = lr().fit(X0, Y)                                  # بدون إسقاط حساسات

        # مع إسقاط حساسات عشوائياً أثناء التدريب (llr=0, q=0 = لا معلومة ولا ثقة)
        rng = np.random.default_rng(seed)
        Xs, Ys = [X0], [Y]
        for _ in range(2):
            l2, q2 = llr_oof.copy(), qoof.copy()
            k = rng.integers(0, S, len(Y))
            hit = rng.random(len(Y)) < 0.5
            rows = np.flatnonzero(hit)
            l2[rows, k[rows]] = 0.0
            q2[rows, k[rows]] = 0.0
            Xs.append(feats(l2, q2))
            Ys.append(Y)
        self.stack_sd = lr().fit(np.vstack(Xs), np.concatenate(Ys))

        self.noq = lr().fit(llr_oof, Y)                                # إزالة مقدّر الجودة
        self.oracle = lr().fit(feats(llr_oof, D["REL"]), Y)            # مرجع مثالي للمقارنة
        return self

    def llr(self, M):
        return np.stack([self.sens[s].decision_function(M[:, [s]]) - self.pl
                         for s in range(S)], axis=1)

    def quality(self, QF):
        return np.stack([self.qm[s].predict_proba(QF[:, s])[:, 1] for s in range(S)], axis=1)

    def scores(self, D):
        """يرجع logit لكل نظام لكل إطار. D["REL"] يُستخدم لنظام oracle فقط."""
        llr, q = self.llr(D["M"]), self.quality(D["QF"])
        out = {name: llr[:, s] + self.pl for s, name in enumerate(SENSORS)}
        out["fixed"] = llr.sum(1) + self.pl                    # يفترض استقلال الحساسات
        out["rule"] = (q * llr).sum(1) + self.pl               # وزن بالجودة (بالقواعد)
        out["stacker"] = self.stack.decision_function(feats(llr, q))
        out["learned"] = self.stack_sd.decision_function(feats(llr, q))
        out["noq"] = self.noq.decision_function(llr)
        out["oracle"] = self.oracle.decision_function(feats(llr, D["REL"]))
        return out


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def fit_platt(z, y):
    lr = LogisticRegression(C=1e6, max_iter=1000).fit(z[:, None], y)
    return lambda s: lr.predict_proba(s[:, None])[:, 1]


def ece(p, y, bins=10):
    idx = np.minimum((p * bins).astype(int), bins - 1)
    e = 0.0
    for b in range(bins):
        mk = idx == b
        if mk.any():
            e += mk.mean() * abs(p[mk].mean() - y[mk].mean())
    return e


# ----------------------------------------------------------------------------
# 3) القرار عبر الزمن، الإنذارات، الزمن
# ----------------------------------------------------------------------------
def split(scores, runs):
    offs = np.cumsum([len(r["y"]) for r in runs])[:-1]
    return np.split(scores, offs)


def confirmed(s, thr, N):
    """مؤكَّد = تجاوز العتبة لـ N إطار متتالية."""
    above = s >= thr
    idx = np.arange(len(s))
    last0 = np.maximum.accumulate(np.where(~above, idx, -1))
    return (idx - last0) >= N


def events(out, refractory=10):
    """دمج التنبيهات المتقاربة: حافة صاعدة واحدة لكل 10 ثوانٍ."""
    edges = np.flatnonzero(out & ~np.r_[False, out[:-1]])
    keep, last = [], -10 ** 9
    for e in edges:
        if e - last >= refractory:
            keep.append(e)
            last = e
    return keep


def far_per_hour(sm_parts, thr, N):
    n = sum(len(events(confirmed(s, thr, N))) for s in sm_parts)
    return n / (sum(len(s) for s in sm_parts) / 3600.0)


def candidates(sm_parts):
    return np.unique(np.quantile(np.concatenate(sm_parts), np.linspace(0.90, 0.99999, 300)))


def pick_threshold(sm_bg, target_far, N):
    cands = candidates(sm_bg)
    for thr in cands:                       # أصغر عتبة تحقق الهدف
        if far_per_hour(sm_bg, thr, N) <= target_far:
            return thr
    return cands[-1] + 1e-6


def detect_stats(sm_tgt, runs, thr, N):
    det, lat, frac = [], [], []
    for s, r in zip(sm_tgt, runs):
        seg = confirmed(s, thr, N)[r["t_in"]:]
        det.append(seg.any())
        frac.append(seg.mean())
        if seg.any():
            lat.append(int(np.argmax(seg)))
    return np.array(det, float), np.array(lat, float), np.array(frac)


def holm(pvals):
    order = np.argsort(pvals)
    m = len(pvals)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * pvals[i])
        adj[i] = min(1.0, run)
    return adj


def mcnemar_exact(a, b):
    """Exact paired test for binary episode-level detections."""
    a, b = np.asarray(a, dtype=bool), np.asarray(b, dtype=bool)
    a_only = int(np.sum(a & ~b))
    b_only = int(np.sum(~a & b))
    discordant = a_only + b_only
    if discordant == 0:
        return 1.0
    return min(1.0, 2.0 * binomtest(min(a_only, b_only), discordant, 0.5).pvalue)


# ----------------------------------------------------------------------------
# 4) العقد المتعددة (E8): نفس الهدف، طقس وأعطال وطيور مستقلة لكل عقدة
# ----------------------------------------------------------------------------
NODE_OFFSETS = [0.0, 200.0, 400.0]     # اختلاف مدى الهدف عن كل عقدة (م)


def build_nodes(seed0, cfg, n_t, n_bgl, n_nodes=3, T=120, T_long=600):
    tgt = [[] for _ in range(n_nodes)]
    for i in range(n_t):
        tg = draw_target(np.random.default_rng(seed0 + i + 777), T, cfg)
        for k in range(n_nodes):
            tgt[k].append(simulate_run(seed0 + i + 100_000 * (k + 1), T, True, cfg,
                                       tg=tg, r_off=NODE_OFFSETS[k]))
    bgl = [[simulate_run(seed0 + 9000 + i + 100_000 * (k + 1), T_long, False, cfg)
            for i in range(n_bgl)] for k in range(n_nodes)]
    return tgt, bgl


def node_scores(model, runs_by_node, n):
    """دمج العقد: جمع الأدلة (logit - prior) عبر العقد، مع افتراض استقلال الطقس والطيور بين العقد."""
    zs = [model.scores(flat(runs_by_node[k]))["learned"] - model.pl for k in range(n)]
    return sum(zs) + model.pl


# ----------------------------------------------------------------------------
# 5) التجربة
# ----------------------------------------------------------------------------
def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-train", type=int, default=400)
    ap.add_argument("--n-test", type=int, default=200)
    ap.add_argument("--n-bg-long", type=int, default=200)
    ap.add_argument("--far", type=float, default=2.0)
    ap.add_argument("--W", type=int, default=5)
    ap.add_argument("--N", type=int, default=3)
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    report = [f"# نتائج المحاكاة (هدف FAR={a.far}/ساعة، W={a.W}, N={a.N})\n",
              "> كل الأرقام من محاكاة بمعاملات اخترتها أنا؛ هي مؤشر على الجدوى وليست أداءً ميدانياً.\n"]
    rng = np.random.default_rng(0)

    # --- تدريب / تحقق (بذور منفصلة) ---
    train_cfg = Cfg(dust=(0, .5), wind=(0, .5), p_fault=.3, p_silent=.3)
    tr = build(0, train_cfg, a.n_train // 2, a.n_train // 2, 0)
    model = Fusion().fit(flat(tr["tgt"] + tr["bgs"]))
    print("تشخيص مقدّر الجودة (OOF):", dict(zip(SENSORS, zip(np.round(model.q_corr, 3),
          np.round(model.q_brier, 3), np.round(model.q_ece, 3)))))
    report.append("**مقدّر الجودة على تنبؤات OOF (تدريب فقط):** Spearman مع صحة القرار، Brier، ECE. "
                  + "؛ ".join(f"{n}=({c:.2f}, {b:.3f}, {e:.3f})"
                              for n, c, b, e in zip(SENSORS, model.q_corr, model.q_brier, model.q_ece)) + "\n")

    va = build(10_000, train_cfg, 100, 100, a.n_bg_long)
    Dv = flat(va["tgt"] + va["bgs"])
    sc_v = model.scores(Dv)
    platt = {k: fit_platt(sc_v[k], Dv["Y"]) for k in CALIBRATED}     # المعايرة على التحقق فقط
    sc_vl = model.scores(flat(va["bgl"]))
    thr_cache = {}

    def get_thr(key, W, N):
        if (key, W, N) not in thr_cache:
            sm = [cma(z, W) for z in split(sc_vl[key], va["bgl"])]
            thr_cache[(key, W, N)] = pick_threshold(sm, a.far, N)    # العتبات من التحقق فقط
        return thr_cache[(key, W, N)]

    conditions = {
        "clean":     Cfg(dust=(0, .15), wind=(0, .15), p_fault=0.0, p_silent=.3),
        "degraded":  Cfg(dust=(0, .5),  wind=(0, .5),  p_fault=.3,  p_silent=.3),
        "shift":     Cfg(dust=(.6, 1.), wind=(.6, 1.), p_fault=.3,  p_silent=.3),
        "silent_rf": Cfg(dust=(0, .5),  wind=(0, .5),  p_fault=.3,  p_silent=1.0),
    }
    froc, rows_csv = {}, []

    for ci, (cname, cfg) in enumerate(conditions.items()):
        te = build(20_000 + 1000 * ci, cfg, a.n_test, a.n_test, a.n_bg_long)
        D_fe, D_t, D_l = flat(te["tgt"] + te["bgs"]), flat(te["tgt"]), flat(te["bgl"])
        sc_fe, sc_t, sc_l = model.scores(D_fe), model.scores(D_t), model.scores(D_l)

        res, dets = {}, {}
        for name, key, W, N in VARIANTS:
            W, N = W or a.W, N or a.N
            thr = get_thr(key, W, N)
            sm_t = [cma(z, W) for z in split(sc_t[key], te["tgt"])]
            sm_l = [cma(z, W) for z in split(sc_l[key], te["bgl"])]
            det, lat, frac = detect_stats(sm_t, te["tgt"], thr, N)
            far = far_per_hour(sm_l, thr, N)
            boots = [det[rng.integers(0, len(det), len(det))].mean() for _ in range(1000)]
            p = platt[key](sc_fe[key]) if key in CALIBRATED else sigmoid(sc_fe[key])
            res[name] = dict(det=det.mean(), ci=np.percentile(boots, [2.5, 97.5]), far=far,
                             p50=np.percentile(lat, 50) if len(lat) else np.nan,
                             p95=np.percentile(lat, 95) if len(lat) else np.nan,
                             ece=ece(p, D_fe["Y"]), brier=np.mean((p - D_fe["Y"]) ** 2))
            dets[name] = det
            raw_pts = sorted((far_per_hour(sm_l, th, N), detect_stats(sm_t, te["tgt"], th, N)[0].mean())
                             for th in np.r_[candidates(sm_l)[::6], candidates(sm_l)[-1]])
            # Event refractory merging can make raw FAR non-monotone as thresholds move.
            # Plot the empirical upper envelope: best observed recall at FAR <= x.
            pts, best_recall = [], 0.0
            for far_point, recall_point in raw_pts:
                best_recall = max(best_recall, recall_point)
                pts.append((far_point, best_recall))
            ok = [d for f, d in pts if f <= 1.0]
            res[name]["det_far1"] = max(ok) if ok else 0.0   # من FROC: عتبة مختارة على الاختبار، للمقارنة فقط
            if name in MAIN:
                froc.setdefault(cname, {})[name] = pts

        others = [n for n, *_ in VARIANTS if n != "learned"]
        pv = [mcnemar_exact(dets[k], dets["learned"]) for k in others]
        padj = dict(zip(others, holm(np.array(pv))))

        rows = []
        for name, *_ in VARIANTS:
            r = res[name]
            rows.append([name, f"{100 * r['det']:.1f}", f"[{100 * r['ci'][0]:.0f}, {100 * r['ci'][1]:.0f}]",
                         f"{r['far']:.2f}", f"{r['p50']:.0f}", f"{r['p95']:.0f}",
                         f"{r['ece']:.3f}", f"{r['brier']:.3f}", f"{100 * r['det_far1']:.0f}",
                         f"{padj[name]:.2g}" if name in padj else "-"])
            rows_csv.append([cname, name, r["det"], r["far"], r["p50"], r["p95"], r["ece"], r["brier"]])
        head = ["النظام", "رصد %", "CI95", "FAR/س (اختبار)", "p50 (ث)", "p95 (ث)", "ECE", "Brier", "رصد % عند FAR≤1 (استكشافي)", "p(Holm) مقابل learned · McNemar"]
        title = f"## الظرف: {cname}"
        print("\n" + title + "\n" + md_table(head, rows))
        report += [title, md_table(head, rows), ""]
        raw = ece(sigmoid(sc_fe["learned"]), D_fe["Y"])
        report.append(f"ECE لـ learned قبل المعايرة {raw:.3f} وبعدها {res['learned']['ece']:.3f}\n")

        # E2: الرصد حسب نوع العطل (في الظرف المتدهور)
        if cname == "degraded":
            kinds = ["none", "dropout", "drift", "stuck", "burst"]
            fk = np.array([r["fault"] for r in te["tgt"]])
            rows2 = []
            for name in ["rf", "fixed", "rule", "learned", "oracle"]:
                rows2.append([name] + [f"{100 * dets[name][fk == k].mean():.0f} (n={int((fk == k).sum())})"
                                       for k in kinds])
            t2 = "### E2: الرصد % حسب نوع العطل (الظرف المتدهور)"
            print("\n" + t2 + "\n" + md_table(["النظام"] + kinds, rows2))
            report += [t2, md_table(["النظام"] + kinds, rows2), ""]

            # E4: مفاضلة الزمن (طول النافذة) لنظام learned
            rows4 = []
            for W in (1, 3, 5, 10, 20):
                thr = get_thr("learned", W, a.N)
                sm_t = [cma(z, W) for z in split(sc_t["learned"], te["tgt"])]
                sm_l = [cma(z, W) for z in split(sc_l["learned"], te["bgl"])]
                det, lat, _ = detect_stats(sm_t, te["tgt"], thr, a.N)
                rows4.append([W, f"{100 * det.mean():.1f}", f"{far_per_hour(sm_l, thr, a.N):.2f}",
                              f"{np.percentile(lat, 50):.0f}" if len(lat) else "-",
                              f"{np.percentile(lat, 95):.0f}" if len(lat) else "-"])
            t4 = f"### E4: مفاضلة النافذة الزمنية W (N={a.N}، عتبة لكل W من التحقق)"
            print("\n" + t4 + "\n" + md_table(["W", "رصد %", "FAR/س", "p50 (ث)", "p95 (ث)"], rows4))
            report += [t4, md_table(["W", "رصد %", "FAR/س", "p50 (ث)", "p95 (ث)"], rows4), ""]

    # --- E8: عدد العقد (الظرف المتدهور) ---
    cfg = conditions["degraded"]
    _, vl = build_nodes(30_000, cfg, 0, a.n_bg_long)
    tt, tl = build_nodes(40_000, cfg, a.n_test, a.n_bg_long)
    rows8 = []
    for n in (1, 2, 3):
        sm_v = [cma(z, a.W) for z in split(node_scores(model, vl, n), vl[0])]
        thr = pick_threshold(sm_v, a.far, a.N)
        sm_t = [cma(z, a.W) for z in split(node_scores(model, tt, n), tt[0])]
        sm_l = [cma(z, a.W) for z in split(node_scores(model, tl, n), tl[0])]
        det, lat, _ = detect_stats(sm_t, tt[0], thr, a.N)
        boots = [det[rng.integers(0, len(det), len(det))].mean() for _ in range(1000)]
        ci = np.percentile(boots, [2.5, 97.5])
        rows8.append([n, f"{100 * det.mean():.1f}", f"[{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]",
                      f"{far_per_hour(sm_l, thr, a.N):.2f}",
                      f"{np.percentile(lat, 50):.0f}" if len(lat) else "-"])
    h8 = ["عدد العقد", "رصد %", "CI95", "FAR/س", "p50 (ث)"]
    print("\n### E8: عدد العقد (الظرف المتدهور)\n" + md_table(h8, rows8))
    report += ["### E8: عدد العقد (الظرف المتدهور)", md_table(h8, rows8), ""]

    # --- رسم FROC ---
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(2, 2, figsize=(11, 8))
        for ax, (cname, d) in zip(axs.ravel(), froc.items()):
            for k, pts in d.items():
                ax.plot([p[0] for p in pts], [p[1] for p in pts], label=k, ls="--" if k == "oracle" else "-")
            ax.set(xlim=(0, 10), ylim=(0, 1.02), title=cname,
                   xlabel="false alarms / simulated hour", ylabel="detection rate")
            ax.grid(alpha=.3)
        axs[0, 0].legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(os.path.join(a.out, "froc.png"), dpi=130)
    except Exception as e:
        print("تعذر الرسم:", e)

    with open(os.path.join(a.out, "results.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(report))
    with open(os.path.join(a.out, "results.csv"), "w", encoding="utf-8") as f:
        f.write("condition,system,detection,far_per_hr,lat_p50,lat_p95,ece,brier\n")
        for r in rows_csv:
            f.write(",".join(str(x) for x in r) + "\n")
    print(f"\nحُفظت: {a.out}/results.md و results.csv و froc.png")


if __name__ == "__main__":
    main()
