"""Where the quantisation damage lives, and what it costs to keep that part at four bits.

Left panel: the measured share of cross-entropy damage by block. Right panel: the file
size before and after raising block 0 from two to four bits. Block 0 holds 22% of the
parameters; the measured cost is 0.18 MB on a 7.44 MB file.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, (left, right) = plt.subplots(1, 2, figsize=(7.6, 3.5))

damage_labels = ["block 0\n(22% of parameters)", "blocks 1-2\n(78% of parameters)"]
damage = [48, 52]
left.bar(damage_labels, damage, color=["#1f5fa8", "#999999"], width=0.55)
for index, value in enumerate(damage):
    left.text(index, value + 1.5, f"{value}%", ha="center", va="bottom",
              fontsize=11, fontweight="bold")
left.set_ylim(0, 62)
left.set_ylabel("share of quantisation damage (%)")
left.set_title("Damage is concentrated")
left.grid(axis="y", alpha=0.18)

size_labels = ["uniform\nternary", "block 0\nat 4 bits"]
sizes = [7.44, 7.62]
right.bar(size_labels, sizes, color=["#999999", "#1f5fa8"], width=0.55)
for index, value in enumerate(sizes):
    right.text(index, value + 0.02, f"{value:.2f} MB", ha="center", va="bottom",
               fontsize=11, fontweight="bold")
right.annotate("+0.18 MB", xy=(0.5, 7.53), ha="center", fontsize=10, color="#333333")
right.set_ylim(7.0, 7.8)
right.set_ylabel("file size (MB)")
right.set_title("The fix is cheap")
right.grid(axis="y", alpha=0.18)

fig.suptitle("Sensitivity-guided bit allocation: 48% of the damage for 0.18 MB", fontsize=11)
fig.tight_layout()
out = Path(__file__).with_name("damage.png")
fig.savefig(out, dpi=170)
print("wrote", out)
