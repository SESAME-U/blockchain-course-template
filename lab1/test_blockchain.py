"""Tests for Lab 1.

Core tests:      pytest -q lab1 -m "not stretch"
Everything:      pytest -q lab1
"""
import json

import pytest

from blockchain import Block, Blockchain, canonical_json, sha256_hex

T0 = 1_767_225_600  # 2026-01-01 00:00:00 UTC, fixed so hashes are reproducible


def build_chain() -> Blockchain:
    bc = Blockchain()
    bc.add_block([{"from": "Imen", "to": "Sami", "amount": 50}], timestamp=T0)
    bc.add_block([{"from": "Sami", "to": "Port of Rades", "amount": 20}], timestamp=T0 + 600)
    bc.add_block([{"from": "Port of Rades", "to": "Imen", "amount": 5}], timestamp=T0 + 1200)
    return bc


# Step 2: hashing
def test_sha256_known_vector():
    assert sha256_hex(b"abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_canonical_json_ignores_key_order():
    assert canonical_json({"a": 1, "b": 2}) == canonical_json({"b": 2, "a": 1})


def test_canonical_json_has_no_whitespace():
    assert b" " not in canonical_json({"a": [1, 2], "b": {"c": 3}})


def test_one_character_changes_the_whole_hash():
    a = Block(1, T0, [{"amount": 50}], "0" * 64)
    b = Block(1, T0, [{"amount": 51}], "0" * 64)
    differing = sum(x != y for x, y in zip(a.hash, b.hash))
    assert differing > 40  # avalanche effect: most of the 64 hex digits change


def test_hash_does_not_include_itself():
    block = Block(1, T0, [], "0" * 64)
    assert "hash" not in block.contents()


# Step 3: the chain
def test_genesis_is_deterministic():
    assert Blockchain().chain[0].hash == Blockchain().chain[0].hash


def test_add_block_links_to_previous():
    bc = build_chain()
    for i in range(1, len(bc.chain)):
        assert bc.chain[i].previous_hash == bc.chain[i - 1].hash
        assert bc.chain[i].index == i


def test_fresh_chain_is_valid():
    bc = build_chain()
    assert bc.is_valid()
    assert bc.first_invalid_index() is None


# Step 4: attacks
def test_tampered_amount_is_detected_at_that_block():
    bc = build_chain()
    bc.chain[2].data[0]["amount"] = 2000
    assert not bc.is_valid()
    assert bc.first_invalid_index() == 2


def test_tamper_and_rehash_is_detected_at_next_block():
    bc = build_chain()
    bc.chain[2].data[0]["amount"] = 2000
    bc.chain[2].hash = bc.chain[2].compute_hash()  # the attacker fixes the block's own hash
    assert bc.first_invalid_index() == 3  # ...but block 3 still points to the old hash


def test_rewriting_the_last_block_goes_unnoticed():
    """Known limitation, on purpose: with no Proof of Work and no other nodes,
    an attacker who rewrites the LAST block and recomputes its hash is not caught.
    Week 3 fixes this with Proof of Work and a network of nodes."""
    bc = build_chain()
    last = bc.chain[-1]
    last.data[0]["amount"] = 5000
    last.hash = last.compute_hash()
    assert bc.is_valid()


def test_swapped_blocks_are_detected():
    bc = build_chain()
    bc.chain[1], bc.chain[2] = bc.chain[2], bc.chain[1]
    assert bc.first_invalid_index() == 1


def test_wrong_index_is_detected():
    bc = build_chain()
    bc.chain[3].index = 9
    bc.chain[3].hash = bc.chain[3].compute_hash()  # hash and links stay consistent
    assert bc.first_invalid_index() == 3


def test_modified_genesis_is_detected():
    bc = build_chain()
    bc.chain[0].data.append({"from": "nobody", "to": "attacker", "amount": 10**6})
    bc.chain[0].hash = bc.chain[0].compute_hash()
    assert bc.first_invalid_index() == 0


# Step 6 (stretch): persistence
@pytest.mark.stretch
def test_save_and_load_round_trip(tmp_path):
    bc = build_chain()
    path = tmp_path / "chain.json"
    bc.save(path)
    loaded = Blockchain.load(path)
    assert [b.hash for b in loaded.chain] == [b.hash for b in bc.chain]


@pytest.mark.stretch
def test_load_refuses_a_tampered_file(tmp_path):
    bc = build_chain()
    path = tmp_path / "chain.json"
    bc.save(path)
    records = json.loads(path.read_text())
    records[1]["data"][0]["amount"] = 9999
    path.write_text(json.dumps(records))
    with pytest.raises(ValueError, match="block 1"):
        Blockchain.load(path)
