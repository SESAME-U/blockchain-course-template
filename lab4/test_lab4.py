"""Tests for Lab 4.

Core tests:      pytest -q lab4 -m "not stretch"
Everything:      pytest -q lab4
Each run starts its own throwaway regtest node; your .bitcoin/ node is never touched.
"""
from decimal import Decimal

import pytest
from ecdsa import SECP256k1, SigningKey
from ecdsa.util import sigencode_string

from regtest import Regtest, RPCError
from script import (OP_CHECKSIG, OP_DUP, disassemble, hash160, multisig_script_pubkey, p2pkh_script_pubkey,
                    p2pkh_script_sig, push, run)
from utxo import DUST_LIMIT, build_payment, fee_rate, fee_sats, select_coins, to_btc, to_sats, trace_to_coinbase, value_sats


def utxo(amount, txid="aa", vout=0):
    return {"txid": txid * 32 if len(txid) == 2 else txid, "vout": vout, "amount": Decimal(amount)}


# Step 1: money is an integer
def test_to_sats_is_exact():
    assert to_sats(Decimal("0.00000001")) == 1
    assert to_sats(Decimal("1.5")) == 150_000_000
    assert to_sats("21000000") == 2_100_000_000_000_000
    assert to_sats(Decimal("0.1")) + to_sats(Decimal("0.2")) == to_sats(Decimal("0.3"))


def test_to_sats_refuses_float_and_dust_of_a_satoshi():
    with pytest.raises(TypeError):
        to_sats(0.1)
    with pytest.raises(ValueError):
        to_sats(Decimal("0.000000001"))


def test_value_sats_matches_the_wallet(funded):
    _, imen, _ = funded
    assert value_sats(imen.listunspent()) == 350_000_000 == to_sats(imen.getbalance())


def test_coinbase_needs_100_confirmations():
    """A fresh chain: 100 blocks pay the miner nothing spendable; the 101st makes the first reward mature."""
    with Regtest() as n:
        w = n.wallet("imen")
        addr = w.getnewaddress()
        w.generatetoaddress(100, addr)
        assert value_sats(w.listunspent()) == 0
        assert to_sats(w.getbalances()["mine"]["immature"]) == 100 * 50 * 100_000_000
        w.generatetoaddress(1, addr)
        assert value_sats(w.listunspent()) == 50 * 100_000_000


# Step 2: coin selection and a hand-built transaction
def test_select_largest_first_and_compute_change():
    coins = [utxo("0.5", "aa"), utxo("2.0", "bb"), utxo("1.0", "cc")]
    selected, change = select_coins(coins, 250_000_000, 1_000)
    assert [c["txid"][:2] for c in selected] == ["bb", "cc"]
    assert change == 300_000_000 - 250_000_000 - 1_000


def test_select_is_deterministic_on_ties():
    coins = [utxo("1.0", "cc"), utxo("1.0", "aa"), utxo("1.0", "bb")]
    selected, _ = select_coins(coins, 50_000_000, 1_000)
    assert [c["txid"][:2] for c in selected] == ["aa"]


def test_select_refuses_when_funds_are_short():
    with pytest.raises(ValueError, match="insufficient"):
        select_coins([utxo("1.0")], 100_000_000, 1)


def test_dust_change_goes_to_the_miner():
    coins = [utxo("1.0")]
    _, change = select_coins(coins, 100_000_000 - 1_000 - (DUST_LIMIT - 1), 1_000)
    assert change == 0
    _, change = select_coins(coins, 100_000_000 - 1_000 - DUST_LIMIT, 1_000)
    assert change == DUST_LIMIT


def test_build_payment_pays_exactly_and_returns_change(funded):
    node, imen, sami = funded
    to, change_addr = sami.getnewaddress(), imen.getrawchangeaddress()
    hextx = build_payment(imen, imen.listunspent(), to, 120_000_000, 1_410, change_addr)
    tx = node.rpc().decoderawtransaction(hextx)
    outs = {o["scriptPubKey"]["address"]: to_sats(o["value"]) for o in tx["vout"]}
    assert outs == {to: 120_000_000, change_addr: 200_000_000 - 120_000_000 - 1_410}
    assert len(tx["vin"]) == 1  # the 2.0 BTC coin covers it alone
    assert node.rpc().testmempoolaccept([hextx])[0]["allowed"]


