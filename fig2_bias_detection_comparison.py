"""
Figure 2: Bias Detection Comparison (v1 Auditor vs v2 Auditor)
Reads: reports/*_report.json
Saves: figures/fig2_bias_detection_v1_vs_v2.pdf (+ .png preview)
"""

import glob
import json
import os

import matplotlib.pyplot as plt
import scienceplots

plt.style.use(['science', 'no-latex'])

os.makedirs("figures", exist_ok=True)

reports = []
for path in sorted(glob.glob("reports/*_report.json")):
    with open(path, "r", encoding="utf-8") as f:
        reports.append(json.load(f))

total = len(reports)
flagged = sum(1 for r in reports if r.get("bias_audit_output", {}).get("bias_detected") is True)
pct_v2 = (flagged / total * 100) if total else 0

# v1 result is from your earlier run (42 patients, 0 flagged) - hardcoded from your logged result
pct_v1 = 0.0

fig, ax = plt.subplots(figsize=(5, 4))
bars = ax.bar(["Auditor v1\n(language-only check)", "Auditor v2\n(+ completeness check)"],
              [pct_v1, pct_v2],
              color=["#d62728", "#2ca02c"], width=0.5, edgecolor="black", linewidth=0.8)

for bar, val in zip(bars, [pct_v1, pct_v2]):
    ax.text(bar.get_x() + bar.get_width() / 2, val + 1.5, f"{val:.1f}%",
            ha="center", va="bottom", fontsize=11, fontweight="bold")

ax.set_ylabel("Bias Cases Flagged (%)", fontsize=12)
ax.set_ylim(0, 55)
ax.set_title("Bias Detection Rate: Auditor Prompt v1 vs v2", fontsize=13)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig("figures/fig2_bias_detection_v1_vs_v2.pdf", dpi=300, bbox_inches="tight")
plt.savefig("figures/fig2_bias_detection_v1_vs_v2.png", dpi=300, bbox_inches="tight")
print(f"Saved figure. v1={pct_v1}%, v2={pct_v2:.1f}% (n={total})")