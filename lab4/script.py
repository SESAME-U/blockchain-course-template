"""Lab 4: a tiny Bitcoin Script interpreter for P2PKH (starter).

Real Bitcoin signatures are DER-encoded with a sighash byte, and the message is a digest of the
spending transaction. Here a signature is 64 bytes (r then s) over a 32-byte digest z that the
caller gives you. Everything else, the opcodes, the stack, the order of execution, is Bitcoin's.
"""
from __future__ import annotations

import hashlib

from ecdsa import SECP256k1, BadSignatureError, VerifyingKey
from ecdsa.util import sigdecode_string

OP_0 = 0x00
OP_1 = 0x51
OP_16 = 0x60
OP_DUP = 0x76
OP_EQUAL = 0x87
OP_EQUALVERIFY = 0x88
OP_HASH160 = 0xA9
OP_CHECKSIG = 0xAC
OP_CHECKMULTISIG = 0xAE
NAMES = {OP_0: "OP_0", OP_DUP: "OP_DUP", OP_EQUAL: "OP_EQUAL", OP_EQUALVERIFY: "OP_EQUALVERIFY",
         OP_HASH160: "OP_HASH160", OP_CHECKSIG: "OP_CHECKSIG", OP_CHECKMULTISIG: "OP_CHECKMULTISIG",
         **{OP_1 + i: f"OP_{i + 1}" for i in range(16)}}


class ScriptError(Exception):
    pass


# ---- provided helpers --------------------------------------------------------------------------
def push(data: bytes) -> bytes:
    """A push of up to 75 bytes: one length byte, then the data."""
    if not 1 <= len(data) <= 75:
        raise ValueError("this interpreter only handles pushes of 1 to 75 bytes")
    return bytes([len(data)]) + data


def parse(script: bytes) -> list:
    """Split a script into items: bytes for a push (OP_0 pushes b""), int for an opcode.
    Raises ScriptError if a push is truncated."""
    items, i = [], 0
    while i < len(script):
        b = script[i]
        if b == OP_0:
            items.append(b"")
            i += 1
        elif 1 <= b <= 75:
            if i + 1 + b > len(script):
                raise ScriptError("push runs past the end of the script")
            items.append(script[i + 1:i + 1 + b])
            i += 1 + b
        else:
            items.append(b)
            i += 1
    return items


def disassemble(script: bytes) -> str:
    return " ".join((x.hex() or "OP_0") if isinstance(x, bytes) else NAMES.get(x, hex(x)) for x in parse(script))


def check_sig(pubkey: bytes, sig: bytes, z: bytes) -> bool:
    """ECDSA check on secp256k1. Never raises: anything malformed is just False."""
    try:
        vk = VerifyingKey.from_string(pubkey, curve=SECP256k1)
        return vk.verify_digest(sig, z, sigdecode=sigdecode_string)
    except (BadSignatureError, ValueError, AssertionError):
        return False


# ---- Step 4: what you write --------------------------------------------------------------------
def hash160(data: bytes) -> bytes:
    """RIPEMD-160 of SHA-256: the 20-byte fingerprint inside P2PKH and P2WPKH outputs."""
    # TODO Step 4: hashlib.new('ripemd160', <sha256 digest>).digest()
    raise NotImplementedError


def p2pkh_script_pubkey(pubkey: bytes) -> bytes:
    """OP_DUP OP_HASH160 <hash160(pubkey)> OP_EQUALVERIFY OP_CHECKSIG"""
    # TODO Step 4: OP_DUP OP_HASH160 push(hash160(pubkey)) OP_EQUALVERIFY OP_CHECKSIG
    raise NotImplementedError


def p2pkh_script_sig(sig: bytes, pubkey: bytes) -> bytes:
    """<sig> <pubkey>"""
    return push(sig) + push(pubkey)


def _truthy(item: bytes) -> bool:
    return any(item)


def run(script_sig: bytes, script_pubkey: bytes, z: bytes) -> bool:
    """Execute script_sig, then script_pubkey, on one stack. True if the spend is valid.

    Rules: script_sig may only push data; any failure (unknown opcode, empty stack, failed VERIFY,
    malformed script) means False, never an exception; valid means the top item is non-zero at the end.
    """
    # TODO Step 4: parse both scripts, refuse a script_sig that is not push-only, run the opcodes on one stack
    raise NotImplementedError


# ---- Step 6 (stretch) ----------------------------------------------------------------------------
def _checkmultisig(stack: list[bytes], z: bytes) -> bool:
    """m-of-n. Pops n, n pubkeys, m, m signatures, and ONE EXTRA item (Satoshi's off-by-one, now consensus).

    Signatures must appear in the same order as their pubkeys; each pubkey is tried at most once.
    """
    # TODO Step 6 (stretch)
    raise NotImplementedError


def multisig_script_pubkey(m: int, pubkeys: list[bytes]) -> bytes:
    return bytes([OP_1 + m - 1]) + b"".join(push(p) for p in pubkeys) + bytes([OP_1 + len(pubkeys) - 1, OP_CHECKMULTISIG])
