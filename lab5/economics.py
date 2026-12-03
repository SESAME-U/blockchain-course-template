"""Lab 5: the economics of Bitcoin, as code (starter).

All amounts are integers in satoshis. Probabilities are floats.
"""
from __future__ import annotations

import math

COIN = 100_000_000
HALVING_INTERVAL = 210_000
INITIAL_SUBSIDY = 50 * COIN
BLOCKS_PER_HOUR = 6  # one block every 10 minutes, on average


# Step 4: issuance
def subsidy(height: int, interval: int = HALVING_INTERVAL) -> int:
    """New coins in the block at `height`. Halves every `interval` blocks, by a right shift, as Bitcoin Core does.

    After 64 halvings the shift would be undefined in C++, so Core returns 0 explicitly.
    """
    # TODO Step 4: INITIAL_SUBSIDY >> (height // interval), and 0 from 64 halvings on
    raise NotImplementedError


def supply_at(height: int, interval: int = HALVING_INTERVAL) -> int:
    """Total subsidy of blocks 0..height inclusive. One loop per era, not per block."""
    # TODO Step 4: one loop per era: (blocks of the era up to height) * subsidy
    raise NotImplementedError


def max_supply(interval: int = HALVING_INTERVAL) -> int:
    """Every satoshi that will ever be issued. Slightly under 21 million BTC: the shift rounds down."""
    # TODO Step 4: supply_at a height past the last era
    raise NotImplementedError


def halving_heights(interval: int = HALVING_INTERVAL) -> list[int]:
    """First height of every era with a non-zero subsidy: 0, 210000, 420000, ..."""
    heights, era = [], 0
    while subsidy(era * interval, interval) > 0:
        heights.append(era * interval)
        era += 1
    return heights


# Step 4: a miner's luck
def expected_blocks(share: float, hours: float) -> float:
    """Blocks a miner with this share of the hash rate finds on average in `hours`."""
    # TODO Step 4: share * BLOCKS_PER_HOUR * hours
    raise NotImplementedError


def prob_no_block(share: float, hours: float) -> float:
    """Chance of finding no block at all in `hours`. Blocks arrive as a Poisson process: P(0) = e^-lambda."""
    # TODO Step 4: Poisson: e to the minus expected blocks
    raise NotImplementedError


def attacker_success(q: float, z: int) -> float:
    """Chance an attacker with share q of the hash rate ever catches up from z blocks behind.

    Section 11 of the Bitcoin whitepaper: the attacker's progress while the honest chain adds z blocks is
    Poisson with mean lambda = z * q / p; from there it catches up with probability (q/p)^(z - k).
    """
    # TODO Step 4: the formula from section 11 of the whitepaper
    raise NotImplementedError


# Step 6 (stretch): Bitcoin's real retarget
RETARGET_BLOCKS = 2016
TARGET_TIMESPAN = RETARGET_BLOCKS * 600  # two weeks, in seconds


def next_target(prev_target: int, actual_timespan: int, max_target: int) -> int:
    """New target after a 2016-block window. The timespan is clamped to [T/4, 4T]; the result never exceeds max_target."""
    # TODO Step 6 (stretch)
    raise NotImplementedError
