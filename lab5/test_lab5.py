"""Tests for Lab 5.

Core tests:      pytest -q lab5 -m "not stretch"
Everything:      pytest -q lab5
"""
import math

import pytest

from economics import (COIN, attacker_success, expected_blocks, halving_heights, max_supply, next_target,
                       prob_no_block, subsidy, supply_at, TARGET_TIMESPAN)
from header import (BLOCK_840000_HASH, BLOCK_840000_RAW, GENESIS, GENESIS_HASH, bits_to_target, block_hash,
                    difficulty, header_from_rpc, meets_pow, mine_header, parse_header, serialize_header,
                    target_to_bits)


# Step 1: the header
def test_genesis_header_is_80_bytes_and_hashes_to_the_genesis_hash():
    raw = serialize_header(GENESIS)
    assert len(raw) == 80
    assert block_hash(raw) == GENESIS_HASH


def test_integers_are_little_endian_and_hashes_reversed():
    raw = serialize_header(GENESIS)
    assert raw[:4] == b"\x01\x00\x00\x00"
    assert raw[36:68] == bytes.fromhex(GENESIS["merkle_root"])[::-1]
    assert raw[72:76] == bytes.fromhex("ffff001d")


def test_parse_block_840000():
    h = parse_header(BLOCK_840000_RAW)
    assert h["bits"] == 0x17034219 and h["time"] == 1713571767 and h["nonce"] == 3932395645
    assert h["prev_hash"].startswith("0000000000000000000172014ba58d66")
    assert serialize_header(h) == BLOCK_840000_RAW
    assert block_hash(BLOCK_840000_RAW) == BLOCK_840000_HASH


def test_parse_refuses_wrong_length():
    with pytest.raises(ValueError):
        parse_header(BLOCK_840000_RAW[:79])


# Step 2: targets and difficulty
def test_bits_to_target_known_values():
    assert bits_to_target(0x1D00FFFF) == 0xFFFF << 208
    assert bits_to_target(0x17034219) == 0x034219 << (8 * (0x17 - 3))
    assert bits_to_target(0x02008000) == 0x80


def test_target_to_bits_round_trips_and_handles_the_sign_bit():
    for bits in (0x1D00FFFF, 0x17034219, 0x207FFFFF):
        assert target_to_bits(bits_to_target(bits)) == bits
    assert target_to_bits(0x80) == 0x02008000  # 0x80 would look negative as a mantissa


def test_difficulty_of_real_blocks():
    assert difficulty(0x1D00FFFF) == 1.0
    assert round(difficulty(0x17034219)) == 86_388_558_925_171


def test_pow_check_on_real_and_tampered_headers():
    assert meets_pow(BLOCK_840000_RAW)
    assert meets_pow(serialize_header(GENESIS))
    tampered = serialize_header({**parse_header(BLOCK_840000_RAW), "nonce": 0})
    assert not meets_pow(tampered)


def test_pow_boundary_is_less_than_or_equal(monkeypatch):
    """Bitcoin accepts a hash EQUAL to the target: CheckProofOfWork rejects only hash > target."""
    import header
    raw = serialize_header(GENESIS)
    h = int(block_hash(raw), 16)
    monkeypatch.setattr(header, "bits_to_target", lambda bits: h)
    assert header.meets_pow(raw)
    monkeypatch.setattr(header, "bits_to_target", lambda bits: h - 1)
    assert not header.meets_pow(raw)


# Step 3: mine, and check a real node
def test_mine_an_easy_header():
    h = mine_header({**GENESIS, "bits": 0x1F00FFFF, "nonce": 0})
    raw = serialize_header(h)
    assert meets_pow(raw) and int(block_hash(raw), 16) <= bits_to_target(0x1F00FFFF)
    assert all(not meets_pow(serialize_header({**h, "nonce": n})) for n in range(h["nonce"]))  # the FIRST one
    assert mine_header({**GENESIS, "bits": 0x2100FFFF, "nonce": 99})["nonce"] == 0  # every hash passes: nonce 0 wins


def test_regtest_headers_rebuild_and_meet_their_target(node):
    rpc = node.rpc()
    for height in (1, 75, 151):
        info = rpc.getblockheader(rpc.getblockhash(height))
        raw = serialize_header(header_from_rpc(info))
        assert block_hash(raw) == info["hash"]
        assert meets_pow(raw)
    assert difficulty(0x207FFFFF) == pytest.approx(float(info["difficulty"]), rel=1e-12)


# Step 4: issuance and luck
def test_subsidy_halves_by_shift():
    assert subsidy(0) == 50 * COIN
    assert subsidy(209_999) == 50 * COIN and subsidy(210_000) == 25 * COIN
    assert subsidy(840_000) == 312_500_000                     # 3.125 BTC since April 2024
    assert subsidy(32 * 210_000) == 1 and subsidy(33 * 210_000) == 0
    assert subsidy(64 * 210_000) == 0 and subsidy(10**9) == 0


def test_supply_and_the_21_million_cap():
    assert supply_at(209_999) == 210_000 * 50 * COIN
    assert supply_at(209_999) + 25 * COIN == supply_at(210_000)
    assert max_supply() == 2_099_999_997_690_000              # 2,310,000 sats short of 21 million BTC
    assert halving_heights()[:3] == [0, 210_000, 420_000] and len(halving_heights()) == 33


def test_regtest_halves_every_150_blocks(node):
    rpc = node.rpc()
    for height in (149, 150):
        block = rpc.getblock(rpc.getblockhash(height), 2)
        coinbase_value = sum(round(o["value"] * COIN) for o in block["tx"][0]["vout"])
        assert coinbase_value == subsidy(height, interval=150)
    assert supply_at(150, interval=150) == 150 * 50 * COIN + 25 * COIN


def test_a_four_percent_miner():
    assert expected_blocks(0.04, 24) == pytest.approx(5.76)
    assert prob_no_block(0.04, 24) == pytest.approx(math.exp(-5.76))
    assert prob_no_block(0.04, 24) < 0.0032 < prob_no_block(0.04, 23)


@pytest.mark.parametrize("q,z,expected", [(0.1, 0, 1.0), (0.1, 1, 0.2045873), (0.1, 5, 0.0009137),
                                          (0.1, 6, 0.0002428), (0.3, 5, 0.1773523), (0.3, 10, 0.0416605)])
def test_attacker_success_matches_the_whitepaper(q, z, expected):
    assert attacker_success(q, z) == pytest.approx(expected, abs=5e-8)


def test_majority_attacker_always_wins():
    assert attacker_success(0.5, 100) == 1.0 and attacker_success(0.6, 6) == 1.0


# Step 6 (stretch): Bitcoin's retarget
def MAX():
    return bits_to_target(0x1D00FFFF)


@pytest.mark.stretch
def test_retarget_scales_with_the_timespan():
    t = bits_to_target(0x17034219)
    assert next_target(t, TARGET_TIMESPAN, MAX()) == t
    assert next_target(t, TARGET_TIMESPAN // 2, MAX()) == t // 2          # blocks twice too fast: twice as hard


@pytest.mark.stretch
def test_retarget_is_clamped_to_four_times():
    t = bits_to_target(0x17034219)
    assert next_target(t, 1, MAX()) == t // 4
    assert next_target(t, TARGET_TIMESPAN * 100, MAX()) == t * 4


@pytest.mark.stretch
def test_retarget_never_goes_easier_than_difficulty_one():
    assert next_target(MAX(), TARGET_TIMESPAN * 4, MAX()) == MAX()
