"""Whole-step throughput for the eight arms of the 640-wide matched bench.

Numbers are Table 2 of the paper: 18 layers, width 640, batch 1, sequence 8192,
20 steps per arm, one RTX 5070 Ti.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

arms = [
    ("mod", 38860),
    ("fused", 31652),
    ("plain", 29905),
    ("mod+loop", 28620),
    ("kda+gqa", 24868),
    ("loop2", 23240),
    ("mor", 21019),
    ("kda+loop", 18443),
]
plain = 29905

fig, ax = plt.subplots(figsize=(7.4, 3.6))
names = [name for name, _ in arms]
values = [value for _, value in arms]
colors = ["#e08a2e" if name == "mod" else "#2f6fb0" for name in names]
bars = ax.barh(names, values, color=colors)
for bar, value in zip(bars, values):
    ax.text(value + 350, bar.get_y() + bar.get_height() / 2, f"{value:,}",
            va="center", fontsize=8.5)
ax.axvline(plain, color="#666666", linestyle="--", linewidth=1)
ax.invert_yaxis()
ax.set_xlim(0, 43000)
ax.set_xlabel("tokens per second, whole training step (batch 1, seq 8192)")
ax.set_title("Matched-budget throughput: MoD is the only arm that gains")
ax.grid(axis="x", alpha=0.18)
fig.tight_layout()
out = Path(__file__).with_name("fig_throughput.png")
fig.savefig(out, dpi=170)
print("wrote", out)
