"""Week 2 demo: what signatures and the Merkle root stop, and what they don't.

Run with: python lab2/demo.py
"""
from ecdsa import SECP256k1, SigningKey

from blockchain import Blockchain
from merkle import merkle_proof, verify_proof
from transactions import address, make_transaction, public_key_hex, sign_transaction, txid, verify_transaction

T0 = 1_767_225_600
IMEN = SigningKey.from_secret_exponent(0x1111, curve=SECP256k1)
SAMI = SigningKey.from_secret_exponent(0x2222, curve=SECP256k1)
MALLORY = SigningKey.from_secret_exponent(0x3333, curve=SECP256k1)
A = {name: address(public_key_hex(sk)) for name, sk in (("Imen", IMEN), ("Sami", SAMI), ("Mallory", MALLORY))}


def build() -> Blockchain:
    bc = Blockchain()
    bc.add_block([make_transaction(IMEN, A["Sami"], 50, 0), make_transaction(SAMI, A["Imen"], 5, 0)], timestamp=T0)
    bc.add_block([make_transaction(SAMI, A["Imen"], 20, 1)], timestamp=T0 + 600)
    return bc


def try_add(bc, txs, label):
    try:
        bc.add_block(txs, timestamp=T0 + 1200)
        print(f"  {label}: ACCEPTED")
    except ValueError as e:
        print(f"  {label}: REFUSED ({e})")


print("Addresses")
for name, a in A.items():
    print(f"  {name:8} {a}")

bc = build()
print("\n1. A fresh chain")
for b in bc.chain:
    print(f"  #{b.index}  txs={len(b.transactions)}  merkle_root={b.merkle_root[:12]}  hash={b.hash[:12]}")
print(f"  valid: {bc.is_valid()}")

print("\n2. Mallory writes 'Imen pays Mallory 999' and signs it with her own key")
forged = {"sender": public_key_hex(IMEN), "recipient": A["Mallory"], "amount": 999, "tx_nonce": 7}
forged["signature"] = sign_transaction(forged, MALLORY)
try_add(bc, [forged], "forged payment")

print("\n3. Mallory replays Imen's real payment to Sami, byte for byte")
try_add(bc, [dict(bc.chain[1].transactions[0])], "replayed payment")

print("\n3b. Mallory flips s to N - s: a different signature, still valid, new txid")
orig = bc.chain[1].transactions[0]
r, s = int(orig["signature"][:64], 16), int(orig["signature"][64:], 16)
twin = dict(orig, signature=f"{r:064x}{SECP256k1.order - s:064x}")
print(f"  twin signature valid: {verify_transaction(twin)}   same txid: {txid(twin) == txid(orig)}")
try_add(bc, [twin], "malleated replay")

print("\n4. An insider edits 50 -> 5000 inside block 1")
bc = build()
bc.chain[1].transactions[0]["amount"] = 5000
print(f"  first invalid block: {bc.first_invalid_index()}  (Merkle root no longer matches)")

print("\n5. Same edit, and the insider also recomputes the root and every hash after it")
blk = bc.chain[1]
blk.merkle_root = blk.compute_merkle_root()
blk.hash = blk.compute_hash()
bc.chain[2].previous_hash = blk.hash
bc.chain[2].hash = bc.chain[2].compute_hash()
print(f"  first invalid block: {bc.first_invalid_index()}  (Imen's signature doesn't cover 5000)")

print("\n6. A light client checks one payment with a Merkle proof")
bc = build()
ids = [txid(tx) for tx in bc.chain[1].transactions]
proof = merkle_proof(ids, 1)
print(f"  proof: {len(proof)} hash(es) for a block of {len(ids)} transactions")
print(f"  verifies against the header's root: {verify_proof(ids[1], proof, bc.chain[1].merkle_root)}")
