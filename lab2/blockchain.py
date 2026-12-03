"""Lab 2: the Lab 1 chain, now with signed transactions and a Merkle root (student starter).

What changed since Lab 1:
  - a block's data is a list of signed transactions
  - the header commits to the transactions through merkle_root, not by hashing them directly
  - validation also checks the Merkle root and every signature
  - each (sender, tx_nonce) pair can be used once, so a signed payment can't be replayed

Fill in every function marked TODO. Do not rename functions or change signatures.
"""
from __future__ import annotations

import time

from merkle import merkle_proof, merkle_root
from transactions import canonical_json, sha256, txid, verify_transaction

GENESIS_PREVIOUS_HASH = "0" * 64
GENESIS_TIMESTAMP = 0


class Block:
    def __init__(self, index: int, timestamp: int, transactions: list[dict], previous_hash: str, nonce: int = 0):
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.merkle_root = self.compute_merkle_root()
        self.hash = self.compute_hash()

    def compute_merkle_root(self) -> str:
        return merkle_root([txid(tx) for tx in self.transactions])

    def header(self) -> dict:
        """What the block hash commits to. The transactions enter only through merkle_root."""
        # TODO (step 4: index, timestamp, previous_hash, merkle_root, nonce. NOT the transactions)
        raise NotImplementedError

    def compute_hash(self) -> str:
        return sha256(canonical_json(self.header())).hex()

    def __repr__(self) -> str:
        return f"Block(#{self.index}, txs={len(self.transactions)}, root={self.merkle_root[:8]}, hash={self.hash[:8]})"


class Blockchain:
    def __init__(self) -> None:
        self.chain: list[Block] = [self.create_genesis_block()]

    @staticmethod
    def create_genesis_block() -> Block:
        return Block(0, GENESIS_TIMESTAMP, [], GENESIS_PREVIOUS_HASH)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, transactions: list[dict], timestamp: int | None = None) -> Block:
        """Refuse a block that contains an invalid signature. Return the new block."""
        # TODO (step 4: refuse a bad signature with ValueError('invalid signature in transaction'); refuse a (sender, tx_nonce) pair already used in the chain or twice in this block with ValueError('replayed transaction'); then append and return the block)
        raise NotImplementedError

    def used_nonces(self) -> set[tuple[str, int]]:
        """Every (sender, tx_nonce) pair already in the chain. Each may be used once."""
        return {(tx["sender"], tx["tx_nonce"]) for b in self.chain for tx in b.transactions}

    def first_invalid_index(self) -> int | None:
        # TODO (step 4: the Lab 1 rules, plus: Merkle root matches, every signature valid, no (sender, tx_nonce) pair used twice. Return the first bad index or None)
        raise NotImplementedError

    def is_valid(self) -> bool:
        return self.first_invalid_index() is None

    # Stretch goal: light-client inclusion proofs
    def prove_inclusion(self, tx_id: str) -> tuple[int, list[tuple[str, str]]]:
        """Return (block index, Merkle proof) for a txid. Raise KeyError if it isn't in the chain."""
        # TODO (stretch: find the block holding tx_id and return (block.index, merkle_proof(...)); raise KeyError if absent)
        raise NotImplementedError
