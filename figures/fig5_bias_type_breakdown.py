"""
Figure 5: Bias Type Breakdown (pie chart) - what kinds of bias the v2
Auditor flagged across all 100 patients.
Reads: reports/*_report.json
Saves: figures/fig5_bias_type_breakdown.pdf (+ .png preview)
"""

import glob
import json
import os
from collections import Counter

import matplotlib.pyplot as plt
import scienceplots

plt.style.use(['science', 'no-latex'])
os.makedirs("figures", exist_ok=True)

reports = []
for path in sorted(glob.glob("reports/*_report.json")):
    with open(path, "r", encoding="utf-8") as f:
        reports.append(json.load(f))

bias_types = []
for r in reports:
    audit = r.get("bias_audit_output", {})
    bt = audit.get("bias_type", "none")
    if not bt:
        bt = "none"
    bias_types.append(bt)

counts = Counter(bias_types)
labels = list(counts.keys())
values = list(counts.values())

colors = plt.cm.Set2.colors

fig, ax = plt.subplots(figsize=(5, 5))
wedges, texts, autotexts = ax.pie(
    values, labels=labels, autopct=lambda p: f"{p:.1f}%\n({int(p * sum(values) / 100)})",
    colors=colors, startangle=90, wedgeprops={"edgecolor": "black", "linewidth": 0.8}
)
for t in autotexts:
    t.set_fontsize(9)
for t in texts:
    t.set_fontsize(10)

ax.set_title(f"Bias Type Distribution (n={len(reports)} patients)", fontsize=13)

plt.tight_layout()
plt.savefig("figures/fig5_bias_type_breakdown.pdf", dpi=300, bbox_inches="tight")
plt.savefig("figures/fig5_bias_type_breakdown.png", dpi=300, bbox_inches="tight")
print(f"Saved figure. Breakdown: {dict(counts)}")