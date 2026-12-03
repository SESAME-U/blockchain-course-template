"""Tests for Lab 2.

Core tests:      pytest -q lab2 -m "not stretch"
Everything:      pytest -q lab2
"""
import hashlib
import json
import math
from pathlib import Path

import pytest
from ecdsa import SECP256k1, SigningKey
from ecdsa.util import sigencode_string

import nonce_reuse
from blockchain import Blockchain
from merkle import EMPTY_ROOT, merkle_proof, merkle_root, verify_proof
from transactions import (
    address,
    make_transaction,
    public_key_hex,
    sign_transaction,
    txid,
    verify_transaction,
)

T0 = 1_767_225_600  # 2026-01-01 00:00:00 UTC
# Fixed keys so every run, on every machine, produces the same transactions.
IMEN = SigningKey.from_secret_exponent(0x1111, curve=SECP256k1)
SAMI = SigningKey.from_secret_exponent(0x2222, curve=SECP256k1)
MALLORY = SigningKey.from_secret_exponent(0x3333, curve=SECP256k1)


def addr(sk):
    return address(public_key_hex(sk))


def build_chain() -> Blockchain:
    bc = Blockchain()
    bc.add_block([make_transaction(IMEN, addr(SAMI), 50, 0), make_transaction(SAMI, addr(IMEN), 5, 0)], timestamp=T0)
    bc.add_block([make_transaction(SAMI, addr(IMEN), 20, 1)], timestamp=T0 + 600)
    return bc


def leaves(n):
    return [hashlib.sha256(str(i).encode()).hexdigest() for i in range(n)]


# Step 1: keys and addresses
def test_public_key_is_compressed():
    pk = public_key_hex(IMEN)
    assert len(pk) == 66 and pk[:2] in ("02", "03")


def test_address_is_first_20_bytes_of_sha256():
    pk = public_key_hex(IMEN)
    assert address(pk) == hashlib.sha256(bytes.fromhex(pk)).digest()[:20].hex()


# Step 2: signing and verifying
def test_valid_signature_verifies():
    assert verify_transaction(make_transaction(IMEN, addr(SAMI), 50, 0))


def test_changed_amount_breaks_signature():
    tx = make_transaction(IMEN, addr(SAMI), 50, 0)
    tx["amount"] = 5000
    assert not verify_transaction(tx)


def test_mallory_cannot_sign_for_imen():
    tx = {"sender": public_key_hex(IMEN), "recipient": addr(MALLORY), "amount": 50, "tx_nonce": 0}
    tx["signature"] = sign_transaction(tx, MALLORY)
    assert not verify_transaction(tx)


def test_garbage_signature_returns_false_without_crashing():
    tx = make_transaction(IMEN, addr(SAMI), 50, 0)
    tx["signature"] = "zz" * 64
    assert verify_transaction(tx) is False


def test_signing_is_deterministic():
    tx = {"sender": public_key_hex(IMEN), "recipient": addr(SAMI), "amount": 50, "tx_nonce": 0}
    assert sign_transaction(tx, IMEN) == sign_transaction(tx, IMEN)


# Step 3: Merkle trees
def test_root_of_empty_and_single():
    assert merkle_root([]) == EMPTY_ROOT
    one = leaves(1)
    assert merkle_root(one) == one[0]


def test_root_of_three_leaves_duplicates_the_last():
    a, b, c = (bytes.fromhex(x) for x in leaves(3))
    h = lambda x, y: hashlib.sha256(x + y).digest()
    assert merkle_root(leaves(3)) == h(h(a, b), h(c, c)).hex()


def test_every_leaf_has_a_valid_proof():
    for n in range(1, 10):
        ls = leaves(n)
        root = merkle_root(ls)
        for i in range(n):
            assert verify_proof(ls[i], merkle_proof(ls, i), root), (n, i)


def test_proof_fails_for_wrong_leaf_or_tampered_sibling():
    ls = leaves(8)
    root = merkle_root(ls)
    proof = merkle_proof(ls, 3)
    assert not verify_proof(ls[4], proof, root)
    bad = [("00" * 32, proof[0][1])] + proof[1:]
    assert not verify_proof(ls[3], bad, root)


def test_proof_size_is_logarithmic():
    assert len(merkle_proof(leaves(1000), 0)) == math.ceil(math.log2(1000))  # 10 hashes


# Step 4: the chain
def test_header_commits_to_transactions_only_through_the_root():
    block = build_chain().chain[1]
    assert set(block.header()) == {"index", "timestamp", "previous_hash", "merkle_root", "nonce"}


def test_fresh_chain_is_valid():
    assert build_chain().is_valid()


def test_add_block_rejects_a_forged_signature():
    bc = build_chain()
    forged = {"sender": public_key_hex(IMEN), "recipient": addr(MALLORY), "amount": 999, "tx_nonce": 7}
    forged["signature"] = sign_transaction(forged, MALLORY)
    with pytest.raises(ValueError, match="signature"):
        bc.add_block([forged], timestamp=T0 + 1200)


