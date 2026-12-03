"""Tests for Lab 6.

Core tests:      pytest -q lab6 -m "not stretch"
Everything:      pytest -q lab6
The vectors come from BIP39 (Trezor's reference list), BIP32 (test vector 1) and BIP84.
"""
import hashlib
import json
from pathlib import Path

import pytest

from explorer import change_guess, multisig_policy, normalize
from hdwallet import (HARDENED, WORDLIST, ckd_priv, ckd_pub, derive, entropy_to_mnemonic, master_key,
                      mnemonic_is_valid, mnemonic_to_seed, neuter, p2wpkh_address, recover_parent_private_key,
                      serialize)
from multisig import cosigner_key, create_treasury, finalize_and_send, propose_payment, sign, signature_count, treasury_descriptor
from utxo_tools import to_sats

HERE = Path(__file__).parent
ABANDON = " ".join(["abandon"] * 11 + ["about"])
LEGAL = "legal winner thank year wave sausage worth useful legal winner thank yellow"
V1_SEED = bytes.fromhex("000102030405060708090a0b0c0d0e0f")


# Step 1: BIP39
def test_the_wordlist_is_the_official_one():
    assert len(WORDLIST) == 2048 and WORDLIST[0] == "abandon" and WORDLIST[-1] == "zoo"
    raw = (HERE / "bip39_english.txt").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "2f5eed53a4727b4bf8880d8f3f199efc90e58503646d9ff8eff3a2ed3b24dbda"


def test_entropy_to_mnemonic_vectors():
    assert entropy_to_mnemonic(bytes(16)) == ABANDON
    assert entropy_to_mnemonic(bytes.fromhex("7f" * 16)) == LEGAL
    assert entropy_to_mnemonic(bytes(32)) == " ".join(["abandon"] * 23 + ["art"])
    with pytest.raises(ValueError):
        entropy_to_mnemonic(bytes(15))


@pytest.mark.parametrize("phrase,ok", [
    (ABANDON, True), (LEGAL, True),
    (ABANDON.replace("about", "above"), False),          # one wrong word: the checksum catches it
    (ABANDON.replace("about", "bitcoin2"), False),       # not in the list
    (" ".join(ABANDON.split()[:11]), False),              # 11 words
])
def test_checksum_catches_typos(phrase, ok):
    assert mnemonic_is_valid(phrase) is ok


def test_mnemonic_to_seed_vectors():
    assert mnemonic_to_seed(ABANDON, "TREZOR").hex().startswith("c55257c360c07c72029aebc1b53c05ed")
    assert mnemonic_to_seed(LEGAL, "TREZOR").hex().startswith("2e8905819b8723fe2c1d161860e5ee18")
    assert mnemonic_to_seed(ABANDON).hex().startswith("5eb00bbddcf069084889a8ab9155568165f5c453")
    assert len(mnemonic_to_seed(ABANDON)) == 64


def test_passphrase_is_normalized():
    composed, decomposed = "café", "café"   # the same word, typed two ways
    assert mnemonic_to_seed(ABANDON, composed) == mnemonic_to_seed(ABANDON, decomposed)
    assert mnemonic_to_seed(ABANDON, composed) != mnemonic_to_seed(ABANDON)


# Step 2: BIP32
def test_bip32_vector_1_master():
    m = master_key(V1_SEED)
    assert serialize(m) == "xprv9s21ZrQH143K3QTDL4LXw2F7HEK3wJUD2nW2nRk4stbPy6cq3jPPqjiChkVvvNKmPGJxWUtg6LnF5kejMRNNU3TGtRBeJgk33yuGBxrMPHi"
    assert serialize(neuter(m)) == "xpub661MyMwAqRbcFtXgS5sYJABqqG9YLmC4Q1Rdap9gSE8NqtwybGhePY2gZ29ESFjqJoCu1Rupje8YtGqsefD265TMg7usUDFdp6W1EGMcet8"


def test_bip32_vector_1_children():
    m = master_key(V1_SEED)
    assert serialize(derive(m, "m/0'")) == "xprv9uHRZZhk6KAJC1avXpDAp4MDc3sQKNxDiPvvkX8Br5ngLNv1TxvUxt4cV1rGL5hj6KCesnDYUhd7oWgT11eZG7XnxHrnYeSvkzY7d2bhkJ7"
    assert serialize(derive(m, "m/0h/1/2h/2/1000000000")) == "xprvA41z7zogVVwxVSgdKUHDy1SKmdb533PjDz7J6N6mV6uS3ze1ai8FHa8kmHScGpWmj4WggLyQjgPie1rFSruoUihUZREPSL39UNdE3BBDu76"


