# Lab 6: HD wallets, a 2-of-3 treasury, and reading real transactions

Full instructions are in the Lab 6 handout. This file is your report: fill in the sections below.

## How to run

```bash
pytest -q lab6 -m "not stretch"     # core tests (29); each run starts its own throwaway regtest node
pytest -q lab6                      # core + stretch (32)
python lab6/demo.py                 # seed phrase, key tree, leaked key, 2-of-3 treasury
python lab6/exercises/inspect_tx.py <txid>
```

Never paste a seed phrase, an xprv or a tprv into this file, not even a regtest one. The grader flags it.

## Author

- Name:
- Did you do the stretch goal (change_guess)? yes / no
- AI tools used, and for what (or "none"):

## Demo transcript

Paste the full output of `python lab6/demo.py`.

```text

```

## Q1. Twelve words

<!-- What exactly do the 12 words encode (how many bits of entropy, how many of checksum)? Use demo step 1 to explain what the checksum is for. What does the optional passphrase add, and what new way to lose your money does it create? Where would you advise a company to keep the words? 5 to 8 sentences. -->

## Q2. One leaked key

<!-- Explain demo step 3: which two pieces of information were enough to recover the whole account key, and why? Why does BIP84 harden the purpose, coin and account levels? A shop gives its account xpub to its web server so the server can show a fresh address per order. Is that safe? What must never happen next? 5 to 8 sentences. -->

## Q3. The treasury

<!-- Use demo step 4. Why is the treasury wallet watch-only? What can one dishonest officer do alone, and what can two do? What happens if Nour loses her laptop? Compare the treasury payment's vsize with Lab 4's single-key payment (141 vB) and explain the difference, including the empty first witness item. 6 to 10 sentences. -->

## Exercise 1. How many transactions fit in a block?

<!-- A block holds at most 4,000,000 weight units, and vsize = weight / 4. Using Lab 4's 141 vB payment and this lab's 189 vB treasury payment, compute the most transactions of each kind a block could hold and the transactions per second that gives at one block every 10 minutes. Show the arithmetic. Then say in 2 or 3 sentences what the Lightning Network changes about that limit (Book 2, Chapter 7). -->

## Exercise 2. Read three real transactions

<!-- Run inspect_tx.py on: (1) the pizza transaction a1075db55d416d3ca199f55b6084e2115b9345e16c5cf302fc80e9d5fbf5d48d, (2) a transaction that spends a P2WSH multisig input (mempool.space tags them "Multisig 2 of 3" or similar: find one in a recent block), and (3) a transaction with a Taproot (P2TR) output. Paste the three full txids and outputs below, then fill in the table. -->

| | Pizza | Multisig spend | Taproot |
|---|---|---|---|
| txid (first 12 characters) | a1075db55d41 | | |
| Input types | | | |
| Fee rate (sat/vB) | | | |
| Multisig policy, if any | | | |
| Change guess, and do you agree? | | | |
