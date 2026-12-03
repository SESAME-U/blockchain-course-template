"""Lab 2: keys, addresses and signed transactions (instructor solution).

Blockchain et cryptomonnaies, SESAME University, week 2.
Curve: secp256k1, the curve Bitcoin and Ethereum use. Library: python-ecdsa.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from ecdsa import BadSignatureError, SECP256k1, SigningKey, VerifyingKey
from ecdsa.util import sigdecode_string, sigencode_string

CURVE = SECP256k1
N = SECP256k1.order  # number of points on the curve; all key and nonce arithmetic is mod N


def canonical_json(obj: Any) -> bytes:
    """Same rule as Lab 1: sorted keys, no spaces, UTF-8."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


# Keys and addresses
def generate_keypair() -> tuple[SigningKey, str]:
    """Return (private key object, compressed public key as 66 hex chars)."""
    sk = SigningKey.generate(curve=CURVE)
    return sk, public_key_hex(sk)


def public_key_hex(sk: SigningKey) -> str:
    """Compressed SEC1 encoding: 02 or 03 (parity of y) followed by x, 33 bytes."""
    return sk.get_verifying_key().to_string("compressed").hex()


def address(pubkey_hex: str) -> str:
    """Course address: first 20 bytes of SHA-256 of the compressed public key, in hex.

    Bitcoin uses RIPEMD-160(SHA-256(pubkey)) plus a checksum and Base58 or Bech32
    encoding; week 6 builds real addresses. The idea is the same: an address is a
    short fingerprint of a public key, not the key itself.
    """
    return sha256(bytes.fromhex(pubkey_hex))[:20].hex()


# Transactions
def make_transaction(sender_sk: SigningKey, recipient: str, amount: int, tx_nonce: int) -> dict:
    """Build and sign a transaction. tx_nonce counts the sender's transactions (replay protection)."""
    tx = {
        "sender": public_key_hex(sender_sk),
        "recipient": recipient,
        "amount": amount,
        "tx_nonce": tx_nonce,
    }
    tx["signature"] = sign_transaction(tx, sender_sk)
    return tx


def signing_payload(tx: dict) -> bytes:
    """The exact bytes that get signed: every field except the signature itself."""
    return canonical_json({k: v for k, v in tx.items() if k != "signature"})


def sign_transaction(tx: dict, sk: SigningKey) -> str:
    """ECDSA over SHA-256 of the payload, deterministic nonce (RFC 6979), 64-byte r||s in hex."""
    digest = sha256(signing_payload(tx))
    sig = sk.sign_digest_deterministic(digest, hashfunc=hashlib.sha256, sigencode=sigencode_string)
    return sig.hex()


def verify_transaction(tx: dict) -> bool:
    """True if the signature is valid for this payload under the sender's public key."""
    try:
        vk = VerifyingKey.from_string(bytes.fromhex(tx["sender"]), curve=CURVE)
        digest = sha256(signing_payload(tx))
        return vk.verify_digest(bytes.fromhex(tx["signature"]), digest, sigdecode=sigdecode_string)
    except (BadSignatureError, ValueError, KeyError, TypeError):
        return False


def txid(tx: dict) -> str:
    """Transaction id: SHA-256 of the whole transaction, signature included."""
    return sha256(canonical_json(tx)).hex()
