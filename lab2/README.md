# Lab 2: Signed transactions, Merkle proofs and a nonce-reuse attack

Full instructions are in the Lab 2 handout. This file is your report: fill in the sections below.

## How to run

```bash
pytest -q lab2 -m "not stretch"     # core tests (28)
pytest -q lab2                      # core + stretch (30)
python lab2/demo.py                 # forged, replayed, malleated and tampered transactions
python lab2/nonce_reuse.py "Your Full Name"
python lab2/exercises/proof_size.py
```

## Author

- Name:
- Did you do the stretch goal (prove_inclusion)? yes / no
- AI tools used, and for what (or "none"):

## Proof of key recovery

Paste the two lines printed by `python lab2/nonce_reuse.py "Your Full Name"`. Do not paste the private key.

```text
proof message      :
proof signature    :
```

## Q1. In demo scenario 5, the insider recomputed the Merkle root and every hash after it, and block 1 is still invalid. Which check catches it, and why can't the insider fix that one too?

<!-- 4 to 6 sentences. Quote the demo line. -->

## Q2. Explain the nonce-reuse attack in your own words.

<!-- Start from s = k^-1 (z + r d) mod n. Show how two signatures with the same r give k, then d. Then say what RFC 6979 changes and why. 6 to 10 lines. -->

## Q3. Signature malleability

<!-- Demo scenario 3b. Why would a replay check based on txid miss the malleated twin? What does the (sender, tx_nonce) rule rely on instead? Name one new problem that rule creates. 5 to 8 sentences. -->

## Exercise 1. Merkle proof size

<!-- From proof_size.py: how many hashes and bytes prove one transaction in a block of 1,000,000? Compare with downloading every txid. Why does this matter for a phone wallet? 3 to 5 sentences. -->

## Exercise 2. Nakamoto coefficient

<!-- Pick a public network. Estimate how many entities control more than 50% of mining or staking. Cite your source and its date. 3 to 5 sentences. -->
