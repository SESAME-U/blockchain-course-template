"""Lab 6 demo: a seed phrase, a key tree, a leaked key, and a 2-of-3 treasury on regtest.

Run with: python lab6/demo.py      (needs your hdwallet.py, multisig.py and explorer.py)
"""
import hashlib

from explorer import describe, normalize
from hdwallet import (ckd_priv, derive, entropy_to_mnemonic, master_key, mnemonic_is_valid, mnemonic_to_seed, neuter,
                      p2wpkh_address, recover_parent_private_key, serialize)
from multisig import create_treasury, finalize_and_send, propose_payment, sign, signature_count
from regtest import Regtest, RPCError

print("1. A seed phrase (fixed entropy, so everyone sees the same words; never do this for real)")
entropy = hashlib.sha256(b"SESAME week 6 demo").digest()[:16]
words = entropy_to_mnemonic(entropy)
print(f"  {words}")
typo = words.split()
typo[5] = "zoo" if typo[5] != "zoo" else "abandon"
print(f"  valid: {mnemonic_is_valid(words)};  with word 6 changed to '{typo[5]}': {mnemonic_is_valid(' '.join(typo))}")

print("\n2. One seed, a tree of keys (BIP84 account m/84'/1'/0', regtest)")
root = master_key(mnemonic_to_seed(words))
account = derive(root, "m/84'/1'/0'")
print(f"  account tpub: {serialize(neuter(account), 'testnet')[:32]}…")
for i in range(3):
    a_priv = p2wpkh_address(derive(account, f"m/0/{i}").public_key, "bcrt")
    a_pub = p2wpkh_address(derive(neuter(account), f"m/0/{i}").public_key, "bcrt")
    print(f"  receive {i}: {a_priv}   same from the xpub alone: {a_priv == a_pub}")

print("\n3. The account xpub plus ONE leaked address key")
receive = ckd_priv(account, 0)
leaked = ckd_priv(receive, 4)
k_receive = recover_parent_private_key(neuter(receive), leaked.priv, 4)
k_account = recover_parent_private_key(neuter(account), k_receive, 0)
print(f"  receive-branch key recovered: {k_receive == receive.priv};  whole account key recovered: {k_account == account.priv}")

print("\n4. A 2-of-3 treasury: Leila (CFO), Karim (CEO), Nour (auditor)")
with Regtest() as node:
    rpc = node.rpc()
    for name in ("leila", "karim", "nour", "mallory", "bank"):
        rpc.createwallet(name)
    leila, karim, nour, mallory, bank = (node.wallet(n) for n in ("leila", "karim", "nour", "mallory", "bank"))
    bank.generatetoaddress(101, bank.getnewaddress())
    treasury = create_treasury(node, "treasury", 2, [leila, karim, nour])
    print(f"  treasury address {treasury.getnewaddress()}  (watch-only: private keys {treasury.getwalletinfo()['private_keys_enabled']})")
    bank.sendtoaddress(treasury.getnewaddress(), "10")
    bank.generatetoaddress(1, bank.getnewaddress())
    print(f"  treasury balance {treasury.getbalance()} BTC")
    psbt = propose_payment(treasury, bank.getnewaddress(), 250_000_000)
    print(f"  draft: pay a supplier 2.5 BTC   signatures {signature_count(rpc, psbt)}")
    psbt = sign(leila, psbt)
    print(f"  Leila signs                      signatures {signature_count(rpc, psbt)}")
    try:
        finalize_and_send(rpc, psbt)
    except ValueError as e:
        print(f"  broadcast now? REFUSED ({e})")
    print(f"  Mallory signs too                signatures {signature_count(rpc, sign(mallory, psbt))}")
    psbt = sign(karim, psbt)
    print(f"  Karim signs                      signatures {signature_count(rpc, psbt)}")
    txid = finalize_and_send(rpc, psbt)
    bank.generatetoaddress(1, bank.getnewaddress())
    tx = rpc.getrawtransaction(txid, 2)
    w = tx["vin"][0]["txinwitness"]
    print(f"  broadcast and mined: {txid[:16]}…  vsize {tx['vsize']} vB")
    print(f"  witness: {len(w)} items, sizes {[len(x) // 2 for x in w]} bytes (empty dummy, 2 signatures, script)")
    print(f"  treasury balance {treasury.getbalance()} BTC")

    print("\n5. The same transaction, read like an explorer")
    print("  " + describe(normalize(tx, rpc)).replace("\n", "\n  "))
