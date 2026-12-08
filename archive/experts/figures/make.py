"""Bytes against loss at 1200 steps: dense, and with 32 delta experts."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(6.0, 3.6))
ax.scatter([4.6], [6.290], s=90, color="#888888", label="3 blocks x 12 passes (18.3M)")
ax.scatter([4.8], [6.126], s=90, color="#1f77b4", label="+ 32 delta experts (19.1M)")
ax.annotate("-0.164 loss for +4% bytes", xy=(4.8, 6.126), xytext=(4.62, 6.20),
            fontsize=9, color="#333333")
ax.set_xlabel("file size at 2 bits (MB)")
ax.set_ylabel("loss at 1200 steps")
ax.set_title("Sparsity buys capacity for bytes, not FLOPs")
ax.set_xlim(4.4, 5.0)
ax.legend(frameon=False, loc="upper right")
ax.grid(alpha=0.2)
fig.tight_layout()
out = Path(__file__).with_name("experts.png")
fig.savefig(out, dpi=160)
print("wrote", out)
