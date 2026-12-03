"""Core tests for Lab 9, step 4. Run with: pytest -q lab9"""
from fractions import Fraction

import pytest

from amm import Pool, get_amount_out, impermanent_loss, min_amount_out, price_impact, spot_price

E = 10**18

# Uniswap v2's own test vectors (UniswapV2Pair.spec.ts): swap amount, reserve in, reserve out, expected output
UNISWAP_V2 = [
    (1, 5, 10, 1662497915624478906),
    (1, 10, 5, 453305446940074565),
    (2, 5, 10, 2851015155847869602),
    (2, 10, 5, 831248957812239453),
    (1, 10, 10, 906610893880149131),
    (1, 100, 100, 987158034397061298),
    (1, 1000, 1000, 996006981039903216),
]


@pytest.mark.parametrize("amount,rin,rout,expected", UNISWAP_V2)
def test_matches_uniswap_v2(amount, rin, rout, expected):
    assert get_amount_out(amount * E, rin * E, rout * E) == expected


def test_without_fee_it_is_pure_constant_product():
    # 100 in against 1,000 / 1,000: out = 1000 * 100 / 1100 = 90.909..., rounded down
    assert get_amount_out(100, 1000, 1000, fee_bps=0) == 90


def test_rounds_down_never_up():
    assert get_amount_out(1, 3, 3, fee_bps=0) == 0


def test_never_drains_the_pool():
    assert get_amount_out(10**30 * E, 1000 * E, 1000 * E) < 1000 * E


@pytest.mark.parametrize("bad", [0, -1])
def test_refuses_a_non_positive_amount(bad):
    with pytest.raises(ValueError):
        get_amount_out(bad, 1000, 1000)


def test_refuses_an_empty_pool():
    with pytest.raises(ValueError):
        get_amount_out(1, 0, 1000)


def test_spot_price_is_the_reserve_ratio():
    assert spot_price(500_000, 250_000) == Fraction(1, 2)


def test_price_impact_depends_on_the_share_of_the_pool():
    assert price_impact(100, 1000, 7) == Fraction(1, 11)
    assert price_impact(1, 10**6, 10**6) == Fraction(1, 10**6 + 1)


def test_a_bigger_trade_gets_a_worse_average_price():
    small = get_amount_out(1_000 * E, 500_000 * E, 250_000 * E) / 1_000
    large = get_amount_out(100_000 * E, 500_000 * E, 250_000 * E) / 100_000
    assert large < small


def test_min_amount_out_applies_the_tolerance():
    assert min_amount_out(10_000, 50) == 9_950
    assert min_amount_out(10_000, 0) == 10_000


def test_swap_updates_reserves_and_k_never_falls():
    pool = Pool(1_000 * E, 1_000 * E)
    k0 = pool.k
    out = pool.swap(10 * E)
    assert pool.reserve_a == 1_010 * E and pool.reserve_b == 1_000 * E - out
    assert pool.k >= k0
    back = pool.swap(out, a_to_b=False)
    assert back < 10 * E, "a round trip loses the fee twice"
    assert pool.k >= k0


@pytest.mark.stretch
def test_impermanent_loss():
    assert impermanent_loss(1) == 0
    assert impermanent_loss(4) == pytest.approx(-0.2)
    assert impermanent_loss(Fraction(1, 4)) == pytest.approx(-0.2)
    assert impermanent_loss(2) == pytest.approx(-0.05719, abs=1e-5)


@pytest.mark.stretch
def test_impermanent_loss_refuses_nonsense():
    with pytest.raises(ValueError):
        impermanent_loss(0)
