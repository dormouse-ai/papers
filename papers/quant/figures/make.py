"""Equal file size, equal tokens: ternary with more parameters against FP4 with fewer."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

steps = [2599, 5199, 5999]
ternary = [1.7689, 1.4702, 1.3423]
fp4 = [1.9728, 1.6013, 1.4648]

fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(steps, ternary, "o-", color="#1f77b4", linewidth=2,
        label="ternary 106.5M, 32.3 MB")
ax.plot(steps, fp4, "o-", color="#c44e52", linewidth=2,
        label="FP4 70.0M, 32.1 MB")
ax.set_xlabel("optimizer steps (equal tokens both arms)")
ax.set_ylabel("held-out BPB")
ax.set_title("At equal file size, two bits with more weights wins")
ax.legend(frameon=False)
ax.grid(alpha=0.2)
fig.tight_layout()
out = Path(__file__).with_name("ternary_vs_fp4.png")
fig.savefig(out, dpi=160)
print("wrote", out)
