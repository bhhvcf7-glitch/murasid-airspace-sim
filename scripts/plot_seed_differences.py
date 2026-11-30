"""Plot per-seed detection differences and realized FAR under distribution shift."""

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("results/per_seed.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/shift_seed_differences.png"))
    args = parser.parse_args()

    with args.input.open(newline="", encoding="utf-8") as stream:
        rows = [row for row in csv.DictReader(stream) if row["condition"] == "shift"]

    by_seed = {}
    for row in rows:
        by_seed.setdefault(int(row["seed"]), {})[row["system"]] = row

    seeds = sorted(by_seed)
    if len(seeds) != 5 or any(not {"fixed", "learned"}.issubset(by_seed[s]) for s in seeds):
        raise ValueError("Expected fixed and learned rows for five shift-condition seeds")

    fixed_detection = np.array([float(by_seed[s]["fixed"]["detection"]) * 100 for s in seeds])
    learned_detection = np.array([float(by_seed[s]["learned"]["detection"]) * 100 for s in seeds])
    fixed_far = np.array([float(by_seed[s]["fixed"]["far_per_hr"]) for s in seeds])
    learned_far = np.array([float(by_seed[s]["learned"]["far_per_hr"]) for s in seeds])
    difference = learned_detection - fixed_detection

    plt.style.use("seaborn-v0_8-whitegrid")
    fig, (ax_detection, ax_far) = plt.subplots(1, 2, figsize=(10.5, 4.4), gridspec_kw={"width_ratios": [1.15, 1]})
    colors = ["#b45309" if value < 0 else "#087e8b" for value in difference]
    bars = ax_detection.bar([f"Seed {s}" for s in seeds], difference, color=colors, width=0.64)
    ax_detection.axhline(0, color="#334155", linewidth=1)
    ax_detection.set_ylabel("Detection difference (learned − fixed), pp")
    ax_detection.set_title("Detection at validation-selected thresholds")
    ax_detection.set_ylim(min(-13, difference.min() - 2), 3)
    ax_detection.bar_label(bars, fmt="%+.1f", padding=4, fontsize=9)

    x = np.arange(len(seeds))
    ax_far.plot(x, fixed_far, marker="o", linewidth=2, color="#475569", label="Fixed fusion")
    ax_far.plot(x, learned_far, marker="o", linewidth=2, color="#0f9b8e", label="Learned fusion")
    ax_far.set_xticks(x, [f"Seed {s}" for s in seeds])
    ax_far.set_ylabel("Realized false alerts / simulated hour")
    ax_far.set_title("Realized FAR at each selected threshold")
    ax_far.legend(frameon=False)

    fig.suptitle("Distribution shift: results vary by seed and operating point", fontsize=12, y=1.02)
    fig.text(0.5, -0.02, "Five independent seeds · synthetic simulation · detection thresholds selected on validation data", ha="center", fontsize=8)
    fig.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=180, bbox_inches="tight")


if __name__ == "__main__":
    main()