def test_tampered_amount_is_caught_by_the_merkle_root():
    bc = build_chain()
    bc.chain[1].transactions[0]["amount"] = 5000
    assert bc.first_invalid_index() == 1


def test_recomputing_root_and_hash_does_not_save_the_attacker():
    bc = build_chain()
    blk = bc.chain[1]
    blk.transactions[0]["amount"] = 5000
    blk.merkle_root = blk.compute_merkle_root()
    blk.hash = blk.compute_hash()
    bc.chain[2].previous_hash = blk.hash
    bc.chain[2].hash = bc.chain[2].compute_hash()
    assert bc.first_invalid_index() == 1  # the signature still gives it away


def test_swapping_transaction_order_changes_the_root():
    bc = build_chain()
    blk = bc.chain[1]
    blk.transactions.reverse()
    assert bc.first_invalid_index() == 1


def test_add_block_rejects_a_replayed_transaction():
    bc = build_chain()
    replay = dict(bc.chain[1].transactions[0])
    with pytest.raises(ValueError, match="replayed"):
        bc.add_block([replay], timestamp=T0 + 1200)


def test_validation_catches_a_duplicate_transaction():
    bc = build_chain()
    blk = bc.chain[2]
    blk.transactions.append(dict(bc.chain[1].transactions[0]))
    blk.merkle_root = blk.compute_merkle_root()
    blk.hash = blk.compute_hash()
    assert bc.first_invalid_index() == 2


def test_malleated_replay_is_refused():
    """ECDSA signatures are malleable: (r, n - s) is also valid. A txid-only replay check misses it."""
    bc = build_chain()
    original = bc.chain[1].transactions[0]
    r, s = nonce_reuse.split_signature(original["signature"])
    twin = dict(original, signature=(r.to_bytes(32, "big") + (SECP256k1.order - s).to_bytes(32, "big")).hex())
    assert verify_transaction(twin) and txid(twin) != txid(original)
    with pytest.raises(ValueError, match="replayed"):
        bc.add_block([twin], timestamp=T0 + 1200)


@pytest.mark.parametrize("attack, expected", [("index", 2), ("link", 2), ("stored_hash", 1), ("genesis", 0)])
def test_lab1_rules_still_hold(attack, expected):
    bc = build_chain()
    if attack == "index":
        bc.chain[2].index = 9
        bc.chain[2].hash = bc.chain[2].compute_hash()
    elif attack == "link":
        bc.chain[2].previous_hash = "ab" * 32
        bc.chain[2].hash = bc.chain[2].compute_hash()
    elif attack == "stored_hash":
        bc.chain[1].hash = "cd" * 32
    elif attack == "genesis":
        bc.chain[0].timestamp = 1
        bc.chain[0].hash = bc.chain[0].compute_hash()
    assert bc.first_invalid_index() == expected


# Step 5: nonce reuse
def test_recover_key_from_a_fresh_reused_nonce():
    d, k = 0xC0FFEE1234, 0xBADC0DE
    sk = SigningKey.from_secret_exponent(d, curve=SECP256k1)
    m1, m2 = "pay 1", "pay 2"
    s1 = sk.sign_digest(hashlib.sha256(m1.encode()).digest(), k=k, sigencode=sigencode_string).hex()
    s2 = sk.sign_digest(hashlib.sha256(m2.encode()).digest(), k=k, sigencode=sigencode_string).hex()
    pk = sk.get_verifying_key().to_string("compressed").hex()
    assert nonce_reuse.recover_from_reused_nonce(pk, m1, s1, m2, s2) == d


def test_challenge_key_matches_its_public_key():
    c = json.loads((Path(__file__).parent / "challenge.json").read_text())
    d = nonce_reuse.recover_from_reused_nonce(c["public_key"], c["message_1"], c["signature_1"], c["message_2"], c["signature_2"])
    assert nonce_reuse.pubkey_of(d) == c["public_key"]


def test_signatures_with_different_nonces_are_refused():
    m1, m2 = "pay 1", "pay 2"
    s1 = IMEN.sign_digest(hashlib.sha256(m1.encode()).digest(), k=111, sigencode=sigencode_string).hex()
    s2 = IMEN.sign_digest(hashlib.sha256(m2.encode()).digest(), k=222, sigencode=sigencode_string).hex()
    with pytest.raises(ValueError):
        nonce_reuse.recover_from_reused_nonce(public_key_hex(IMEN), m1, s1, m2, s2)


# Step 6 (stretch): light-client inclusion proofs
@pytest.mark.stretch
def test_prove_inclusion_gives_a_proof_a_light_client_can_check():
    bc = build_chain()
    target = txid(bc.chain[1].transactions[1])
    index, proof = bc.prove_inclusion(target)
    assert index == 1
    assert verify_proof(target, proof, bc.chain[index].merkle_root)


@pytest.mark.stretch
def test_prove_inclusion_of_an_unknown_tx_raises():
    with pytest.raises(KeyError):
        build_chain().prove_inclusion("ab" * 32)
