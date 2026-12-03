"""Exercise 1: how big is a Merkle proof compared with the block it proves?

Run with: python lab2/exercises/proof_size.py
"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from merkle import merkle_proof, merkle_root, verify_proof  # noqa: E402

print(f"{'transactions':>14} {'proof hashes':>13} {'proof bytes':>12} {'all txids bytes':>16}")
for n in (1, 2, 3, 8, 1_000, 4_000, 1_000_000):
    leaves = [hashlib.sha256(str(i).encode()).hexdigest() for i in range(n)]
    proof = merkle_proof(leaves, n // 2)
    assert verify_proof(leaves[n // 2], proof, merkle_root(leaves))
    print(f"{n:>14,} {len(proof):>13} {32 * len(proof):>12,} {32 * n:>16,}")
