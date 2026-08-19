"""
Figure 4: Reliability Test - Raw-text vs Semantic Consistency
Uses the results already computed by reliability_test.py
Saves: figures/fig4_reliability_raw_vs_semantic.pdf (+ .png preview)
"""

import os
import matplotlib.pyplot as plt
import scienceplots

plt.style.use(['science', 'no-latex'])
os.makedirs("figures", exist_ok=True)

# values from your actual reliability_test.py run
raw_text_score = 30
semantic_score = 100

fig, ax = plt.subplots(figsize=(5, 4))
bars = ax.bar(["Raw-Text\nJaccard Similarity", "Semantic\nCategory Match"],
              [raw_text_score, semantic_score],
              color=["#ff7f0e", "#1f77b4"], width=0.5, edgecolor="black", linewidth=0.8)

for bar, val in zip(bars, [raw_text_score, semantic_score]):
    ax.text(bar.get_x() + bar.get_width() / 2, val + 2, f"{val}%",
            ha="center", va="bottom", fontsize=11, fontweight="bold")

ax.set_ylabel("Average Consistency (%)", fontsize=12)
ax.set_ylim(0, 115)
ax.set_title("Diagnostician Output Reliability (3 repeated runs)", fontsize=13)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()
plt.savefig("figures/fig4_reliability_raw_vs_semantic.pdf", dpi=300, bbox_inches="tight")
plt.savefig("figures/fig4_reliability_raw_vs_semantic.png", dpi=300, bbox_inches="tight")
print("Saved figure.")