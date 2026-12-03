"""Lab 5: Bitcoin's 80-byte block header and its Proof of Work (starter).

Two byte-order rules cause most of the bugs here:
  1. Integers in the header are little-endian (struct format "<I").
  2. Hashes are displayed big-endian but stored little-endian: reverse the bytes in both directions.
"""
from __future__ import annotations

import hashlib
import struct

# The genesis block, as every explorer shows it
GENESIS = {
    "version": 1,
    "prev_hash": "00" * 32,
    "merkle_root": "4a5e1e4baab89f3a32518a88c31bc87f618f76673e2cc77ab2127b7afdeda33b",
    "time": 1231006505,
    "bits": 0x1D00FFFF,
    "nonce": 2083236893,
}
GENESIS_HASH = "000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f"

# Block 840,000, the fourth halving (April 20, 2024): the raw header as served by an explorer
BLOCK_840000_RAW = bytes.fromhex(
    "00e05f2aab948491071265ad552351d0ad625745668da54b0172010000000000000000004f89a5d73bd4d488"
    "7f25981fe81892ccafda10c27f52d6f3dd28183a7c411b03b7072366194203177d9863ea")
BLOCK_840000_HASH = "0000000000000000000320283a032748cef8227873ff4872689bf23f1cda83a5"

MAX_TARGET_BITS = 0x1D00FFFF  # difficulty 1


def sha256d(data: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


# Step 1: the header
def serialize_header(h: dict) -> bytes:
    """version | prev_hash | merkle_root | time | bits | nonce  ->  exactly 80 bytes."""
    # TODO Step 1: struct.pack('<I', ...) for integers; bytes.fromhex(...)[::-1] for the two hashes
    raise NotImplementedError


def parse_header(raw: bytes) -> dict:
    """The inverse of serialize_header. Raises ValueError unless raw is exactly 80 bytes."""
    # TODO Step 1: the inverse of serialize_header; ValueError unless len(raw) == 80
    raise NotImplementedError


def block_hash(raw: bytes) -> str:
    """Double SHA-256 of the header, displayed big-endian (reversed)."""
    # TODO Step 1: sha256d(raw), reversed, as hex
    raise NotImplementedError


# Step 2: targets and difficulty
def bits_to_target(bits: int) -> int:
    """Decode the compact 'nBits' form: 1 exponent byte, 3 mantissa bytes. target = mantissa * 256**(exponent - 3)."""
    # TODO Step 2: exponent = bits >> 24, mantissa = bits & 0x007fffff; mind exponent <= 3
    raise NotImplementedError


def target_to_bits(target: int) -> int:
    """Encode a target in compact form, as Bitcoin Core's GetCompact does.

    If the mantissa's top bit would be set, it would read as a sign bit: shift one more byte.
    """
    # TODO Step 2: size in bytes, top 3 bytes as mantissa; if mantissa & 0x00800000, shift one more byte
    raise NotImplementedError


def difficulty(bits: int) -> float:
    """How many times harder than the easiest mainnet target (bits 0x1d00ffff, difficulty 1)."""
    # TODO Step 2: target of MAX_TARGET_BITS divided by the target of bits
    raise NotImplementedError


def meets_pow(raw: bytes) -> bool:
    """Bitcoin's rule: the hash, read as a number, must be LESS THAN OR EQUAL TO the target."""
    # TODO Step 2: int(block_hash(raw), 16) <= bits_to_target(<the header's bits>)
    raise NotImplementedError


# Step 3: mine
def mine_header(h: dict, max_tries: int = 2**32) -> dict:
    """Return a copy of h with the first nonce, from 0 up, whose header meets its own target."""
    # TODO Step 3: try nonce 0, 1, 2, ... and return a copy of h with the first one that meets the target
    raise NotImplementedError


def header_from_rpc(info: dict) -> dict:
    """Provided: turn a getblockheader result into the dict serialize_header expects."""
    return {"version": info["version"], "prev_hash": info.get("previousblockhash", "00" * 32),
            "merkle_root": info["merkleroot"], "time": info["time"], "bits": int(info["bits"], 16),
            "nonce": info["nonce"]}
