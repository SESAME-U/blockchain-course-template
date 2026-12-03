"""Exercise 1: why serialization must be canonical.

Two nodes receive the same record but build the dict in a different order.
Run with: python lab1/exercises/canonical_bug.py
"""
import hashlib
import json

record_node_a = {"from": "Imen", "to": "Sami", "amount": 50}
record_node_b = {"amount": 50, "to": "Sami", "from": "Imen"}  # same content, other key order

print("Same content?", record_node_a == record_node_b)

naive_a = hashlib.sha256(json.dumps(record_node_a).encode()).hexdigest()
naive_b = hashlib.sha256(json.dumps(record_node_b).encode()).hexdigest()
print("Naive json.dumps     -> same hash?", naive_a == naive_b)
print("  node A:", naive_a[:16], " node B:", naive_b[:16])


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


canon_a = hashlib.sha256(canonical(record_node_a)).hexdigest()
canon_b = hashlib.sha256(canonical(record_node_b)).hexdigest()
print("Canonical serializer -> same hash?", canon_a == canon_b)
print("  node A:", canon_a[:16], " node B:", canon_b[:16])
