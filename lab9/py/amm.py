"""Lab 9, step 4: a constant-product AMM by hand (x * y = k), in integers, exactly as the contracts do it.

Run the report:  python lab9/py/amm.py
Run the tests:   pytest -q lab9

Amounts are integers in the token's smallest unit (18 decimals), never floats: a contract has no floats,
and a float rounding error in a price is money.
"""
from fractions import Fraction

FEE_BPS = 30          # 0.30 %, Uniswap v2's fee, paid to the liquidity providers
UNIT = 10**18          # one whole token


# Step 4 ------------------------------------------------------------------------------------------
def get_amount_out(amount_in: int, reserve_in: int, reserve_out: int, fee_bps: int = FEE_BPS) -> int:
    """How much comes out of the pool for `amount_in`, after the fee. Rounds down, like the contract.

    The fee is taken from the input; the rest must keep (reserve_in + in_after_fee) * (reserve_out - out) >= k.
    Raise ValueError for a non-positive amount or an empty pool.
    """
    raise NotImplementedError("TODO")


def spot_price(reserve_in: int, reserve_out: int) -> Fraction:
    """The marginal price of the input token, in output tokens: what a tiny trade would get per unit."""
    return Fraction(reserve_out, reserve_in)


def price_impact(amount_in: int, reserve_in: int, reserve_out: int) -> Fraction:
    """How much worse than the spot price the trade executes, fee excluded, as a fraction (0.05 = 5 %).

    It depends only on the trade's size against the pool: amount_in / (reserve_in + amount_in).
    """
    raise NotImplementedError("TODO")


def min_amount_out(quoted: int, slippage_bps: int) -> int:
    """The least a user accepts: the quote minus their slippage tolerance. Passed to the router so a
    front-runner who moves the price further than that makes the swap revert instead."""
    raise NotImplementedError("TODO")


class Pool:
    """Two reserves and the rule x * y = k. swap() moves them; k may only grow (the fee stays inside)."""

    def __init__(self, reserve_a: int, reserve_b: int, fee_bps: int = FEE_BPS):
        self.reserve_a, self.reserve_b, self.fee_bps = reserve_a, reserve_b, fee_bps

    @property
    def k(self) -> int:
        return self.reserve_a * self.reserve_b

    def swap(self, amount_in: int, a_to_b: bool = True) -> int:
        """Sell `amount_in` of A for B (or B for A), update both reserves, return the amount out."""
        raise NotImplementedError("TODO")


# Stretch -----------------------------------------------------------------------------------------
def impermanent_loss(price_ratio: Fraction) -> float:
    """A liquidity provider's loss against simply holding, when the price moves by `price_ratio`
    (2 means the price doubled): 2 * sqrt(r) / (1 + r) - 1. Always <= 0, zero only when r == 1."""
    raise NotImplementedError("TODO")


def report() -> None:
    """A TTT/USDC pool with 500,000 TTT and 250,000 USDC: what do three trade sizes really get?"""
    reserve_ttt, reserve_usd = 500_000 * UNIT, 250_000 * UNIT
    print(f"pool: {reserve_ttt // UNIT:,} TTT / {reserve_usd // UNIT:,} USDC, spot {float(spot_price(reserve_ttt, reserve_usd)):.4f} USDC per TTT")
    print(f"{'sell TTT':>10} {'share of pool':>14} {'USDC out':>14} {'avg price':>10} {'impact':>8} {'min out @0.5%':>14}")
    for whole in (1_000, 25_000, 100_000):
        amount = whole * UNIT
        out = get_amount_out(amount, reserve_ttt, reserve_usd)
        print(f"{whole:>10,} {whole / (reserve_ttt // UNIT):>13.1%} {out / UNIT:>14,.2f} {out / amount:>10.4f}"
              f" {float(price_impact(amount, reserve_ttt, reserve_usd)):>8.2%} {min_amount_out(out, 50) / UNIT:>14,.2f}")


if __name__ == "__main__":
    report()
