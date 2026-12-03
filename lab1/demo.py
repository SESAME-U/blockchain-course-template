"""Live demo for week 1: build a chain, then tamper with it three ways.

Run with: python lab1/demo.py
"""
from blockchain import Blockchain

T0 = 1_767_225_600  # 2026-01-01 00:00:00 UTC


def show(bc: Blockchain) -> None:
    for b in bc.chain:
        print(f"  #{b.index}  prev={b.previous_hash[:12]}  hash={b.hash[:12]}  data={b.data}")
    bad = bc.first_invalid_index()
    print(f"  valid: {bc.is_valid()}   first invalid block: {bad}\n")


def build() -> Blockchain:
    bc = Blockchain()
    bc.add_block([{"from": "Imen", "to": "Sami", "amount": 50}], timestamp=T0)
    bc.add_block([{"from": "Sami", "to": "Port of Rades", "amount": 20}], timestamp=T0 + 600)
    bc.add_block([{"from": "Port of Rades", "to": "Imen", "amount": 5}], timestamp=T0 + 1200)
    return bc


print("1. A fresh chain")
bc = build()
show(bc)

print("2. Change the amount in block 2 (20 -> 2000)")
bc.chain[2].data[0]["amount"] = 2000
show(bc)

print("3. Same change, and the attacker recomputes block 2's hash")
bc.chain[2].hash = bc.chain[2].compute_hash()
show(bc)

print("4. Rewrite the LAST block and recompute its hash")
bc = build()
bc.chain[-1].data[0]["amount"] = 5000
bc.chain[-1].hash = bc.chain[-1].compute_hash()
show(bc)
print("   Nothing catches case 4 yet. That is the problem week 3 solves.")