def test_payment_moves_utxos_after_a_block(funded):
    node, imen, sami = funded
    before = {(u["txid"], u["vout"]) for u in imen.listunspent()}
    hextx = build_payment(imen, imen.listunspent(), sami.getnewaddress(), 250_000_000, 2_000, imen.getrawchangeaddress())
    txid = node.rpc().sendrawtransaction(hextx)
    node.wallet("miner").generatetoaddress(1, node.wallet("miner").getnewaddress())
    spent = [(v["txid"], v["vout"]) for v in node.rpc().getrawtransaction(txid, True)["vin"]]
    assert all(node.rpc().gettxout(t, i) is None for t, i in spent)   # gone from the UTXO set
    assert set(spent) <= before
    assert value_sats(sami.listunspent()) == 250_000_000
    assert value_sats(imen.listunspent()) == 350_000_000 - 250_000_000 - 2_000


def test_wrong_wallet_cannot_sign(funded):
    _, imen, sami = funded
    with pytest.raises(ValueError, match="signing incomplete"):
        build_payment(sami, imen.listunspent(), sami.getnewaddress(), 10_000_000, 1_000, sami.getnewaddress())


# Step 3: reading what the node stores
def test_fee_matches_the_mempool(funded):
    node, imen, sami = funded
    hextx = build_payment(imen, imen.listunspent(), sami.getnewaddress(), 280_000_000, 3_210, imen.getrawchangeaddress())
    txid = node.rpc().sendrawtransaction(hextx)
    assert fee_sats(node.rpc(), txid) == 3_210 == to_sats(node.rpc().getmempoolentry(txid)["fees"]["base"])
    vsize = node.rpc().getrawtransaction(txid, True)["vsize"]
    assert fee_rate(node.rpc(), txid) == (Decimal(3_210) / vsize).quantize(Decimal("0.01"))


def test_coinbase_has_no_fee(node):
    rpc = node.rpc()
    cb = rpc.getblock(rpc.getblockhash(1))["tx"][0]
    with pytest.raises(ValueError):
        fee_sats(rpc, cb)


def test_every_coin_leads_back_to_a_coinbase(funded):
    node, imen, sami = funded
    hextx = build_payment(imen, imen.listunspent(), sami.getnewaddress(), 250_000_000, 1_000, imen.getrawchangeaddress())
    txid = node.rpc().sendrawtransaction(hextx)
    assert len(node.rpc().getrawtransaction(txid, True)["vin"]) == 2  # two coins, two histories: follow the first
    path = trace_to_coinbase(node.rpc(), txid)
    assert path[0] == txid and len(path) >= 3
    assert "coinbase" in node.rpc().getrawtransaction(path[-1], True)["vin"][0]
    for newer, older in zip(path, path[1:]):
        assert node.rpc().getrawtransaction(newer, True)["vin"][0]["txid"] == older


# Step 4: Script
KEY = SigningKey.from_secret_exponent(0xC0FFEE, curve=SECP256k1)
OTHER = SigningKey.from_secret_exponent(0xBEEF, curve=SECP256k1)
PUB = KEY.get_verifying_key().to_string("compressed")
Z = bytes.fromhex("11" * 32)


def sign(sk, z=Z):
    return sk.sign_digest_deterministic(z, sigencode=sigencode_string)


def test_hash160_known_vectors():
    assert hash160(b"").hex() == "b472a266d0bd89c13706a4132ccfb16f7c3b9fcb"
    genesis_pubkey = bytes.fromhex(
        "04678afdb0fe5548271967f1a67130b7105cd6a828e03909a67962e0ea1f61deb649f6bc3f4cef38c4f35504e51ec112de5c384df7ba0b8d578a4c702b6bf11d5f")
    assert hash160(genesis_pubkey).hex() == "62e907b15cbf27d5425399ebf6f0fb50ebb88f18"  # 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa


