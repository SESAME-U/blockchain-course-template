"""Lab 3: start three nodes, create a fork on purpose, and watch the most-work rule resolve it.

Run with: python lab3/network.py
"""
import subprocess
import sys
import time
from pathlib import Path

import requests
from ecdsa import SECP256k1, SigningKey

from transactions import address, make_transaction, public_key_hex

PORTS = {"A": 5001, "B": 5002, "C": 5003}
URL = {n: f"http://127.0.0.1:{p}" for n, p in PORTS.items()}
BITS = 14
IMEN = SigningKey.from_secret_exponent(0x1111, curve=SECP256k1)
SAMI = SigningKey.from_secret_exponent(0x2222, curve=SECP256k1)


def start_nodes():
    here = Path(__file__).parent
    procs = [subprocess.Popen([sys.executable, str(here / "node.py"), "--port", str(p), "--bits", str(BITS)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for p in PORTS.values()]
    for url in URL.values():
        for _ in range(100):
            try:
                requests.get(f"{url}/chain", timeout=1)
                break
            except requests.ConnectionError:
                time.sleep(0.1)
    return procs


def heads(label):
    print(label)
    for n, url in URL.items():
        c = requests.get(f"{url}/chain").json()
        print(f"  node {n}: length={c['length']}  work={c['work']:>6}  head={c['head'][:12]}")


def mine(n):
    b = requests.post(f"{URL[n]}/mine", json={"miner": f"miner-{n}"}).json()["block"]
    print(f"  node {n} mined block {b['index']}  hash={b['hash'][:12]}  txs={len(b['transactions'])}")


def resolve_all():
    for n, url in URL.items():
        r = requests.get(f"{url}/nodes/resolve").json()
        print(f"  node {n} resolve: replaced={r['replaced']}")


def imen_payment_on(n):
    blocks = requests.get(f"{URL[n]}/chain").json()["blocks"]
    return any(tx.get("sender") == public_key_hex(IMEN) for b in blocks for tx in b["transactions"])


procs = start_nodes()
try:
    for n in URL:
        requests.post(f"{URL[n]}/nodes/register", json={"nodes": [u for m, u in URL.items() if m != n]})

    print(f"Three nodes, minimum difficulty {BITS} bits (one block = {2**BITS} hashes of work)\n")
    print("1. Node A mines block 1; everyone resolves")
    mine("A")
    resolve_all()
    heads("   heads:")

    print("\n2. Imen pays Sami 50 through node A. A and B mine block 2 at the same time: a fork")
    requests.post(f"{URL['A']}/transactions", json=make_transaction(IMEN, address(public_key_hex(SAMI)), 50, 0))
    mine("A")
    mine("B")
    resolve_all()
    heads("   heads after resolve (equal work: nobody switches, C follows the first peer it asked):")
    print(f"   Imen's payment on node A's chain: {imen_payment_on('A')}")

    print("\n3. Node B finds block 3 on its branch; everyone resolves")
    mine("B")
    resolve_all()
    heads("   heads:")
    print(f"   Imen's payment on node A's chain: {imen_payment_on('A')}")
    print("   It was in A's block 2, which is now orphaned. One confirmation was not enough.")
finally:
    for p in procs:
        p.terminate()
