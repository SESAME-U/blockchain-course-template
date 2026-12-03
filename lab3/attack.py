"""Lab 3: a majority attacker rewrites history to double-spend (in-process simulation).

Run with: python lab3/attack.py
"""
import copy

from ecdsa import SECP256k1, SigningKey

from blockchain import Blockchain, total_work
from transactions import address, make_transaction, public_key_hex

BITS = 12
T0 = 1_767_225_600
MALLORY = SigningKey.from_secret_exponent(0x3333, curve=SECP256k1)
MALLORY_2 = SigningKey.from_secret_exponent(0x4444, curve=SECP256k1)  # another wallet Mallory controls
PORT = SigningKey.from_secret_exponent(0x5555, curve=SECP256k1)
addr = lambda sk: address(public_key_hex(sk))


def paid(chain, recipient):
    return any(tx.get("recipient") == recipient and tx.get("sender") == public_key_hex(MALLORY)
               for b in chain for tx in b.transactions[1:])


def show(label, bc):
    print(f"  {label:9} length={len(bc.chain)}  work={total_work(bc.chain):>6}  head={bc.last_block.hash[:12]}"
          f"  Port paid={paid(bc.chain, addr(PORT))}  Mallory_2 paid={paid(bc.chain, addr(MALLORY_2))}")


print("1. Most work, not longest")
long_chain, short_chain = Blockchain(min_bits=10), Blockchain(min_bits=10)
for i in range(3):
    long_chain.mine_block("miner-L", timestamp=T0 + i, bits=10)
for i in range(2):
    short_chain.mine_block("miner-S", timestamp=T0 + i, bits=12)
print(f"  long chain : {len(long_chain.chain) - 1} blocks at 10 bits, work={total_work(long_chain.chain)}")
print(f"  short chain: {len(short_chain.chain) - 1} blocks at 12 bits, work={total_work(short_chain.chain)}")
print(f"  node on the long chain adopts the short one: {long_chain.replace_chain(short_chain.chain)}")

print("\n2. Double spend with a private fork")
honest = Blockchain(min_bits=BITS)
honest.mine_block("honest", timestamp=T0)
attacker = Blockchain(min_bits=BITS)
attacker.chain = copy.deepcopy(honest.chain)  # Mallory forks from block 1, in secret

honest.add_transaction(make_transaction(MALLORY, addr(PORT), 30, 0))  # pays the Port of Rades
for i in range(3):
    honest.mine_block("honest", timestamp=T0 + 600 * (i + 1))
show("honest", honest)
print("  The Port sees its payment with 3 confirmations and releases the container.")

attacker.add_transaction(make_transaction(MALLORY, addr(MALLORY_2), 30, 0))  # same coins, same tx_nonce
for i in range(4):  # more hash power: one more block in the same time
    attacker.mine_block("mallory", timestamp=T0 + 600 * (i + 1) - 1)
show("attacker", attacker)

print("\n3. Mallory publishes her chain")
print(f"  honest node replaces its chain: {honest.replace_chain(attacker.chain)}")
show("honest", honest)
print("  The Port's payment is gone. Both transactions were validly signed; the chain with more work decided.")
