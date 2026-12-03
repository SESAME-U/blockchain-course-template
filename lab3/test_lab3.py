"""Tests for Lab 3.

Core tests:      pytest -q lab3 -m "not stretch"
Everything:      pytest -q lab3
"""
import copy

import pytest
from ecdsa import SECP256k1, SigningKey

from blockchain import (
    COINBASE,
    REWARD,
    Block,
    Blockchain,
    coinbase,
    first_invalid_index,
    next_difficulty,
    target,
    total_work,
)
from node import create_app
from transactions import address, make_transaction, public_key_hex, sign_transaction

BITS = 8  # fast tests: about 256 attempts per block
T0 = 1_767_225_600
IMEN = SigningKey.from_secret_exponent(0x1111, curve=SECP256k1)
SAMI = SigningKey.from_secret_exponent(0x2222, curve=SECP256k1)
MALLORY = SigningKey.from_secret_exponent(0x3333, curve=SECP256k1)
addr = lambda sk: address(public_key_hex(sk))


def chain_of(n, bits=BITS, miner="m", min_bits=BITS):
    bc = Blockchain(min_bits=min_bits)
    for i in range(n):
        bc.mine_block(miner, timestamp=T0 + 600 * i, bits=bits)
    return bc


def remine(bc, start):
    """Re-mine blocks from `start` on, so the attacker's chain is self-consistent."""
    for i in range(start, len(bc.chain)):
        b = bc.chain[i]
        b.previous_hash = bc.chain[i - 1].hash
        b.mine()


# Step 1: Proof of Work
def test_target_halves_with_each_bit():
    assert target(9) * 2 == target(8)


def test_mined_block_meets_its_target():
    b = Block(1, T0, [coinbase("m", 1)], "0" * 64, BITS)
    attempts = b.mine()
    assert attempts >= 1 and b.meets_target()
    assert int(b.hash, 16) < 2 ** (256 - BITS)


def test_target_boundary_is_strict():
    b = Block(1, T0, [], "0" * 64, BITS)
    b.hash = f"{target(BITS) - 1:064x}"
    assert b.meets_target()
    b.hash = f"{target(BITS):064x}"
    assert not b.meets_target()
    b.hash = f"{target(BITS) + 1:064x}"
    assert not b.meets_target()


def test_work_is_two_to_the_bits():
    assert Block(1, T0, [], "0" * 64, 12).work() == 4096


def test_header_commits_to_bits_and_nonce():
    b = Block(1, T0, [coinbase("m", 1)], "0" * 64, BITS)
    assert {"difficulty_bits", "nonce"} <= set(b.header())
    h = b.compute_hash()
    b.nonce += 1
    assert b.compute_hash() != h


# Step 2: validation
def test_fresh_mined_chain_is_valid():
    assert first_invalid_index(chain_of(3).chain, BITS) is None


def test_block_below_network_minimum_is_rejected():
    bc = chain_of(2, bits=BITS)
    assert first_invalid_index(bc.chain, BITS + 4) == 1


def test_claimed_hash_without_work_is_rejected():
    bc = chain_of(2)
    b = bc.chain[2]
    b.nonce += 1
    b.hash = "0" * 64  # claims a perfect hash it didn't compute
    assert first_invalid_index(bc.chain, BITS) == 2


def test_unmined_block_is_rejected():
    bc = chain_of(1)
    b = Block(2, T0 + 600, [coinbase("m", 2)], bc.last_block.hash, BITS)
    while b.meets_target():  # make sure this nonce does NOT meet the target
        b.nonce += 1
        b.hash = b.compute_hash()
    bc.chain.append(b)
    assert first_invalid_index(bc.chain, BITS) == 2


@pytest.mark.parametrize("case", ["wrong_index", "broken_link", "stale_merkle_root"])
def test_earlier_rules_hold_even_after_re_mining(case):
    """Re-mining makes the hash valid again; the other rules must still catch the edit."""
    bc = chain_of(3)
    b = bc.chain[2]
    if case == "wrong_index":
        b.index = 7
    elif case == "broken_link":
        b.previous_hash = "ab" * 32
    else:
        b.transactions[0]["recipient"] = "mallory"  # merkle_root left as it was
    b.mine()
    if case != "broken_link":
        remine(bc, 3)
    assert first_invalid_index(bc.chain, BITS) == 2


