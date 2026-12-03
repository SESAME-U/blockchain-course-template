"""Lab 6: an HD wallet from scratch, BIP39 + BIP32 + BIP84 (starter).

One seed phrase -> one seed -> a tree of keys -> a receive address per payment.
Everything here runs offline; regtest only checks that Bitcoin Core derives the same addresses.
"""
from __future__ import annotations

import hashlib
import hmac
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from ecdsa import SECP256k1, SigningKey, VerifyingKey
from ecdsa.ellipticcurve import INFINITY

N = SECP256k1.order
G = SECP256k1.generator
HARDENED = 0x80000000
WORDLIST = Path(__file__).with_name("bip39_english.txt").read_text().split()
VERSIONS = {("mainnet", True): 0x0488ADE4, ("mainnet", False): 0x0488B21E,   # xprv, xpub
            ("testnet", True): 0x04358394, ("testnet", False): 0x043587CF}   # tprv, tpub


# ---- provided helpers ---------------------------------------------------------------------------
def hash160(data: bytes) -> bytes:
    return hashlib.new("ripemd160", hashlib.sha256(data).digest()).digest()


_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def base58check(payload: bytes) -> str:
    data = payload + hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    n, out = int.from_bytes(data, "big"), ""
    while n:
        n, r = divmod(n, 58)
        out = _B58[r] + out
    return "1" * (len(data) - len(data.lstrip(b"\0"))) + out


def base58check_decode(s: str) -> bytes:
    n = 0
    for c in s:
        n = n * 58 + _B58.index(c)
    data = n.to_bytes((n.bit_length() + 7) // 8, "big")
    data = b"\0" * (len(s) - len(s.lstrip("1"))) + data
    payload, check = data[:-4], data[-4:]
    if hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4] != check:
        raise ValueError("bad checksum")
    return payload


_BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def _polymod(values):
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = (chk & 0x1FFFFFF) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if (b >> i) & 1 else 0
    return chk


def bech32_segwit_v0(hrp: str, program: bytes) -> str:
    """BIP173 encoding of a version-0 witness program (P2WPKH: 20 bytes, P2WSH: 32 bytes)."""
    acc, bits, data = 0, 0, [0]
    for b in program:
        acc, bits = (acc << 8) | b, bits + 8
        while bits >= 5:
            bits -= 5
            data.append((acc >> bits) & 31)
    if bits:
        data.append((acc << (5 - bits)) & 31)
    hrp_exp = [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]
    pm = _polymod(hrp_exp + data + [0] * 6) ^ 1
    return hrp + "1" + "".join(_BECH32[d] for d in data + [(pm >> 5 * (5 - i)) & 31 for i in range(6)])


def pubkey_of(priv: int) -> bytes:
    """Compressed public key (33 bytes) of a private key."""
    return SigningKey.from_secret_exponent(priv, curve=SECP256k1).get_verifying_key().to_string("compressed")


def point_add_tweak(pubkey: bytes, tweak: int) -> bytes:
    """pubkey + tweak*G, compressed. Raises ValueError if the result is the point at infinity."""
    point = VerifyingKey.from_string(pubkey, curve=SECP256k1).pubkey.point + tweak * G
    if point == INFINITY:
        raise ValueError("invalid child key")
    return VerifyingKey.from_public_point(point, curve=SECP256k1).to_string("compressed")


@dataclass(frozen=True)
class ExtKey:
    """An extended key: a private key (int) or a public key (33 bytes), plus its chain code and place in the tree."""
    chain_code: bytes
    priv: int | None = None
    pub: bytes | None = None
    depth: int = 0
    parent_fingerprint: bytes = b"\0\0\0\0"
    child_number: int = 0

    @property
    def public_key(self) -> bytes:
        return self.pub if self.pub is not None else pubkey_of(self.priv)

    @property
    def fingerprint(self) -> bytes:
        return hash160(self.public_key)[:4]


# ---- Step 1: BIP39, words to seed ----------------------------------------------------------------
def entropy_to_mnemonic(entropy: bytes) -> str:
    """16 to 32 bytes of entropy -> 12 to 24 words. The last bits are a SHA-256 checksum."""
    # TODO Step 1: append the first len(entropy)*8//32 bits of SHA-256(entropy), then read 11 bits per word
    raise NotImplementedError


def mnemonic_is_valid(mnemonic: str) -> bool:
    """True if every word is in the list and the checksum bits match."""
    # TODO Step 1: words in the list, a valid length, and the checksum bits match
    raise NotImplementedError


def mnemonic_to_seed(mnemonic: str, passphrase: str = "") -> bytes:
    """PBKDF2-HMAC-SHA512, 2048 rounds, salt 'mnemonic' + passphrase, both NFKD-normalized. 64 bytes."""
    # TODO Step 1: hashlib.pbkdf2_hmac('sha512', ..., 2048) with NFKD-normalized inputs
    raise NotImplementedError


# ---- Step 2: BIP32, seed to key tree --------------------------------------------------------------
def master_key(seed: bytes) -> ExtKey:
    """I = HMAC-SHA512(key=b'Bitcoin seed', seed). Left half: private key. Right half: chain code."""
    # TODO Step 2: HMAC-SHA512 keyed with b'Bitcoin seed'; left 32 bytes = key, right 32 = chain code
    raise NotImplementedError


def ckd_priv(parent: ExtKey, index: int) -> ExtKey:
    """Private parent -> private child. Hardened (index >= 2^31) hashes the PRIVATE key; normal hashes the public key."""
    # TODO Step 2: hardened -> 0x00 || priv || index; normal -> pubkey || index; child = (IL + priv) mod N
    raise NotImplementedError


def ckd_pub(parent: ExtKey, index: int) -> ExtKey:
    """Public parent -> public child. Impossible for hardened indexes: that is the point of hardening."""
    # TODO Step 2: refuse hardened; child pubkey = point_add_tweak(parent pubkey, IL)
    raise NotImplementedError


def neuter(key: ExtKey) -> ExtKey:
    """Drop the private key: the xpub you can hand to a server or an accountant."""
    return ExtKey(chain_code=key.chain_code, pub=key.public_key, depth=key.depth,
                  parent_fingerprint=key.parent_fingerprint, child_number=key.child_number)


def derive(root: ExtKey, path: str) -> ExtKey:
    """Follow a path such as "m/84'/1'/0'/0/5" (' or h marks hardened). Uses ckd_pub when root is public."""
    # TODO Step 2: split on '/', ' or h = hardened (+ HARDENED); ckd_priv if private, else ckd_pub
    raise NotImplementedError


def serialize(key: ExtKey, network: str = "mainnet") -> str:
    """78 bytes: version | depth | parent fingerprint | child number | chain code | key, then Base58Check."""
    # TODO Step 2: version | depth | parent fingerprint | child number | chain code | key, then base58check
    raise NotImplementedError


def p2wpkh_address(pubkey: bytes, hrp: str = "bc") -> str:
    """Native SegWit address: bech32 of witness version 0 and hash160(pubkey). hrp: bc, tb or bcrt."""
    return bech32_segwit_v0(hrp, hash160(pubkey))


# ---- Step 3: why accounts are hardened -----------------------------------------------------------
def recover_parent_private_key(parent_xpub: ExtKey, child_priv: int, index: int) -> int:
    """With a parent xpub and ONE non-hardened child private key, recover the parent private key.

    The child key is parent + IL, and IL comes from HMAC(chain code, parent pubkey || index): all public.
    """
    # TODO Step 3: recompute IL from the xpub's chain code and public key, subtract it mod N
    raise NotImplementedError
