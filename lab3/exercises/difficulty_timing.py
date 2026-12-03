"""Exercise 1: how mining time grows with difficulty.

Mines SAMPLES blocks at each difficulty, prints average attempts and seconds, and saves a plot.
Run with: python lab3/exercises/difficulty_timing.py
"""
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from blockchain import Block, coinbase  # noqa: E402

SAMPLES = 20
BITS = range(8, 19, 2)

rows = []
print(f"{'bits':>4} {'expected attempts':>18} {'avg attempts':>13} {'avg seconds':>12}")
for bits in BITS:
    attempts, seconds = [], []
    for s in range(SAMPLES):
        b = Block(1, 1_767_225_600 + s, [coinbase("timing", 1)], "0" * 64, bits)
        t = time.perf_counter()
        attempts.append(b.mine())
        seconds.append(time.perf_counter() - t)
    rows.append((bits, statistics.mean(attempts), statistics.mean(seconds)))
    print(f"{bits:>4} {2**bits:>18,} {rows[-1][1]:>13,.0f} {rows[-1][2]:>12.3f}")

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.semilogy([r[0] for r in rows], [r[2] for r in rows], marker="o")
    ax.set_xlabel("difficulty (bits)")
    ax.set_ylabel("average seconds per block (log scale)")
    ax.set_title("Each extra bit doubles the expected work")
    ax.grid(True, which="both", alpha=0.3)
    out = Path(__file__).with_name("difficulty_timing.png")
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print(f"plot saved to {out}")
except ImportError:
    print("matplotlib not installed: no plot")