@pytest.mark.parametrize("case", ["missing", "two", "not_first", "fake_sender", "too_big", "wrong_height", "signed"])
def test_coinbase_rules(case):
    bc = chain_of(1)
    pay = make_transaction(IMEN, addr(SAMI), 5, 0)
    cb = coinbase("m", 2)
    txs = {
        "missing": [pay],
        "two": [cb, coinbase("m", 2)],
        "not_first": [pay, cb],
        "fake_sender": [dict(cb, sender="mallory")],
        "too_big": [dict(cb, amount=REWARD * 1000)],
        "wrong_height": [dict(cb, tx_nonce=99)],
        "signed": [dict(cb, signature="00" * 64)],
    }[case]
    b = Block(2, T0 + 600, txs, bc.last_block.hash, BITS)
    b.mine()
    bc.chain.append(b)
    assert first_invalid_index(bc.chain, BITS) == 2


def test_lab2_rules_still_hold_signature_and_replay():
    bc = chain_of(1)
    forged = {"sender": public_key_hex(IMEN), "recipient": addr(MALLORY), "amount": 9, "tx_nonce": 0}
    forged["signature"] = sign_transaction(forged, MALLORY)
    b = Block(2, T0 + 600, [coinbase("m", 2), forged], bc.last_block.hash, BITS)
    b.mine()
    bc.chain.append(b)
    assert first_invalid_index(bc.chain, BITS) == 2

    bc = chain_of(0)
    pay = make_transaction(IMEN, addr(SAMI), 5, 0)
    bc.add_transaction(pay)
    bc.mine_block("m", timestamp=T0, bits=BITS)
    b = Block(2, T0 + 600, [coinbase("m", 2), pay], bc.last_block.hash, BITS)
    b.mine()
    bc.chain.append(b)
    assert first_invalid_index(bc.chain, BITS) == 2


# Step 3: mempool and mining
def test_mempool_refuses_bad_signature_and_replay():
    bc = chain_of(0)
    pay = make_transaction(IMEN, addr(SAMI), 5, 0)
    bad = dict(pay, amount=500)
    with pytest.raises(ValueError, match="signature"):
        bc.add_transaction(bad)
    bc.add_transaction(pay)
    with pytest.raises(ValueError, match="replayed"):
        bc.add_transaction(dict(pay))


def test_mine_block_includes_coinbase_and_mempool_then_clears_it():
    bc = chain_of(0)
    bc.add_transaction(make_transaction(IMEN, addr(SAMI), 5, 0))
    b = bc.mine_block("alice-miner", timestamp=T0, bits=BITS)
    assert b.transactions[0]["sender"] == COINBASE and b.transactions[0]["recipient"] == "alice-miner"
    assert len(b.transactions) == 2 and bc.mempool == []
    assert first_invalid_index(bc.chain, BITS) is None


# Step 4: fork choice
def test_total_work_sums_block_work():
    bc = chain_of(3, bits=BITS)
    assert total_work(bc.chain) == 3 * 2 ** BITS


def test_more_work_replaces_equal_work_does_not():
    mine3, theirs3, theirs4 = chain_of(3, miner="a"), chain_of(3, miner="b"), chain_of(4, miner="b")
    assert not mine3.replace_chain(theirs3.chain)
    assert mine3.replace_chain(theirs4.chain)
    assert mine3.last_block.hash == theirs4.last_block.hash


def test_less_work_does_not_replace():
    mine = chain_of(4)
    assert not mine.replace_chain(chain_of(2).chain)


def test_most_work_beats_longest():
    long_easy = chain_of(3, bits=BITS)          # work 3 * 256 = 768
    short_hard = chain_of(2, bits=BITS + 2)     # work 2 * 1024 = 2048
    assert long_easy.replace_chain(short_hard.chain)
    assert not short_hard.replace_chain(chain_of(3, bits=BITS).chain)