def test_p2pkh_script_pubkey_layout():
    spk = p2pkh_script_pubkey(PUB)
    assert spk.hex() == "76a914" + hash160(PUB).hex() + "88ac"
    assert disassemble(spk).startswith("OP_DUP OP_HASH160 ")


def test_valid_p2pkh_spend():
    assert run(p2pkh_script_sig(sign(KEY), PUB), p2pkh_script_pubkey(PUB), Z)


@pytest.mark.parametrize("case", ["wrong_pubkey", "wrong_signer", "other_message", "garbage_sig"])
def test_invalid_p2pkh_spends(case):
    other_pub = OTHER.get_verifying_key().to_string("compressed")
    script_sig = {
        "wrong_pubkey": p2pkh_script_sig(sign(OTHER), other_pub),      # Mallory's own key and signature
        "wrong_signer": p2pkh_script_sig(sign(OTHER), PUB),            # the right pubkey, Mallory's signature
        "other_message": p2pkh_script_sig(sign(KEY, b"\x22" * 32), PUB),
        "garbage_sig": p2pkh_script_sig(b"\x01" * 64, PUB),
    }[case]
    assert run(script_sig, p2pkh_script_pubkey(PUB), Z) is False


def test_script_sig_must_only_push():
    """A spender who slips an opcode into scriptSig could change what the lock does."""
    sneaky = push(sign(KEY)) + push(PUB) + bytes([OP_DUP])
    assert run(sneaky, p2pkh_script_pubkey(PUB), Z) is False


@pytest.mark.parametrize("script_sig", [b"", b"\x4b\x01\x02", bytes([0xFF])])
def test_broken_scripts_fail_without_crashing(script_sig):
    assert run(script_sig, p2pkh_script_pubkey(PUB), Z) is False


def test_anyone_can_spend_is_a_real_risk():
    """A lock that only checks a signature against a pubkey the SPENDER supplies protects nothing."""
    weak_lock = bytes([OP_CHECKSIG])
    assert run(push(sign(OTHER)) + push(OTHER.get_verifying_key().to_string("compressed")), weak_lock, Z)


def test_regtest_address_commits_to_hash160_of_its_key(funded):
    _, imen, _ = funded
    info = imen.getaddressinfo(imen.getnewaddress("", "bech32"))
    assert info["scriptPubKey"] == "0014" + hash160(bytes.fromhex(info["pubkey"])).hex()


# Step 6 (stretch): 2-of-3 multisig
KEYS = [SigningKey.from_secret_exponent(x, curve=SECP256k1) for x in (0xA1, 0xB2, 0xC3)]
PUBS = [k.get_verifying_key().to_string("compressed") for k in KEYS]
LOCK = multisig_script_pubkey(2, PUBS)


@pytest.mark.stretch
def test_two_of_three_in_key_order():
    assert run(b"\x00" + push(sign(KEYS[0])) + push(sign(KEYS[2])), LOCK, Z)
    assert run(b"\x00" + push(sign(KEYS[1])) + push(sign(KEYS[2])), LOCK, Z)


@pytest.mark.stretch
def test_multisig_rejects_wrong_order_and_one_signature():
    assert not run(b"\x00" + push(sign(KEYS[2])) + push(sign(KEYS[0])), LOCK, Z)
    assert not run(b"\x00" + push(sign(KEYS[0])) + push(sign(KEYS[0])), LOCK, Z)


@pytest.mark.stretch
def test_multisig_needs_the_empty_dummy():
    assert not run(push(sign(KEYS[0])) + push(sign(KEYS[1])), LOCK, Z)              # missing
    assert not run(b"\x01\x07" + push(sign(KEYS[0])) + push(sign(KEYS[1])), LOCK, Z)  # not empty
