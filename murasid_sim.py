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
  5) الإحصاء على مستوى التشغيلة: Bootstrap (فروق مزدوجة) + McNemar الدقيق + تصحيح Holm؛ FAR بفاصل Poisson.
  6) عدة بذور مستقلة (--seeds) وسجل تشغيل run_meta.json؛ abl:q_no_amplitude يحذف مؤشرات السعة من مقدّر الجودة.

التشغيل:  python murasid_sim.py --out results --seeds 3 [--export-replay web/replay.json]
"""
import argparse
import hashlib
import json
import os
import platform
import sys
import numpy as np
from dataclasses import dataclass
import scipy
import sklearn
from scipy.stats import binomtest, chi2, spearmanr
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

__version__ = "0.2.0"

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
    ("abl:q_alt_features", "noamp", None, None),
    ("oracle", "oracle", None, None),
]
MAIN = ["acoustic", "thermal", "rf", "fixed", "rule", "learned", "oracle"]
CALIBRATED = {"stacker", "learned", "noq", "noamp", "oracle"}
NO_AMP_COLS = [1, 2, 4, 5]   # يحذف مؤشري abs(x) وrms/noise اللذين يحملان سعة الهدف نفسها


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
    def __init__(self, qcols=None, qmodel="hgb", C=1.0):
        self.qcols = list(range(6)) if qcols is None else list(qcols)
        self.qmodel, self.C = qmodel, C

    def _qm(self):
        if self.qmodel == "logit":
            return make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000))
        return hgb()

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
                    base = LogisticRegression().fit(M[train_idx][:, [sensor]], y[train_idx])
                    out[held_idx, sensor] = base.decision_function(M[held_idx][:, [sensor]]) - prior
            return out

        # Outer grouped cross-fitting produces the stacker's held-out base features.
        llr_oof = np.zeros((len(Y), S), dtype=float)
        qoof = np.zeros_like(llr_oof)
        for tr, te in GroupKFold(n_splits).split(D["M"], Y, groups):
            fold_prior = np.log(Y[tr].mean() / (1 - Y[tr].mean()))
            for s in range(S):
                mdl = LogisticRegression().fit(D["M"][tr][:, [s]], Y[tr])
                llr_oof[te, s] = mdl.decision_function(D["M"][te][:, [s]]) - fold_prior
            # Train quality estimators on inner-fold correctness labels from tr only.
            inner_llr = crossfit_llr(D["M"][tr], Y[tr], groups[tr])
            inner_correct = (inner_llr > 0) == (Y[tr, None] == 1)
            for s in range(S):
                q_model = self._qm().fit(D["QF"][tr, s][:, self.qcols], inner_correct[:, s])
                qoof_te = q_model.predict_proba(D["QF"][te, s][:, self.qcols])[:, 1]
                qoof[te, s] = qoof_te

        # Full-training quality labels still come from held-out base predictions.
        correct_oof = (llr_oof > 0) == (Y[:, None] == 1)
        self.qm = [self._qm().fit(D["QF"][:, s][:, self.qcols], correct_oof[:, s]) for s in range(S)]
        self.q_corr = [spearmanr(qoof[:, s], correct_oof[:, s]).statistic for s in range(S)]
        self.q_brier = [np.mean((qoof[:, s] - correct_oof[:, s]) ** 2) for s in range(S)]
        self.q_ece = [ece(qoof[:, s], correct_oof[:, s]) for s in range(S)]

        # Refit sensor models on all training episodes for validation/test inference.
        self.sens = [LogisticRegression().fit(D["M"][:, [s]], Y) for s in range(S)]

        def lr():
            return make_pipeline(StandardScaler(), LogisticRegression(C=self.C, max_iter=3000))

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
        return np.stack([self.qm[s].predict_proba(QF[:, s][:, self.qcols])[:, 1] for s in range(S)], axis=1)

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
# ----------------------------------------------------------------------------
# 5) التجربة (عدة بذور، فواصل ثقة، فروق مزدوجة، سجل تشغيل، تصدير replay)
# ----------------------------------------------------------------------------
CONDS = {
    "clean":     Cfg(dust=(0, .15), wind=(0, .15), p_fault=0.0, p_silent=.3),
    "degraded":  Cfg(dust=(0, .5),  wind=(0, .5),  p_fault=.3,  p_silent=.3),
    "shift":     Cfg(dust=(.6, 1.), wind=(.6, 1.), p_fault=.3,  p_silent=.3),
    "silent_rf": Cfg(dust=(0, .5),  wind=(0, .5),  p_fault=.3,  p_silent=1.0),
}
TRAIN_CFG = Cfg(dust=(0, .5), wind=(0, .5), p_fault=.3, p_silent=.3)
REPLAY_CFGS = {   # سيناريوهات الواجهة؛ dust وwind خارج مدى التدريب عمداً (shift)
    "clear":  Cfg(dust=(0, .05), wind=(0, .05), p_fault=0, p_silent=0),
    "dust":   Cfg(dust=(.8, .85), wind=(0, .05), p_fault=0, p_silent=0),
    "wind":   Cfg(dust=(0, .05), wind=(.8, .85), p_fault=0, p_silent=0),
    "silent": Cfg(dust=(0, .05), wind=(0, .05), p_fault=0, p_silent=1.0),
}


def froc_summary(pts):
    """ملخص منحنى FROC (غلاف أحادي الاتجاه): الرصد عند FAR=0.5/1/2 ومتوسط الرصد على FAR∈[0.25,4] (مقياس لوغاريتمي)."""
    f = np.array([p[0] for p in pts], float)
    d = np.array([p[1] for p in pts], float)
    o = np.argsort(f, kind="stable")
    f, d = f[o], np.maximum.accumulate(d[o])
    at = lambda x: float(np.interp(x, f, d, left=0.0))
    return dict(d05=at(0.5), d1=at(1.0), d2=at(2.0), pauc=float(np.mean([at(x) for x in np.geomspace(0.25, 4.0, 40)])))


def poisson_ci(n, hours):
    lo = 0.0 if n == 0 else chi2.ppf(0.025, 2 * n) / 2 / hours
    return lo, chi2.ppf(0.975, 2 * n + 2) / 2 / hours


def score_all(models, D):
    sc = models[0].scores(D)
    sc["noamp"] = models[1].scores(D)["learned"]
    return sc


def md_table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join(["---"] * len(head)) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def run_once(a, k):
    """تشغيل كامل ببذرة تدريب/تقييم واحدة k. يرجع مصفوفات خام للتجميع عبر البذور."""
    off = (a.seed_start + k) * 1_000_000
    tr = build(off, TRAIN_CFG, a.n_train // 2, a.n_train // 2, 0)
    Dtr = flat(tr["tgt"] + tr["bgs"])
    mk = lambda cols: Fusion(qcols=cols, qmodel=a.q_model, C=a.stack_C).fit(Dtr, seed=k)
    models = (mk(None), mk(NO_AMP_COLS))

    va = build(off + 10_000, TRAIN_CFG, a.n_val, a.n_val, a.n_bg_long)
    Dv = flat(va["tgt"] + va["bgs"])

    # اختيار مجموعة مؤشرات الجودة على التحقق فقط (رصد التحقق عند عتبة FAR المستهدف)
    raw_vl, raw_vt = score_all(models, flat(va["bgl"])), score_all(models, flat(va["tgt"]))

    def val_det(key):
        sm_b = [cma(z, a.W) for z in split(raw_vl[key], va["bgl"])]
        thr0 = pick_threshold(sm_b, a.far, a.N)
        sm_t = [cma(z, a.W) for z in split(raw_vt[key], va["tgt"])]
        return detect_stats(sm_t, va["tgt"], thr0, a.N)[0].mean()

    pick_noamp = (val_det("noamp") >= val_det("learned")) if a.q_features == "auto" else a.q_features == "no_amp"
    chosen = models[1] if pick_noamp else models[0]

    def sa(D):    # "learned" = المجموعة المختارة؛ "noamp" = البديل (يظهر كإزالة abl:q_alt_features)
        sc = score_all(models, D)
        if pick_noamp:
            sc["learned"], sc["noamp"] = sc["noamp"], sc["learned"]
        return sc

    sc_v = sa(Dv)
    platt = {key: fit_platt(sc_v[key], Dv["Y"]) for key in CALIBRATED}      # المعايرة على التحقق فقط
    sc_vl = sa(flat(va["bgl"]))
    cache = {}

    def thr_for(key, W, N):                                                  # العتبات من التحقق فقط
        if (key, W, N) not in cache:
            sm = [cma(z, W) for z in split(sc_vl[key], va["bgl"])]
            cache[(key, W, N)] = pick_threshold(sm, a.far, N)
        return cache[(key, W, N)]

    R = dict(cond={}, froc={}, e4={}, e8={}, qdiag=[], chosen="no_amp" if pick_noamp else "all")
    for ci, (cname, cfg) in enumerate(CONDS.items()):
        te = build(off + 20_000 + 1000 * ci, cfg, a.n_test, a.n_test, a.n_bg_long)
        D_fe, D_t, D_l = flat(te["tgt"] + te["bgs"]), flat(te["tgt"]), flat(te["bgl"])
        sc_fe, sc_t, sc_l = sa(D_fe), sa(D_t), sa(D_l)
        out = {"_fk": np.array([r["fault"] for r in te["tgt"]])}
        for name, key, W, N in VARIANTS:
            W, N = W or a.W, N or a.N
            thr = thr_for(key, W, N)
            sm_t = [cma(z, W) for z in split(sc_t[key], te["tgt"])]
            sm_l = [cma(z, W) for z in split(sc_l[key], te["bgl"])]
            det, lat, _ = detect_stats(sm_t, te["tgt"], thr, N)
            ev = sum(len(events(confirmed(x, thr, N))) for x in sm_l)
            hrs = sum(len(x) for x in sm_l) / 3600.0
            p = platt[key](sc_fe[key]) if key in CALIBRATED else sigmoid(sc_fe[key])
            pts = sorted((far_per_hour(sm_l, th, N), detect_stats(sm_t, te["tgt"], th, N)[0].mean())
                         for th in np.r_[candidates(sm_l)[::6], candidates(sm_l)[-1]])
            out[name] = dict(det=det, lat=lat, ev=ev, hrs=hrs, ece=ece(p, D_fe["Y"]),
                             brier=float(np.mean((p - D_fe["Y"]) ** 2)), froc=froc_summary(pts))
            if name in MAIN:
                R["froc"].setdefault(cname, {})[name] = pts
        R["cond"][cname] = out
        if cname == "degraded":
            for W in (1, 3, 5, 10, 20):
                thr = thr_for("learned", W, a.N)
                sm_t = [cma(z, W) for z in split(sc_t["learned"], te["tgt"])]
                sm_l = [cma(z, W) for z in split(sc_l["learned"], te["bgl"])]
                det, lat, _ = detect_stats(sm_t, te["tgt"], thr, a.N)
                R["e4"][W] = dict(det=det, lat=lat, ev=sum(len(events(confirmed(x, thr, a.N))) for x in sm_l),
                                  hrs=sum(len(x) for x in sm_l) / 3600.0)

    # E8: عدد العقد
    cfg = CONDS["degraded"]
    _, vl = build_nodes(off + 30_000, cfg, 0, a.n_bg_long)
    tt, tl = build_nodes(off + 40_000, cfg, a.n_test, a.n_bg_long)
    for n in (1, 2, 3):
        sm_v = [cma(z, a.W) for z in split(node_scores(chosen, vl, n), vl[0])]
        thr = pick_threshold(sm_v, a.far, a.N)
        sm_t = [cma(z, a.W) for z in split(node_scores(chosen, tt, n), tt[0])]
        sm_l = [cma(z, a.W) for z in split(node_scores(chosen, tl, n), tl[0])]
        det, lat, _ = detect_stats(sm_t, tt[0], thr, a.N)
        R["e8"][n] = dict(det=det, lat=lat, ev=sum(len(events(confirmed(x, thr, a.N))) for x in sm_l),
                          hrs=sum(len(x) for x in sm_l) / 3600.0)

    # تشخيص مقدّر الجودة على بيانات التحقق (Spearman مع صحة قرار الحساس)
    for mi, mdl in enumerate(models):
        llr, q = mdl.llr(Dv["M"]), mdl.quality(Dv["QF"])
        corr = (llr > 0) == (Dv["Y"][:, None] == 1)
        R["qdiag"].append([float(spearmanr(q[:, s], corr[:, s]).statistic) for s in range(S)])

    if k == 0 and a.export_replay:
        export_replay(a.export_replay, chosen, platt["learned"], a)
    return R


def export_replay(path, model, platt_learned, a):
    """يصدّر تشغيلاً اصطناعياً مسجّلاً لكل سيناريو واجهة: [y, q_a, q_t, q_rf, p_learned, p_fixed]."""
    scen = {}
    for i, (name, cfg) in enumerate(REPLAY_CFGS.items()):
        run = simulate_run(900_000_000 + i, 120, True, cfg)
        D = flat([run])
        sc = model.scores(D)
        q = model.quality(D["QF"])
        p_l, p_f = platt_learned(sc["learned"]), sigmoid(sc["fixed"])
        frames = [[int(D["Y"][t])] + [round(float(v), 3) for v in q[t]] + [round(float(p_l[t]), 3), round(float(p_f[t]), 3)]
                  for t in range(len(D["Y"]))]
        scen[name] = dict(t_in=int(run["t_in"]), frames=frames)
    meta = dict(generated_by="murasid_sim.py --export-replay", note="تشغيل اصطناعي واحد لكل سيناريو؛ ليس أداءً ميدانياً",
                columns=["y", "q_acoustic", "q_thermal", "q_rf", "p_learned", "p_fixed"], far_target_per_hr=a.far)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(meta=meta, scenarios=scen), f, ensure_ascii=False, separators=(",", ":"))
    print("تم تصدير replay:", path)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-train", type=int, default=400)
    ap.add_argument("--n-val", type=int, default=100)
    ap.add_argument("--n-test", type=int, default=200)
    ap.add_argument("--n-bg-long", type=int, default=200)
    ap.add_argument("--far", type=float, default=2.0)
    ap.add_argument("--W", type=int, default=5)
    ap.add_argument("--N", type=int, default=3)
    ap.add_argument("--seeds", type=int, default=1, help="عدد بذور التدريب/التقييم المستقلة")
    ap.add_argument("--seed-start", type=int, default=0, help="بذرة البداية (استخدم بذور تطوير مختلفة عن بذور التقرير النهائي)")
    ap.add_argument("--q-features", choices=["auto", "all", "no_amp"], default="auto",
                    help="مجموعة مؤشرات الجودة لنظام learned (auto = تُختار على التحقق)")
    ap.add_argument("--q-model", choices=["hgb", "logit"], default="hgb", help="نموذج مقدّر الجودة")
    ap.add_argument("--stack-C", type=float, default=1.0, help="قوة تنظيم L2 العكسية للـ stacker")
    ap.add_argument("--export-replay", default=None, help="مسار replay.json للواجهة")
    ap.add_argument("--out", default="results")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    Rs = [run_once(a, k) for k in range(a.seeds)]
    rng = np.random.default_rng(12345)
    pool = lambda c, n, f: np.concatenate([R["cond"][c][n][f] for R in Rs])
    rep = [f"# نتائج المحاكاة: {a.seeds} بذرة، هدف FAR={a.far}/ساعة، W={a.W}, N={a.N}\n",
           "> محاكاة اصطناعية بمعاملات توضيحية؛ النتائج استكشافية وليست أداءً ميدانياً. "
           "الأرقام مجمَّعة عبر البذور (تشغيلات مستقلة)، وفواصل الثقة Bootstrap على مستوى التشغيلة، "
           "وFAR بفاصل Poisson. الفروق مزدوجة (نفس التشغيلات) مقابل `learned`.\n"]
    csv = ["condition,system,detection,far_per_hr,far_lo,far_hi,lat_p50,lat_p95,ece,brier,froc_at_far1,froc_at_far2,froc_pauc,diff_vs_learned_pp,diff_lo,diff_hi,mcnemar_holm"]

    qd = np.mean([R["qdiag"] for R in Rs], axis=0)
    rep += ["**ارتباط Spearman بين الجودة المقدّرة وصحة قرار الحساس (تحقق):**",
            md_table(["نموذج الجودة"] + SENSORS, [["كل المؤشرات"] + [f"{v:.2f}" for v in qd[0]],
                                                  ["بدون مؤشرات السعة"] + [f"{v:.2f}" for v in qd[1]]]), ""]

    rep += [f"**مجموعة مؤشرات الجودة المختارة على التحقق (لكل بذرة):** {', '.join(R['chosen'] for R in Rs)}",
            "> أعمدة FROC@1 وFROC@2 وpAUC مأخوذة من منحنى FROC على بيانات الاختبار نفسها، وهي خالية من اختيار العتبات وتُقارَن بها الأنظمة عند معدل إنذارات متساوٍ؛ "
            "أما أعمدة الرصد وFAR فهي عند عتبات اختيرت على التحقق (قد ينحرف FAR الفعلي عن الهدف).\n"]
    for cname in CONDS:
        names = [v[0] for v in VARIANTS]
        dets = {n: pool(cname, n, "det") for n in names}
        n_ep = len(dets["learned"])
        idx = rng.integers(0, n_ep, (1000, n_ep))
        bm = {n: dets[n][idx].mean(1) for n in names}
        others = [n for n in names if n != "learned"]
        padj = dict(zip(others, holm(np.array([mcnemar_exact(dets[n], dets["learned"]) for n in others]))))
        rows = []
        for n in names:
            lat = pool(cname, n, "lat")
            ev = sum(R["cond"][cname][n]["ev"] for R in Rs)
            hrs = sum(R["cond"][cname][n]["hrs"] for R in Rs)
            flo, fhi = poisson_ci(ev, hrs)
            ci = np.percentile(bm[n], [2.5, 97.5])
            d = bm[n] - bm["learned"]
            dlo, dhi = np.percentile(d, [2.5, 97.5])
            sd = np.std([R["cond"][cname][n]["det"].mean() for R in Rs]) if a.seeds > 1 else float("nan")
            ece_m = np.mean([R["cond"][cname][n]["ece"] for R in Rs])
            br = np.mean([R["cond"][cname][n]["brier"] for R in Rs])
            fr = {q: np.mean([R["cond"][cname][n]["froc"][q] for R in Rs]) for q in ("d1", "d2", "pauc")}
            p50, p95 = (np.percentile(lat, 50), np.percentile(lat, 95)) if len(lat) else (np.nan, np.nan)
            diff = 100 * (dets[n].mean() - dets["learned"].mean())
            rows.append([n, f"{100 * dets[n].mean():.1f}", f"[{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]",
                         "-" if np.isnan(sd) else f"{100 * sd:.1f}",
                         f"{ev / hrs:.2f} [{flo:.2f}, {fhi:.2f}]", f"{p50:.0f}", f"{p95:.0f}",
                         f"{ece_m:.3f}", f"{br:.3f}", f"{100 * fr['d1']:.0f}", f"{100 * fr['d2']:.0f}", f"{100 * fr['pauc']:.0f}",
                         "-" if n == "learned" else f"{diff:+.1f} [{100 * dlo:+.0f}, {100 * dhi:+.0f}]",
                         f"{padj[n]:.2g}" if n in padj else "-"])
            csv.append(",".join(str(x) for x in [cname, n, dets[n].mean(), ev / hrs, flo, fhi, p50, p95, ece_m, br, fr["d1"], fr["d2"], fr["pauc"],
                                                  diff, 100 * dlo, 100 * dhi, padj.get(n, "")]))
        head = ["النظام", "رصد %", "CI95", "SD بين البذور (نقطة مئوية)", "FAR/س [CI95]", "p50 ث", "p95 ث", "ECE", "Brier",
                "FROC@1 %", "FROC@2 %", "pAUC %", "فرق عن learned (ن.م.) [CI]", "p(McNemar+Holm)"]
        w_det = sum(R["cond"][cname]["learned"]["det"].mean() > R["cond"][cname]["fixed"]["det"].mean() for R in Rs)
        w_pauc = sum(R["cond"][cname]["learned"]["froc"]["pauc"] > R["cond"][cname]["fixed"]["froc"]["pauc"] for R in Rs)
        rep += [f"## الظرف: {cname}", md_table(head, rows),
                f"\nlearned مقابل fixed على مستوى البذرة: رصد أعلى في {w_det}/{a.seeds} بذور، وpAUC أعلى في {w_pauc}/{a.seeds}.", ""]
        if cname == "degraded":
            fk = np.concatenate([R["cond"][cname]["_fk"] for R in Rs])
            kinds = ["none", "dropout", "drift", "stuck", "burst"]
            r2 = [[n] + [f"{100 * dets[n][fk == kd].mean():.0f} (n={int((fk == kd).sum())})" for kd in kinds]
                  for n in ["rf", "fixed", "rule", "learned", "oracle"]]
            rep += ["### E2: الرصد % حسب نوع العطل (الظرف المتدهور)", md_table(["النظام"] + kinds, r2), ""]
            r4 = []
            for W in (1, 3, 5, 10, 20):
                e = [R["e4"][W] for R in Rs]
                det = np.concatenate([x["det"] for x in e]); lat = np.concatenate([x["lat"] for x in e])
                ev, hrs = sum(x["ev"] for x in e), sum(x["hrs"] for x in e)
                r4.append([W, f"{100 * det.mean():.1f}", f"{ev / hrs:.2f}", f"{np.percentile(lat, 50):.0f}",
                           f"{np.percentile(lat, 95):.0f}"])
            rep += [f"### E4: النافذة الزمنية W (N={a.N}؛ عتبة لكل W من التحقق)",
                    md_table(["W", "رصد %", "FAR/س", "p50 ث", "p95 ث"], r4), ""]

    r8 = []
    for n in (1, 2, 3):
        e = [R["e8"][n] for R in Rs]
        det = np.concatenate([x["det"] for x in e]); lat = np.concatenate([x["lat"] for x in e])
        ev, hrs = sum(x["ev"] for x in e), sum(x["hrs"] for x in e)
        flo, fhi = poisson_ci(ev, hrs)
        ci = np.percentile([det[rng.integers(0, len(det), len(det))].mean() for _ in range(1000)], [2.5, 97.5])
        r8.append([n, f"{100 * det.mean():.1f}", f"[{100 * ci[0]:.0f}, {100 * ci[1]:.0f}]",
                   f"{ev / hrs:.2f} [{flo:.2f}, {fhi:.2f}]", f"{np.percentile(lat, 50):.0f}"])
    rep += ["### E8: عدد العقد (الظرف المتدهور). تنبيه: FAR غير متطابق تماماً بين الصفوف، فجزء من الفرق من نقطة التشغيل.",
            md_table(["عدد العقد", "رصد %", "CI95", "FAR/س [CI95]", "p50 ث"], r8), ""]

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(2, 2, figsize=(11, 8))
        for ax, (cname, d) in zip(axs.ravel(), Rs[0]["froc"].items()):
            for n, pts in d.items():
                best, env = 0.0, []
                for f, v in pts:
                    best = max(best, v); env.append((f, best))
                ax.plot([p[0] for p in env], [p[1] for p in env], label=n, ls="--" if n == "oracle" else "-")
            ax.set(xlim=(0, 10), ylim=(0, 1.02), title=f"{cname} (seed 0, envelope)",
                   xlabel="false alarms / simulated hour", ylabel="detection rate")
            ax.grid(alpha=.3)
        axs[0, 0].legend(fontsize=8)
        fig.tight_layout(); fig.savefig(os.path.join(a.out, "froc.png"), dpi=130)
    except Exception as e:   # الرسم اختياري
        print("تعذر الرسم:", e)

    with open(os.path.join(a.out, "per_seed.csv"), "w", encoding="utf-8") as f:
        f.write("seed,condition,system,detection,far_per_hr,froc_pauc,brier\n")
        for k, R in enumerate(Rs):
            for cn, d in R["cond"].items():
                for n, v in d.items():
                    if n != "_fk":
                        f.write(f"{a.seed_start + k},{cn},{n},{v['det'].mean():.4f},{v['ev'] / v['hrs']:.3f},"
                                f"{v['froc']['pauc']:.4f},{v['brier']:.4f}\n")
    p_md, p_csv = os.path.join(a.out, "results.md"), os.path.join(a.out, "results.csv")
    open(p_md, "w", encoding="utf-8").write("\n".join(rep))
    open(p_csv, "w", encoding="utf-8").write("\n".join(csv) + "\n")
    meta = dict(args=vars(a), python=sys.version.split()[0], platform=platform.platform(), numpy=np.__version__,
                scipy=scipy.__version__, sklearn=sklearn.__version__, script_sha256_16=sha(__file__),
                results_md_sha256_16=sha(p_md), results_csv_sha256_16=sha(p_csv))
    json.dump(meta, open(os.path.join(a.out, "run_meta.json"), "w"), indent=2, default=str)
    print("\n".join(rep))
    print(f"\nحُفظت المخرجات في {a.out}/ (results.md, results.csv, run_meta.json, froc.png)")


if __name__ == "__main__":
    main()
