"""Lab 3: Proof of Work, a coinbase reward, and the most-work rule (starter).

What changed since Lab 2:
  - every block carries difficulty_bits and must be mined: its hash must be below 2**(256 - bits)
  - the first transaction of a block is a coinbase paying the miner
  - a node replaces its chain only with a VALID chain that has MORE total work
"""
from __future__ import annotations

import time

from merkle import merkle_root
from transactions import canonical_json, sha256, txid, verify_transaction

GENESIS_PREVIOUS_HASH = "0" * 64
GENESIS_TIMESTAMP = 0
COINBASE = "COINBASE"
REWARD = 50


def target(bits: int) -> int:
    """A block with `bits` of difficulty needs int(hash) < target. Each extra bit halves the target."""
    return 2 ** (256 - bits)


def coinbase(miner_address: str, height: int) -> dict:
    """The miner's reward. Unsigned on purpose: no one owned these coins before."""
    return {"sender": COINBASE, "recipient": miner_address, "amount": REWARD, "tx_nonce": height}


class Block:
    def __init__(self, index: int, timestamp: int, transactions: list[dict], previous_hash: str,
                 difficulty_bits: int, nonce: int = 0):
        self.index = index
        self.timestamp = timestamp
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.difficulty_bits = difficulty_bits
        self.nonce = nonce
        self.merkle_root = merkle_root([txid(tx) for tx in transactions])
        self.hash = self.compute_hash()

    def header(self) -> dict:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "merkle_root": self.merkle_root,
            "difficulty_bits": self.difficulty_bits,
            "nonce": self.nonce,
        }

    def compute_hash(self) -> str:
        return sha256(canonical_json(self.header())).hex()

    def meets_target(self) -> bool:
        # TODO Step 1: True when the hash, read as an integer, is below target(self.difficulty_bits)
        raise NotImplementedError

    def work(self) -> int:
        """Expected number of hashes needed to find this block."""
        # TODO Step 1: 2 to the power of difficulty_bits
        raise NotImplementedError

    def mine(self) -> int:
        """Try nonces 0, 1, 2, ... until the hash is below the target. Return the number of attempts."""
        # TODO Step 1: start at nonce 0, recompute self.hash after every change,
        # stop when meets_target() is True, and return how many hashes you computed.
        raise NotImplementedError

    def to_dict(self) -> dict:
        return {**self.header(), "transactions": self.transactions, "hash": self.hash}

    @classmethod
    def from_dict(cls, d: dict) -> "Block":
        b = cls(d["index"], d["timestamp"], d["transactions"], d["previous_hash"], d["difficulty_bits"], d["nonce"])
        b.merkle_root = d["merkle_root"]  # keep what the sender claims, so validation can check it
        b.hash = d["hash"]
        return b


def create_genesis_block() -> Block:
    return Block(0, GENESIS_TIMESTAMP, [], GENESIS_PREVIOUS_HASH, difficulty_bits=0)


def first_invalid_index(blocks: list[Block], min_bits: int) -> int | None:
    """Validate a whole chain, ours or a peer's. Return the first bad index, or None."""
    if not blocks:
        return 0
    g, genesis = blocks[0], create_genesis_block()
    if g.header() != genesis.header() or g.hash != genesis.hash or g.transactions:
        return 0
    used: set[tuple[str, int]] = set()
    for i in range(1, len(blocks)):
        b, prev = blocks[i], blocks[i - 1]
        if b.index != i or b.previous_hash != prev.hash:
            return i
        if b.merkle_root != merkle_root([txid(tx) for tx in b.transactions]):
            return i
        if b.hash != b.compute_hash():
            return i
        # TODO Step 2a, Proof of Work: reject the block if its difficulty_bits is below min_bits
        #   or if its hash does not meet its own target.

        # TODO Step 2b, coinbase: the first transaction must exist, have sender COINBASE,
        #   amount REWARD, tx_nonce equal to the block height i, and no "signature" field.
        txs = b.transactions
        for tx in txs[1:]:
            if tx.get("sender") == COINBASE or not verify_transaction(tx):
                return i
            key = (tx["sender"], tx["tx_nonce"])
            if key in used:
                return i
            used.add(key)
    return None


def total_work(blocks: list[Block]) -> int:
    """The fork-choice score: the sum of every block's work. Not the length."""
    # TODO Step 4: add up work() for every block except genesis
    raise NotImplementedError


class Blockchain:
    def __init__(self, min_bits: int = 16) -> None:
        self.min_bits = min_bits
        self.chain: list[Block] = [create_genesis_block()]
        self.mempool: list[dict] = []

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def used_nonces(self) -> set[tuple[str, int]]:
        return {(tx["sender"], tx["tx_nonce"]) for b in self.chain for tx in b.transactions[1:]}

    def add_transaction(self, tx: dict) -> None:
        """Accept a signed transaction into the mempool, or raise ValueError."""
        if tx.get("sender") == COINBASE or not verify_transaction(tx):
            raise ValueError("invalid signature in transaction")
        key = (tx["sender"], tx["tx_nonce"])
        if key in self.used_nonces() or key in {(t["sender"], t["tx_nonce"]) for t in self.mempool}:
            raise ValueError("replayed transaction")
        self.mempool.append(tx)

    def mine_block(self, miner_address: str, timestamp: int | None = None, bits: int | None = None) -> Block:
        """Coinbase + mempool, mined at `bits` (default: the network minimum), appended to our chain."""
        height = self.last_block.index + 1
        block = Block(
            index=height,
            timestamp=int(time.time()) if timestamp is None else timestamp,
            transactions=[coinbase(miner_address, height)] + self.mempool,
            previous_hash=self.last_block.hash,
            difficulty_bits=self.min_bits if bits is None else bits,
        )
        block.mine()
        self.chain.append(block)
        self.mempool = []
        return block

    def replace_chain(self, candidate: list[Block]) -> bool:
        """Adopt `candidate` only if it is valid AND has strictly more total work than ours."""
        # TODO Step 4: refuse an invalid candidate; refuse one whose total work is not
        # strictly greater than ours (length does not matter); otherwise adopt it and return True.
        raise NotImplementedError

    def to_list(self) -> list[dict]:
        return [b.to_dict() for b in self.chain]

    @staticmethod
    def blocks_from_list(records: list[dict]) -> list[Block]:
        return [Block.from_dict(r) for r in records]


# Stretch goal: difficulty retargeting
def next_difficulty(blocks: list[Block], window: int, target_seconds: int, min_bits: int) -> int:
    """Bits for the next block. Look at the last `window` block intervals:
    average under target/2 -> one bit harder; over target*2 -> one bit easier (never under min_bits);
    otherwise unchanged. With fewer than window + 1 mined blocks, keep the last block's bits."""
    # TODO Step 6 (stretch)
    raise NotImplementedError
