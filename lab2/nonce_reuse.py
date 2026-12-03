"""Lab 2: recover a private key from two signatures that reused the same nonce k (student starter).

ECDSA signature on message hash z with private key d and nonce k:
    R = k * G,  r = R.x mod n,  s = k^-1 (z + r d) mod n
Two signatures with the same k share r. Subtract the two s equations:
    s1 - s2 = k^-1 (z1 - z2)        =>  k = (z1 - z2) / (s1 - s2) mod n
Then from either signature:
    d = (s k - z) / r mod n

Run:  python lab2/nonce_reuse.py "Your Name"

Fill in every function marked TODO. Do not rename functions or change signatures.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from ecdsa import SECP256k1, SigningKey

N = SECP256k1.order


def z_of(message: str) -> int:
    """The message hash as an integer, as ECDSA uses it on secp256k1."""
    return int.from_bytes(hashlib.sha256(message.encode("utf-8")).digest(), "big")


def split_signature(sig_hex: str) -> tuple[int, int]:
    """64-byte signature r||s in hex -> (r, s)."""
    raw = bytes.fromhex(sig_hex)
    return int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big")


def recover_nonce(z1: int, s1: int, z2: int, s2: int) -> int:
    # TODO (step 5: k = (z1 - z2) / (s1 - s2) mod N. Division mod N is multiplication by pow(x, -1, N))
    raise NotImplementedError

def recover_private_key(r: int, s: int, z: int, k: int) -> int:
    # TODO (step 5: d = (s*k - z) / r mod N)
    raise NotImplementedError

def pubkey_of(d: int) -> str:
    return SigningKey.from_secret_exponent(d, curve=SECP256k1).get_verifying_key().to_string("compressed").hex()


def recover_from_reused_nonce(pubkey_hex: str, msg1: str, sig1: str, msg2: str, sig2: str) -> int:
    """Return the private key d. Raise ValueError if the signatures don't share a nonce."""
    r1, s1 = split_signature(sig1)
    r2, s2 = split_signature(sig2)
    if r1 != r2:
        raise ValueError("r differs: these signatures did not reuse a nonce")
    z1, z2 = z_of(msg1), z_of(msg2)
    k = recover_nonce(z1, s1, z2, s2)
    d = recover_private_key(r1, s1, z1, k)
    if pubkey_of(d) != pubkey_hex:
        raise ValueError("recovered key does not match the public key")
    return d


def main() -> None:
    name = sys.argv[1] if len(sys.argv) > 1 else "student"
    c = json.loads((Path(__file__).parent / "challenge.json").read_text())
    d = recover_from_reused_nonce(c["public_key"], c["message_1"], c["signature_1"], c["message_2"], c["signature_2"])
    sk = SigningKey.from_secret_exponent(d, curve=SECP256k1)
    proof_msg = f"I recovered this key: {name}"
    proof_sig = sk.sign_deterministic(proof_msg.encode("utf-8"), hashfunc=hashlib.sha256).hex()
    print(f"public key matches : {pubkey_of(d) == c['public_key']}")
    print(f"private key d      : {d:064x}")
    print(f"proof message      : {proof_msg}")
    print(f"proof signature    : {proof_sig}")


if __name__ == "__main__":
    main()
