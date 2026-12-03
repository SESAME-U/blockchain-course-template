"""Lab 5 demo: real Bitcoin headers, difficulty, issuance and the attacker's odds.

Run with: python lab5/demo.py      (needs your header.py and economics.py)
"""
import time

from economics import COIN, attacker_success, expected_blocks, halving_heights, max_supply, prob_no_block, subsidy, supply_at
from header import (BLOCK_840000_RAW, GENESIS, bits_to_target, block_hash, difficulty, meets_pow, mine_header,
                    parse_header, serialize_header)


def zero_bits(hash_hex):
    return 256 - int(hash_hex, 16).bit_length()


print("1. The genesis block, rebuilt from its six fields")
raw = serialize_header(GENESIS)
print(f"  80 bytes: {raw.hex()[:40]}…{raw.hex()[-24:]}")
print(f"  hash    : {block_hash(raw)}")
print(f"  bits 0x{GENESIS['bits']:08x} -> target needs {zero_bits(f'{bits_to_target(GENESIS['bits']):064x}')} leading zero bits; "
      f"the hash has {zero_bits(block_hash(raw))}. Meets target: {meets_pow(raw)}")

print("\n2. Block 840,000, the fourth halving")
h = parse_header(BLOCK_840000_RAW)
print(f"  time {h['time']}  bits 0x{h['bits']:08x}  nonce {h['nonce']}")
print(f"  hash {block_hash(BLOCK_840000_RAW)}  ({zero_bits(block_hash(BLOCK_840000_RAW))} leading zero bits)")
d = difficulty(h["bits"])
print(f"  difficulty {d:,.0f}  ->  about {d * 2**32:.2e} hashes expected per block")
print(f"  meets target: {meets_pow(BLOCK_840000_RAW)};  same header with nonce 0: {meets_pow(serialize_header({**h, 'nonce': 0}))}")

print("\n3. Mining a header at bits 0x1f00ffff (difficulty about 1.5e-5)")
t = time.perf_counter()
mined = mine_header({**GENESIS, "bits": 0x1F00FFFF, "nonce": 0})
print(f"  nonce {mined['nonce']:,} after {time.perf_counter() - t:.2f} s  hash {block_hash(serialize_header(mined))[:20]}…")

print("\n4. Issuance")
actual = {1: "Nov 28, 2012", 2: "Jul 9, 2016", 3: "May 11, 2020", 4: "Apr 20, 2024"}
for era, start in enumerate(halving_heights()[:6]):
    approx = 2009 + start * 10 / (60 * 24 * 365.25)
    print(f"  era {era}: from block {start:>9,}  {subsidy(start) / COIN:>9} BTC per block  "
          f"~{approx:.1f} at 10 min/block" + (f"  (actual: {actual[era]})" if era in actual else ""))
print(f"  last era: block {halving_heights()[-1]:,}, {subsidy(halving_heights()[-1])} sat per block")
print(f"  issued by block 840,000: {supply_at(840_000) / COIN:,.8f} BTC = {supply_at(840_000) / max_supply():.2%} of the cap")
print(f"  the cap: {max_supply():,} sats = {max_supply() / COIN:,.8f} BTC")

print("\n5. A miner with 4% of the hash rate")
print(f"  expected blocks per day {expected_blocks(0.04, 24):.2f};  chance of none in a day {prob_no_block(0.04, 24):.4%};  "
      f"subsidy per day {expected_blocks(0.04, 24) * subsidy(840_000) / COIN:.2f} BTC")

print("\n6. An attacker with share q, z blocks behind (whitepaper, section 11)")
print("   z   " + "   ".join(f"q={q:.2f}  " for q in (0.1, 0.3)))
for z in (0, 1, 2, 3, 4, 5, 6, 10):
    print(f"  {z:>2}   " + "   ".join(f"{attacker_success(q, z):.7f}" for q in (0.1, 0.3)))
