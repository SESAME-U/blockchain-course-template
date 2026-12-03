# Lab 3: Proof of Work, mining rewards and a three-node network

Full instructions are in the Lab 3 handout. This file is your report: fill in the sections below.

## How to run

```bash
pytest -q lab3 -m "not stretch"     # core tests (32)
pytest -q lab3                      # core + stretch (35)
python lab3/network.py              # three nodes, one fork, one orphaned payment
python lab3/attack.py               # most work beats longest; a majority double spend
python lab3/exercises/difficulty_timing.py
```

## Author

- Name:
- Did you do the stretch goal (next_difficulty)? yes / no
- AI tools used, and for what (or "none"):

## Network transcript

Paste the full output of `python lab3/network.py`. Your hashes will differ from your neighbour's.

```text

```

## Q1. The fork in network.py

<!-- After step 2, nodes A and B each have a block 2 and neither switches. Why not? After step 3, Imen's payment is gone from node A's chain. Where did it go, and what would a real node do with it? What should Sami have waited for before shipping the goods? 5 to 8 sentences. -->

## Q2. Most work, not longest

<!-- Use part 1 of attack.py. Explain why a node that picks the LONGEST chain can be fooled cheaply, and why summing work fixes it. Hint: think about what an attacker can do to the difficulty of a private chain. 4 to 6 sentences. -->

## Q3. The double spend

<!-- Use parts 2 and 3 of attack.py. Both of Mallory's payments were validly signed. What exactly did the honest node check, and why did it still accept the attacker's chain? What would Mallory need in the real Bitcoin network to do the same thing? 5 to 8 sentences. -->

## Exercise 1. Difficulty and time

<!-- Paste your table from difficulty_timing.py and commit difficulty_timing.png. How much does each extra bit cost? Look up the current Bitcoin network hash rate (cite the source and its date) and your own hashes per second, and estimate how long YOUR Codespace would take to find one Bitcoin block. Show the arithmetic. -->

## Exercise 2. How many confirmations?

<!-- The Port of Rades releases a container worth 40,000 TND once the payment has N confirmations. Using what you saw in attack.py, argue for a value of N. What does a larger N cost the port, and what does it cost the attacker? 4 to 6 sentences. -->