def test_invalid_chain_is_refused_even_with_more_work():
    mine = chain_of(2)
    theirs = chain_of(5)
    theirs.chain[3].transactions[0]["amount"] = 10_000   # pay itself more
    theirs.chain[3].merkle_root = Block(0, 0, theirs.chain[3].transactions, "", 0).merkle_root
    remine(theirs, 3)
    assert not mine.replace_chain(theirs.chain)
    assert len(mine.chain) == 3


def test_majority_attacker_double_spend_succeeds():
    honest = chain_of(1)
    attacker = copy.deepcopy(honest)
    honest.add_transaction(make_transaction(MALLORY, addr(SAMI), 30, 0))
    for i in range(3):
        honest.mine_block("h", timestamp=T0 + 1000 + i, bits=BITS)
    attacker.add_transaction(make_transaction(MALLORY, addr(MALLORY), 30, 0))
    for i in range(4):
        attacker.mine_block("x", timestamp=T0 + 2000 + i, bits=BITS)
    assert honest.replace_chain(attacker.chain)
    recipients = [tx["recipient"] for b in honest.chain for tx in b.transactions[1:]]
    assert recipients == [addr(MALLORY)]


# Step 5: the node over HTTP
def make_network():
    apps = {name: create_app(Blockchain(min_bits=BITS), fetch_chain=lambda url: clients[url].get("/chain").get_json()["blocks"])
            for name in ("http://a", "http://b", "http://c")}
    clients = {name: app.test_client() for name, app in apps.items()}
    for name, c in clients.items():
        c.post("/nodes/register", json={"nodes": [n for n in clients if n != name]})
    return clients


def test_chain_endpoint_reports_length_and_work():
    c = make_network()["http://a"]
    c.post("/mine", json={"miner": "a"})
    body = c.get("/chain").get_json()
    assert body["length"] == 2 and body["work"] == 2 ** BITS and len(body["blocks"]) == 2


def test_transactions_endpoint_accepts_and_refuses():
    c = make_network()["http://a"]
    good = make_transaction(IMEN, addr(SAMI), 5, 0)
    assert c.post("/transactions", json=good).status_code == 201
    assert c.post("/transactions", json=dict(good, amount=6)).status_code == 400


def test_resolve_spreads_the_most_work_chain():
    net = make_network()
    net["http://a"].post("/mine", json={"miner": "a"})
    net["http://a"].post("/mine", json={"miner": "a"})
    net["http://b"].post("/mine", json={"miner": "b"})
    for c in net.values():
        c.get("/nodes/resolve")
    heads = {c.get("/chain").get_json()["head"] for c in net.values()}
    assert len(heads) == 1
    assert net["http://b"].get("/chain").get_json()["length"] == 3


def test_resolve_survives_an_unreachable_peer():
    net = make_network()
    net["http://a"].post("/nodes/register", json={"nodes": ["http://down"]})
    r = net["http://a"].get("/nodes/resolve")
    assert r.status_code == 200 and r.get_json()["replaced"] is False


# Step 6 (stretch): difficulty retargeting
def _timed_chain(gaps, bits=BITS):
    bc = Blockchain(min_bits=BITS)
    t = T0
    for g in gaps:
        t += g
        bc.mine_block("m", timestamp=t, bits=bits)
    return bc.chain


@pytest.mark.stretch
def test_retarget_up_when_blocks_are_too_fast():
    assert next_difficulty(_timed_chain([10] * 5), window=4, target_seconds=60, min_bits=BITS) == BITS + 1


@pytest.mark.stretch
def test_retarget_down_when_too_slow_but_never_below_minimum():
    assert next_difficulty(_timed_chain([600] * 5, bits=BITS + 3), 4, 60, BITS) == BITS + 2
    assert next_difficulty(_timed_chain([600] * 5, bits=BITS), 4, 60, BITS) == BITS


@pytest.mark.stretch
def test_retarget_waits_for_a_full_window():
    assert next_difficulty(_timed_chain([10] * 3), 4, 60, BITS) == BITS
