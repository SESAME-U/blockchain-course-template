"""Lab 2: Merkle trees and inclusion proofs (instructor solution).

Rules, Bitcoin style but with single SHA-256:
  - leaves are txids (32 bytes each)
  - a parent is SHA-256(left || right)
  - a level with an odd number of nodes duplicates its last node
  - the root of an empty list is 64 zeros; the root of one leaf is that leaf
"""
from __future__ import annotations

import hashlib

EMPTY_ROOT = "0" * 64


def _h(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(left + right).digest()


def merkle_root(leaves: list[str]) -> str:
    if not leaves:
        return EMPTY_ROOT
    level = [bytes.fromhex(x) for x in leaves]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        level = [_h(level[i], level[i + 1]) for i in range(0, len(level), 2)]
    return level[0].hex()


def merkle_proof(leaves: list[str], index: int) -> list[tuple[str, str]]:
    """Sibling hashes from the leaf up to the root.

    Each step is (sibling_hex, side), where side is "L" if the sibling sits on the
    left of the running hash and "R" if it sits on the right.
    """
    if not 0 <= index < len(leaves):
        raise IndexError("leaf index out of range")
    level = [bytes.fromhex(x) for x in leaves]
    proof: list[tuple[str, str]] = []
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        if index % 2 == 0:
            proof.append((level[index + 1].hex(), "R"))
        else:
            proof.append((level[index - 1].hex(), "L"))
        level = [_h(level[i], level[i + 1]) for i in range(0, len(level), 2)]
        index //= 2
    return proof


def verify_proof(leaf: str, proof: list[tuple[str, str]], root: str) -> bool:
    """Recompute the root from one leaf and its proof. Needs nothing else from the block."""
    running = bytes.fromhex(leaf)
    for sibling_hex, side in proof:
        sibling = bytes.fromhex(sibling_hex)
        if side == "L":
            running = _h(sibling, running)
        elif side == "R":
            running = _h(running, sibling)
        else:
            return False
    return running.hex() == root
