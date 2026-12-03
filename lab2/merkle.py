"""Lab 2: Merkle trees and inclusion proofs (student starter).

Rules, Bitcoin style but with single SHA-256:
  - leaves are txids (32 bytes each)
  - a parent is SHA-256(left || right)
  - a level with an odd number of nodes duplicates its last node
  - the root of an empty list is 64 zeros; the root of one leaf is that leaf

Fill in every function marked TODO. Do not rename functions or change signatures.
"""
from __future__ import annotations

import hashlib

EMPTY_ROOT = "0" * 64


def _h(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(left + right).digest()


def merkle_root(leaves: list[str]) -> str:
    # TODO (step 3: hash pairs level by level; duplicate the last node of an odd level)
    raise NotImplementedError

def merkle_proof(leaves: list[str], index: int) -> list[tuple[str, str]]:
    """Sibling hashes from the leaf up to the root.

    Each step is (sibling_hex, side), where side is "L" if the sibling sits on the
    left of the running hash and "R" if it sits on the right.
    """
    # TODO (step 3: collect (sibling_hex, side) at each level while climbing; side is where the SIBLING sits)
    raise NotImplementedError

def verify_proof(leaf: str, proof: list[tuple[str, str]], root: str) -> bool:
    """Recompute the root from one leaf and its proof. Needs nothing else from the block."""
    # TODO (step 3: fold the proof over the leaf; True if you land on root)
    raise NotImplementedError
