"""Lab 1: a blockchain from scratch (student starter).

Blockchain et cryptomonnaies, SESAME University, week 1.
Field names follow Book 1, Lab 2: index, timestamp, data, previous_hash, nonce, hash.

Fill in every function marked TODO. Run the tests with:  pytest -q lab1
Do not change function names or signatures: the tests depend on them.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any

GENESIS_PREVIOUS_HASH = "0" * 64
GENESIS_TIMESTAMP = 0  # fixed, so every node computes the same genesis hash


def canonical_json(obj: Any) -> bytes:
    """Serialize obj the same way on every machine.

    TODO (step 2): use json.dumps with sorted keys, no whitespace between
    separators, ensure_ascii=False, then encode to UTF-8 bytes.
    Why it matters: see lab1/exercises/canonical_bug.py.
    """
    raise NotImplementedError


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Block:
    """One block: a header-like set of fields plus a list of data records."""

    def __init__(self, index: int, timestamp: int, data: list[dict], previous_hash: str, nonce: int = 0):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.compute_hash()

    def contents(self) -> dict:
        """Return a dict of every field the hash commits to.

        TODO (step 2): index, timestamp, data, previous_hash, nonce.
        Think: should the block's own hash be in this dict? Why not?
        """
        raise NotImplementedError

    def compute_hash(self) -> str:
        """TODO (step 2): SHA-256 (hex) of the canonical JSON of contents()."""
        raise NotImplementedError

    def to_dict(self) -> dict:
        return {**self.contents(), "hash": self.hash}

    @classmethod
    def from_dict(cls, d: dict) -> "Block":
        block = cls(d["index"], d["timestamp"], d["data"], d["previous_hash"], d["nonce"])
        block.hash = d["hash"]  # keep the stored hash so validation can check it
        return block

    def __repr__(self) -> str:
        return f"Block(#{self.index}, prev={self.previous_hash[:8]}, hash={self.hash[:8]})"


class Blockchain:
    def __init__(self) -> None:
        self.chain: list[Block] = [self.create_genesis_block()]

    @staticmethod
    def create_genesis_block() -> Block:
        """TODO (step 3): index 0, GENESIS_TIMESTAMP, empty data, GENESIS_PREVIOUS_HASH."""
        raise NotImplementedError

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, data: list[dict], timestamp: int | None = None) -> Block:
        """TODO (step 3): create the next block, linked to last_block, append it, return it.

        If timestamp is None, use int(time.time()). The tests pass a fixed timestamp
        so that hashes are reproducible.
        """
        raise NotImplementedError

    def first_invalid_index(self) -> int | None:
        """Return the index of the first block that breaks a rule, or None if valid.

        TODO (step 3). Rules, checked in order:
          - block 0 must be identical to a freshly created genesis block
          - for every block i >= 1:
              * its index must equal i
              * its stored hash must equal its recomputed hash
              * its previous_hash must equal the stored hash of block i - 1
        """
        raise NotImplementedError

    def is_valid(self) -> bool:
        return self.first_invalid_index() is None

    # Stretch goal (step 6): persistence
    def save(self, path: str | Path) -> None:
        """TODO (stretch): write the chain to a JSON file (a list of block dicts)."""
        raise NotImplementedError

    @classmethod
    def load(cls, path: str | Path) -> "Blockchain":
        """TODO (stretch): read the file, rebuild the blocks with Block.from_dict,
        and raise ValueError("refusing to load: block N is invalid") if validation fails.
        """
        raise NotImplementedError
