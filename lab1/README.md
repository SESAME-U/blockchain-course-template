# Lab 1: A blockchain from scratch in Python

Full instructions are in the Lab 1 handout. This file is your report: fill in the sections below.

## How to run

```bash
pytest -q lab1 -m "not stretch"   # core tests (14)
pytest -q lab1                    # core + stretch (16)
python lab1/demo.py               # the four tampering scenarios
python lab1/exercises/canonical_bug.py
```

## Team / author

- Name:
- Did you do the stretch goal (save and load)? yes / no
- AI tools used, and for what (or "none"):

## Q1. Why must `contents()` leave out the block's own hash?

<!-- 3 to 5 sentences -->

## Q2. In `demo.py`, scenario 3 is caught at block 3 but scenario 4 is not caught at all. Explain why, using the printed hashes. Then say what an attacker would have to do to change block 1 without being caught, and how much work that is in this lab's code.

<!-- 5 to 8 sentences. Paste the relevant demo.py output lines as evidence. -->

## Q3. Name one thing this chain must add before people who don't trust each other can rely on it.

<!-- 3 to 5 sentences. Be specific: which attack does your addition stop, and which does it not? -->

## Exercise 2. Do you need a blockchain?

<!-- Three sentences per case: who writes, do they trust each other, is there a trusted third party, your verdict. -->

1. Appointment booking for one private hospital:
2. Letters of credit exchanged among five banks in three countries:
3. Temperature sensor logs inside one factory, read only by that factory's engineers:
