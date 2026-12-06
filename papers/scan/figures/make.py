"""The carry probe: the only number that survives the withdrawn scan paper.

Replacing the first slice with noise moves the loss on the remaining slices. The scan
carry holds part of the document, so it moves less than the one-pass control.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

labels = ["scan carry", "one-pass control"]
values = [0.576, 5.296]
colors = ["#1f5fa8", "#c44e52"]

fig, ax = plt.subplots(figsize=(5.8, 3.5))
bars = ax.bar(labels, values, color=colors, width=0.5)
for bar, value in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, value + 0.12, f"+{value:.3f}",
            ha="center", va="bottom", fontsize=11, fontweight="bold")
ax.set_ylabel("later-slice loss increase (nats)")
ax.set_ylim(0, 6.1)
ax.set_title("The carry moves information across the slice boundary")
ax.grid(axis="y", alpha=0.18)
fig.tight_layout()
out = Path(__file__).with_name("carry_probe.png")
fig.savefig(out, dpi=170)
print("wrote", out)
