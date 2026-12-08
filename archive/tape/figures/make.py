"""The length-generalisation figure: with and without a curriculum."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

lengths = [8, 16, 32, 64]
fixed = [100.0, 39.5, 0.0, None]
curriculum = [100.0, 100.0, 100.0, 82.4]

fig, ax = plt.subplots(figsize=(6.4, 3.6))
ax.plot(lengths, fixed, "o-", label="trained on length 8 only", color="#888888")
ax.plot(lengths, curriculum, "o-", label="curriculum 4-16", color="#1f77b4", linewidth=2)
ax.axvline(16, color="#cccccc", linestyle="--", linewidth=1)
ax.text(17, 20, "largest training length", color="#999999", fontsize=8)
ax.set_xscale("log", base=2)
ax.set_xticks(lengths)
ax.set_xticklabels([str(x) for x in lengths])
ax.set_xlabel("copy length at evaluation")
ax.set_ylabel("exact match (%)")
ax.set_title("A one-layer tape machine beyond its training length")
ax.set_ylim(-4, 108)
ax.legend(frameon=False, loc="lower left")
ax.grid(alpha=0.2)
fig.tight_layout()
out = Path(__file__).with_name("length_generalisation.png")
fig.savefig(out, dpi=160)
print("wrote", out)
