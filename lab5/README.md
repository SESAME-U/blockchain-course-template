# Lab 5: Proof of Work in real Bitcoin, and the economics behind it

Full instructions are in the Lab 5 handout. This file is your report: fill in the sections below.

## How to run

```bash
pytest -q lab5 -m "not stretch"     # core tests (22)
pytest -q lab5                      # core + stretch (25)
python lab5/demo.py                 # genesis, block 840,000, mining, issuance, the attacker's odds
python lab5/exercises/issuance.py   # saves lab5/exercises/issuance.png
```

## Author

- Name:
- Did you do the stretch goal (next_target)? yes / no
- AI tools used, and for what (or "none"):

## Demo transcript

Paste the full output of `python lab5/demo.py`.

```text

```

## Q1. The genesis block, byte by byte

<!-- Using your own serialize_header, explain the two byte-order rules with one concrete example each from the genesis header (quote the bytes). Then: its target needs 32 leading zero bits and its hash has 43. Was Satoshi lucky, or did he do more work than needed? 5 to 8 sentences. -->

## Q2. What a difficulty of 86 trillion means

<!-- Use block 840,000 from the demo. Explain what the difficulty number measures, how bits 0x17034219 becomes a target, and why the expected work per block is about difficulty x 2^32. Compare with regtest's bits 0x207fffff, and with your Codespace estimate from Lab 3 Exercise 1. 5 to 8 sentences. -->

## Q3. Who pays for security after the subsidy?

<!-- The subsidy halves every 210,000 blocks and is 3.125 BTC since April 2024. Using demo step 5, say what a 4% miner earns per day from the subsidy, and how often such a miner goes a whole day without a block. Why do miners join pools? What has to replace the subsidy over time, and what happens to the security of the chain if it doesn't? 6 to 10 sentences. -->

## Exercise 1. The 21 million cap

<!-- Commit lab5/exercises/issuance.png. Why is the cap 2,099,999,997,690,000 sats and not exactly 21 million BTC? What share had been issued by block 840,000? When does the last satoshi get issued, approximately, and why can't anyone add more? 4 to 6 sentences. -->

## Exercise 2. Confirmations, with numbers this time

<!-- Using attacker_success, find the smallest z with a success chance below 0.1% for q = 0.10, 0.20 and 0.30, and paste the code you used. Then revisit your answer to Lab 3 Exercise 2 (the Port of Rades): keep or change your N, and say why. 4 to 6 sentences. -->