def test_bip84_first_receive_address():
    m = master_key(mnemonic_to_seed(ABANDON))
    assert p2wpkh_address(derive(m, "m/84'/0'/0'/0/0").public_key) == "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu"


def test_public_derivation_matches_private_derivation():
    """A shop's server holding only the account xpub generates the same addresses as the owner."""
    acct = derive(master_key(mnemonic_to_seed(ABANDON)), "m/84'/0'/0'")
    for i in (0, 1, 7):
        assert ckd_pub(ckd_pub(neuter(acct), 0), i).public_key == ckd_priv(ckd_priv(acct, 0), i).public_key
    with pytest.raises(ValueError):
        ckd_pub(neuter(acct), HARDENED)


def test_testnet_serialization_prefixes():
    m = master_key(V1_SEED)
    assert serialize(m, "testnet").startswith("tprv") and serialize(neuter(m), "testnet").startswith("tpub")


def test_bitcoin_core_derives_the_same_addresses(node):
    """Hand Bitcoin Core your tprv; it must find exactly your addresses."""
    m = master_key(mnemonic_to_seed(ABANDON, "SESAME"))
    rpc = node.rpc()
    desc = f"wpkh({serialize(m, 'testnet')}/84h/1h/0h/0/*)"          # hardened steps need the private key
    full = f"{desc}#{rpc.getdescriptorinfo(desc)['checksum']}"
    mine = [p2wpkh_address(derive(m, f"m/84'/1'/0'/0/{i}").public_key, "bcrt") for i in range(5)]
    assert rpc.deriveaddresses(full, [0, 4]) == mine


# Step 3: the xpub + child key attack
def test_one_leaked_key_and_the_xpub_give_away_the_account():
    acct = derive(master_key(mnemonic_to_seed(ABANDON)), "m/84'/0'/0'")
    receive = ckd_priv(acct, 0)
    leaked = ckd_priv(receive, 7)                        # one address key, pasted in a support ticket
    k_receive = recover_parent_private_key(neuter(receive), leaked.priv, 7)
    assert k_receive == receive.priv
    assert recover_parent_private_key(neuter(acct), k_receive, 0) == acct.priv


def test_hardened_children_resist_the_attack():
    acct = derive(master_key(mnemonic_to_seed(ABANDON)), "m/84'/0'/0'")
    with pytest.raises(ValueError):
        recover_parent_private_key(neuter(acct), ckd_priv(acct, HARDENED).priv, HARDENED)


# Step 4: the 2-of-3 treasury
def test_cosigner_key_is_an_account_xpub_with_origin(officers):
    key = cosigner_key(officers[0])
    assert key.startswith("[") and "/84h/1h/0h]tpub" in key and not key.endswith("/*")


def test_treasury_descriptor_and_sortedmulti(node, officers):
    rpc = node.rpc()
    keys = [cosigner_key(w) for w in officers[:3]]
    d = treasury_descriptor(rpc, 2, keys)
    assert d.startswith("wsh(sortedmulti(2,") and "#" in d and d.count("/0/*") == 3
    assert rpc.deriveaddresses(d, [0, 2]) == rpc.deriveaddresses(treasury_descriptor(rpc, 2, keys[::-1]), [0, 2])
    assert rpc.deriveaddresses(d, [0, 0]) != rpc.deriveaddresses(treasury_descriptor(rpc, 2, keys, change=True), [0, 0])


