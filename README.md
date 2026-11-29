# Murasid | مِرْصَاد

### A 3D airspace-safety research demo with reliability-aware sensor fusion

**مرصد** مشروع بحثي تعليمي يجمع بين لوحة عرض ثلاثية الأبعاد ومحاكي تجارب اصطناعي لدراسة دمج قراءات حساسات متعددة عند ضعف الإشارة أو تعطل قناة.

> **Research demo only.** The dashboard and simulator use synthetic data. They do not connect to sensors, identify real aircraft, provide field detection performance, or support operational response.

[العربية](#العربية) · [English](#english) · [Research protocol](docs/RESEARCH_PROTOCOL.md) · [Limitations](docs/LIMITATIONS.md)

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
python -m pip install -r requirements.txt
python murasid_sim.py --out results
```

The command writes `results.md`, `results.csv`, `run_meta.json` (arguments, library versions, script and output hashes) and `froc.png`. Options include `--seeds` (independent train/eval seeds; use 5 or more for reporting), `--n-train`, `--n-val`, `--n-test`, `--n-bg-long`, `--far`, `--W`, `--N`, and `--export-replay web/replay.json`. Results pool episodes across seeds; detection has bootstrap CIs, false alerts per hour have exact Poisson CIs, and differences against the learned fusion are paired.

A smoke test runs in CI on every push (see `.github/workflows/ci.yml`); locally: `python murasid_sim.py --out /tmp/smoke --n-train 60 --n-val 30 --n-test 20 --n-bg-long 8`.

## Research design

- Three scalar synthetic channels represent acoustic, thermal, and RF measurements.
- The hidden environment controls the generated measurements. The quality estimator receives only features derived from the observed measurement array.
- Base sensor predictions are cross-fitted by episode groups. Quality training labels use held-out sensor predictions; the stacker is trained on held-out base evidence and quality estimates.
- Validation episodes are used for Platt calibration and alert-threshold selection. The final test episodes are kept separate. The optional FAR≤1 column is a threshold sweep on test data and is labeled exploratory.
- Alerts are stabilized across time, and background-only runs estimate false alerts per simulated hour.
- The Oracle is a reference that receives the simulator's hidden reliability values. It is not a guaranteed performance ceiling.

See [the protocol](docs/RESEARCH_PROTOCOL.md) for the split, metrics, ablations, and reporting rules.

## Scope and limits

The dashboard contains a rendered 3D scene. The Python experiment engine is **not** a physical 3D digital twin: it generates one-dimensional scalar measurements with simplified noise and target profiles. It does not generate thermal images, audio waveforms, or RF spectra. Simulator parameters are illustrative rather than calibrated to a real sensor specification. Do not describe the demo UI's indicator as a measured detection rate.

There is no field validation. Results from one fixed seed are exploratory. Read [limitations](docs/LIMITATIONS.md) before quoting any numbers.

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
python -m pip install -r requirements.txt
python murasid_sim.py --out results
```

ينتج التشغيل `results.md` و`results.csv` و`froc.png`. استخدم هذه الملفات كملخص تجريبي فقط، وكرّر الدراسة ببذور متعددة (`--seeds 5`) قبل أي استنتاج.

### حدود مهمة

المشهد ثلاثي الأبعاد واجهة توضيحية، بينما محرك التجارب نموذج اصطناعي مبسط لقنوات عددية؛ لا يحاكي فيزياء البيئة أو صورًا حرارية أو موجات صوتية وراديوية حقيقية. لا توجد معايرة بأجهزة ميدانية أو بيانات حقيقية في النسخة الحالية. كل المؤشرات داخل لوحة العرض اصطناعية ولا تمثل دقة كشف.

## Latest results (3 independent seeds, pooled; synthetic, exploratory)

Full tables are in [`results/results.md`](results/results.md); provenance is in `results/run_meta.json`.

- **The learned stacker did not beat the fixed or rule-based fusion in detection** in this simulator (degraded: 70.2% vs 73.8% / 74.0%), and it was unstable across seeds (between-seed SD 6-10 points vs 1-4 for fixed). Its thresholds were more conservative (e.g. clean: 0.45 vs 1.10 false alerts/h), so raw detection differences are partly operating-point effects; the exploratory FAR≤1 column also shows it no better than fixed fusion. Its Brier score is the best of all systems (degraded: 0.102 vs 0.121).
- **Quality features that carry target amplitude hurt.** Removing `abs(x)` and `rms/noise` from the quality estimator (`abl:q_no_amplitude`) *raised* detection at similar false-alert rates (degraded 77.3% vs 70.2%; silent-RF 55.5% vs 37.3%) even though the estimator's Spearman correlation with sensor correctness fell (about 0.2 vs 0.4). A high correlation can therefore reflect target evidence rather than reliability.
- **A gap to the Oracle remains** (degraded +14 points, silent-RF +27 points over the learned fusion).
- **Temporal confirmation helps** at comparable operating points (degraded FAR≤1: 58% vs 24% without it). Sensor-dropout training and the window length W (except W=20) had small or inconsistent effects.
- **Fusion is robust to silent targets:** RF alone detects 7.2% of RF-silent targets; fixed fusion detects 49.5%.
- **More nodes help under an independence assumption:** 77.3% -> 90.3% -> 92.7% for 1/2/3 nodes (false-alert rates 1.7 / 2.7 / 1.9 per hour, so the 1 -> 2 step is partly an operating-point effect).

All numbers come from synthetic data with illustrative parameters. Nothing here estimates field performance.

## Project structure

```text
web/                     Static 3D dashboard (Arabic / English)
docs/                    Research protocol and limitations
murasid_sim.py           Synthetic experiment runner (multi-seed, CIs, replay export)
results/                 Latest pooled results, run metadata, FROC plot
.github/workflows/       Pages deploy + CI smoke test
requirements.txt         Python dependencies
```
