"""Exercise 1: plot Bitcoin's supply and block subsidy against block height.

Run with: python lab5/exercises/issuance.py      (needs your economics.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from economics import COIN, halving_heights, max_supply, subsidy, supply_at  # noqa: E402

heights = list(range(0, 33 * 210_000, 21_000))
supply = [supply_at(h) / COIN / 1e6 for h in heights]
reward = [subsidy(h) / COIN for h in heights]
for h in halving_heights()[:8]:
    print(f"block {h:>9,}: supply {supply_at(h) / COIN:>17,.8f} BTC, subsidy {subsidy(h) / COIN} BTC")
print(f"cap: {max_supply() / COIN:,.8f} BTC")

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.plot(heights, supply, color="#023E9A", label="coins issued (millions of BTC)")
    ax1.set_xlabel("block height")
    ax1.set_ylabel("millions of BTC issued")
    ax1.axhline(21, color="#5F677B", linestyle=":", linewidth=1)
    ax2 = ax1.twinx()
    ax2.step(heights, reward, where="post", color="#1E8F8A", label="subsidy per block (BTC)")
    ax2.set_ylabel("subsidy per block (BTC)")
    ax1.set_title("Bitcoin issuance: halving every 210,000 blocks")
    fig.legend(loc="center right", bbox_to_anchor=(0.88, 0.5))
    fig.tight_layout()
    out = Path(__file__).with_name("issuance.png")
    fig.savefig(out, dpi=150)
    print(f"plot saved to {out}")
except ImportError:
    print("matplotlib not installed: no plot")