def test_two_of_three_signatures_move_the_money(node, officers):
    leila, karim, nour, mallory = officers
    rpc = node.rpc()
    treasury = create_treasury(node, f"treasury_{cosigner_key(leila)[1:9]}", 2, [leila, karim, nour])
    assert treasury.getwalletinfo()["private_keys_enabled"] is False
    bank = node.wallet("bank")
    bank.sendtoaddress(treasury.getnewaddress(), "10")
    bank.generatetoaddress(1, bank.getnewaddress())
    supplier = bank.getnewaddress()
    psbt = propose_payment(treasury, supplier, 250_000_000)
    assert signature_count(rpc, psbt) == 0
    psbt = sign(leila, psbt)
    assert signature_count(rpc, psbt) == 1
    with pytest.raises(ValueError, match="not enough signatures"):
        finalize_and_send(rpc, psbt)
    assert signature_count(rpc, sign(mallory, psbt)) == 1           # an outsider adds nothing
    psbt = sign(karim, psbt)
    assert signature_count(rpc, psbt) == 2
    txid = finalize_and_send(rpc, psbt)
    bank.generatetoaddress(1, bank.getnewaddress())
    tx = rpc.getrawtransaction(txid, True)
    witness = tx["vin"][0]["txinwitness"]
    assert len(witness) == 4 and witness[0] == ""                   # Lab 4's OP_CHECKMULTISIG dummy, on chain
    assert rpc.decodescript(witness[-1])["asm"].endswith("3 OP_CHECKMULTISIG")
    assert any(o["scriptPubKey"].get("address") == supplier and to_sats(o["value"]) == 250_000_000 for o in tx["vout"])


# Step 5: reading transactions
@pytest.mark.parametrize("asm,policy", [
    ("2 02aa 03bb 03cc 3 OP_CHECKMULTISIG", (2, 3)),
    ("OP_PUSHNUM_2 OP_PUSHBYTES_33 02aa OP_PUSHBYTES_33 03bb OP_PUSHBYTES_33 03cc OP_PUSHNUM_3 OP_CHECKMULTISIG", (2, 3)),
    ("1 02aa 1 OP_CHECKMULTISIG", (1, 1)),
    ("2 02aa 03bb 3 OP_CHECKMULTISIG", None),            # says 3 keys, holds 2
    ("3 02aa 03bb 2 OP_CHECKMULTISIG", None),            # 3-of-2 is nonsense
    ("OP_DUP OP_HASH160 aa OP_EQUALVERIFY OP_CHECKSIG", None),
    (None, None),
])
def test_multisig_policy(asm, policy):
    assert multisig_policy(asm) == policy


def test_read_a_real_multisig_spend_from_the_node(node, officers):
    leila, karim, nour, _ = officers
    rpc = node.rpc()
    treasury = create_treasury(node, f"t2_{cosigner_key(leila)[1:9]}", 2, [leila, karim, nour])
    bank = node.wallet("bank")
    bank.sendtoaddress(treasury.getnewaddress(), "3")
    bank.generatetoaddress(1, bank.getnewaddress())
    txid = finalize_and_send(rpc, sign(nour, sign(leila, propose_payment(treasury, bank.getnewaddress(), 100_000_000))))
    tx = normalize(rpc.getrawtransaction(txid, 2), rpc)
    assert tx["inputs"][0]["type"] == "p2wsh" and multisig_policy(tx["inputs"][0]["witness_script"]) == (2, 3)
    assert tx["fee"] == sum(i["value"] for i in tx["inputs"]) - sum(o["value"] for o in tx["outputs"]) > 0


def test_read_the_explorer_format():
    tx = normalize(json.loads((HERE / "fixtures" / "esplora_multisig_spend.json").read_text()))
    assert tx["vsize"] == 189 and tx["fee"] == 1890
    assert [o["type"] for o in tx["outputs"]] == ["p2wpkh", "p2wsh"]
    assert multisig_policy(tx["inputs"][0]["witness_script"]) == (2, 3)


# Step 6 (stretch): which output is the change?
def _tx(in_types, outs):
    return {"inputs": [{"type": t, "value": 0} for t in in_types],
            "outputs": [{"type": t, "value": v, "address": None} for t, v in outs]}


@pytest.mark.stretch
def test_change_by_script_type():
    assert change_guess(_tx(["p2wsh"], [("p2wpkh", 250_000_000), ("p2wsh", 749_998_110)]))[0] == 1


@pytest.mark.stretch
def test_change_by_round_amount():
    assert change_guess(_tx(["p2wpkh"], [("p2wpkh", 12_345_678), ("p2wpkh", 50_000_000)]))[0] == 0


@pytest.mark.stretch
def test_change_ambiguous():
    assert change_guess(_tx(["p2wpkh"], [("p2wpkh", 12_345_678), ("p2wpkh", 87_654_321)]))[0] is None
    assert change_guess(_tx(["p2wpkh"], [("p2wpkh", 1), ("p2wpkh", 2), ("p2wpkh", 300_000)]))[0] is None  # 3 outputs: no guess
