# Murasid | مِرْصَاد

### A 3D airspace-safety research demo with reliability-aware sensor fusion

**مرصد** مشروع بحثي تعليمي يجمع بين لوحة عرض ثلاثية الأبعاد ومحاكي تجارب اصطناعي لدراسة دمج قراءات حساسات متعددة عند ضعف الإشارة أو تعطل قناة.

> **Research demo only.** The dashboard and simulator use synthetic data. They do not connect to sensors, identify real aircraft, provide field detection performance, or support operational response.

[العربية](#العربية) · [English](#english) · [Research protocol](docs/RESEARCH_PROTOCOL.md) · [Limitations](docs/LIMITATIONS.md) · [Model card](docs/MODEL_CARD.md)

## Preview

The interactive dashboard is in [`web/`](web/). It includes a Three.js scene, orbit controls, scenario selection, sensor-quality cards, a synthetic alert feed, and Arabic/English UI. If WebGL is unavailable, it falls back to an animated 2.5D canvas view. The interface is a visual demonstration: its on-screen indicators are simple illustrative rules unless `web/replay.json` is present, in which case it replays one recorded synthetic episode per scenario (single seed, exported by `--export-replay`). Either way, nothing on screen is a field detection rate.

## Run locally

### 3D dashboard

The site is static and uses a pinned Three.js ES module from jsDelivr. Run a local server from the project root:

```bash
python -m http.server 8000 --directory web
```

Open <http://localhost:8000>. A browser with WebGL and network access to jsDelivr is needed for the 3D scene.

### Research simulator

Python 3.10 or later is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install .
murasid-sim --out results
```

The command writes `results.md`, `results.csv`, `run_meta.json` (arguments, library versions, script and output hashes) and `froc.png`. Options include `--seeds` (independent train/eval seeds; use 5 or more for reporting), `--n-train`, `--n-val`, `--n-test`, `--n-bg-long`, `--far`, `--W`, `--N`, and `--export-replay web/replay.json`. Results pool episodes across seeds; detection has bootstrap CIs, false alerts per hour have exact Poisson CIs, and differences against the learned fusion are paired.

Tests (unit tests plus a CLI smoke test; no extra dependencies):

```bash
python -m unittest discover -s tests -v
```

CI runs them on Python 3.10-3.12 together with a JavaScript syntax check and a `replay.json` schema check. Extra options: `--seed-start` (use development seeds different from reporting seeds), `--q-features auto|all|no_amp`, `--q-model hgb|logit`, `--stack-C`.

## Research contribution\n\nThe project contributes a systematic evaluation of estimating sensor reliability from observed signal features, then testing when this estimate helps or loses value under sensor faults and changed synthetic conditions. Novelty claims should wait for a structured literature review.\n\n## Research design

- Three scalar synthetic channels represent acoustic, thermal, and RF measurements.
- The hidden environment controls the generated measurements. The quality estimator receives only features derived from the observed measurement array.
- Base sensor predictions are cross-fitted by episode groups. Quality training labels use held-out sensor predictions; the stacker is trained on held-out base evidence and quality estimates.
- Validation episodes are used for Platt calibration and alert-threshold selection. The final test episodes are kept separate. The optional FAR≤1 column is a threshold sweep on test data and is labeled exploratory.
- Alerts are stabilized across time, and background-only runs estimate false alerts per simulated hour.
- The Oracle is a reference that receives the simulator's hidden reliability values. It is not a guaranteed performance ceiling.

See [the protocol](docs/RESEARCH_PROTOCOL.md) for the split, metrics, ablations, and reporting rules.

## Scope and limits

The dashboard contains a rendered 3D scene. The Python experiment engine is **not** a physical 3D digital twin: it generates one-dimensional scalar measurements with simplified noise and target profiles. It does not generate thermal images, audio waveforms, or RF spectra. Simulator parameters are illustrative rather than calibrated to a real sensor specification. Do not describe the demo UI's indicator as a measured detection rate.

There is no field validation. The checked-in five-seed results are synthetic and exploratory; rerun with independent seeds before drawing conclusions. Read [limitations](docs/LIMITATIONS.md) before quoting any numbers.

## العربية

### عن المشروع

مرصد تجربة بحثية آمنة وغير تشغيلية لدراسة سؤال محدد: **هل يساعد تقدير جودة الإشارة ودمجها على الحفاظ على الرصد عند تدهور إحدى القنوات؟** يضم المشروع لوحة ثلاثية الأبعاد للتوضيح ومحاكيًا زمنيًا ينتج قياسات اصطناعية للصوت والحراري وRF.

### التشغيل

لتشغيل الواجهة من مجلد المشروع:

```bash
python -m http.server 8000 --directory web
```

ثم افتح <http://localhost:8000>. لتشغيل المحاكي:

```bash
python -m venv .venv
python -m pip install .
murasid-sim --out results
```

ثبّت المشروع عبر `python -m pip install .` ثم شغّل `murasid-sim --out results --seeds 5`. ينتج التشغيل `results.md` و`results.csv` و`run_meta.json` و`froc.png`. النتائج اصطناعية واستكشافية فقط؛ لا تمثل أداءً ميدانياً.

### مساهمة المشروع\n\nيقدّم المشروع تقييمًا منهجيًا لتقدير موثوقية الحساس من مؤشرات الإشارة المرصودة، ثم قياس متى يساعد هذا التقدير ومتى تتراجع فائدته مع الأعطال وتغيّر الظروف الاصطناعية. تحديد الجِدّة يحتاج مراجعة أدبية منظّمة.\n\n### حدود مهمة

المشهد ثلاثي الأبعاد واجهة توضيحية، بينما محرك التجارب نموذج اصطناعي مبسط لقنوات عددية؛ لا يحاكي فيزياء البيئة أو صورًا حرارية أو موجات صوتية وراديوية حقيقية. لا توجد معايرة بأجهزة ميدانية أو بيانات حقيقية في النسخة الحالية. كل المؤشرات داخل لوحة العرض اصطناعية ولا تمثل دقة كشف.

## Latest results (5 independent seeds, 1000 test episodes per condition; synthetic, exploratory)

Full tables: [`results/results.md`](results/results.md); per-seed values: `results/per_seed.csv`; provenance: `results/run_meta.json`. Hyper-parameters were explored on separate development seeds (100-101); the quality-feature set is chosen on validation data per seed.

Detection is shown with the realized test FAR at the validation-selected threshold. FROC@1 and FROC@2 show detection at matched FARs. The FROC figure in `results/froc.png` shows seed 0 only, while report tables pool five seeds.

| Condition | Detection and actual FAR/hour (fixed → learned) | FROC@1/hour (fixed → learned) | FROC@2/hour (fixed → learned) |
|---|---:|---:|---:|
| clean | 81.6% (0.99) → 85.9% (0.91) | 82.7% → 86.6% | 88.9% → 92.3% |
| degraded | 72.8% (1.84) → 76.8% (1.88) | 67.2% → 69.4% | 75.0% → 78.3% |
| silent-RF target | 48.0% (1.58) → 51.9% (1.61) | 39.1% → 43.4% | 53.1% → 58.0% |
| shift | 68.3% (1.64) → 61.1% (1.46) | 58.5% → 51.8% | 70.9% → 66.6% |

Seed-level detection differences for the shift condition are plotted in [`results/shift_seed_differences.png`](results/shift_seed_differences.png). The plot also shows each system’s realized FAR, since the operating-point thresholds do not produce identical test FAR.

- Learned exceeds fixed on detection in 5/5 seeds for clean, degraded and silent-RF, and 0/5 seeds under shift. Its pAUC is higher in 5/5, 4/5, 4/5 and 2/5 seeds respectively.

- **Where the learned fusion helps:** with matched false-alert rates (threshold-free FROC columns) it is modestly ahead in clean, degraded and silent-RF conditions, has the best or near-best Brier score, and recovers more channel-dropout cases (degraded: 53% vs 34% for fixed fusion, n=73).
- **Where it fails:** under distribution shift it loses to fixed fusion and to RF alone (69.2%). The quality estimator and stacker do not extrapolate beyond the training conditions. This is the main open problem.
- **Quality features matter:** features carrying target amplitude (`abs(x)`, `rms/noise`) give a higher Spearman correlation with sensor correctness (about 0.4 vs 0.2) but were rejected on validation in 4 of 5 seeds; correlation alone is not evidence of reliability estimation.
- **Temporal confirmation is the largest single contributor** (degraded pAUC 64% vs 45% without it). Dropout training helps in degraded and silent-RF conditions; the effect in clean is mixed.
- **Oracle gap remains** (degraded 83.6% vs 76.8%). The Oracle is a reference, not a ceiling: in clean conditions its threshold-free curve is not above the learned fusion.
- **More nodes help under an independence assumption:** 79.3% -> 93.6% -> 95.4% for 1/2/3 nodes (false alerts 1.8 / 2.3 / 2.1 per hour).
- Pooled p-values treat episodes as independent and understate training variability (between-seed SD is 4-10 points); use the per-seed counts above.

All numbers come from synthetic data with illustrative parameters and do not estimate field performance.

## Project structure

```text
web/                     Static 3D dashboard (Arabic / English)
docs/                    Research protocol and limitations
murasid_sim.py           Synthetic experiment runner (multi-seed, CIs, replay export)
results/                 Latest pooled results, per-seed values, run metadata, FROC plot
tests/                   Unit tests and CLI smoke test
pyproject.toml           Packaging metadata (`murasid-sim` entry point)
.github/workflows/       Pages deploy + CI smoke test
requirements.txt         Python dependencies
```
