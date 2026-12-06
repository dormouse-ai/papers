"""The two measured comparisons in Count to Three.

Both figures are drawn from the numbers in the paper, not from a checkpoint: the pass
curve is the held-out cross-entropy sweep, and the equal-FLOPs panel is the two-arm BPB
comparison at 5999 steps.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

PASSES = [1, 2, 4, 8]
CE = [5.2319, 5.0165, 4.8815, 4.8424]
RELATIVE = [0.0, -4.1, -6.7, -7.4]
RESIDUAL_PASSES = [1, 2, 4]
RESIDUAL_CE = [5.3522, 5.3001, 5.3393]

HERE = Path(__file__).parent


def pass_curve() -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.7))
    ax.plot(PASSES, CE, "o-", color="#1f5fa8", linewidth=2.2, markersize=6,
            label="measured loop (pass curve)")
    ax.plot(RESIDUAL_PASSES, RESIDUAL_CE, "o--", color="#c44e52", linewidth=1.6,
            markersize=5, label="residual comparison")
    for x, y, rel in zip(PASSES[1:], CE[1:], RELATIVE[1:]):
        ax.annotate(f"{rel:+.1f}%", xy=(x, y), xytext=(0, -16),
                    textcoords="offset points", ha="center", fontsize=9,
                    color="#1f5fa8")
    ax.annotate("best at two passes", xy=(2, 5.3001), xytext=(2.15, 5.335),
                fontsize=8.5, color="#c44e52")
    ax.set_xscale("log", base=2)
    ax.set_xticks(PASSES)
    ax.set_xticklabels([str(x) for x in PASSES])
    ax.set_xlabel("passes at evaluation")
    ax.set_ylabel("held-out cross-entropy")
    ax.set_ylim(4.78, 5.56)
    ax.set_title("Each doubling of passes buys less, but never nothing")
    ax.legend(frameon=False, loc="upper right")
    ax.grid(alpha=0.18)
    fig.tight_layout()
    out = HERE / "pass_curve.png"
    fig.savefig(out, dpi=170)
    plt.close(fig)
    print("wrote", out)


def equal_flops() -> None:
    labels = ["96 distinct layers\n(1 pass)", "12 layers\n(8 passes)"]
    values = [1.487, 1.507]
    colors = ["#555555", "#1f5fa8"]
    fig, ax = plt.subplots(figsize=(5.4, 3.5))
    bars = ax.bar(labels, values, color=colors, width=0.55)
    for bar, value in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.0015, f"{value:.3f}",
                ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.annotate("", xy=(0.5, 1.507), xytext=(0.5, 1.487),
                arrowprops=dict(arrowstyle="<->", color="#333333", lw=1.1))
    ax.text(0.57, 1.498, "0.020 BPB", fontsize=9, color="#333333")
    ax.set_ylim(1.45, 1.525)
    ax.set_ylabel("held-out BPB at 5999 steps")
    ax.set_title("At equal FLOPs, stacked depth wins")
    ax.grid(axis="y", alpha=0.18)
    fig.tight_layout()
    out = HERE / "equal_flops.png"
    fig.savefig(out, dpi=170)
    plt.close(fig)
    print("wrote", out)


if __name__ == "__main__":
    pass_curve()
    equal_flops()
