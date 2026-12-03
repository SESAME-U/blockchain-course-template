# Lab 4: UTXOs and Script on a real Bitcoin node

Full instructions are in the Lab 4 handout. This file is your report: fill in the sections below.

## How to run

```bash
pytest -q lab4 -m "not stretch"     # core tests (27), each run starts its own throwaway regtest node
pytest -q lab4                      # core + stretch (30)
python lab4/demo.py                 # coins, change, fees and a double spend
python lab4/exercises/forgot_change.py
python lab4/regtest.py start        # a node of your own for exploring, data in .bitcoin/ (never committed)
```

## Author

- Name:
- Did you do the stretch goal (OP_CHECKMULTISIG)? yes / no
- AI tools used, and for what (or "none"):

## Demo transcript

Paste the full output of `python lab4/demo.py`. Your txids and addresses will differ from your neighbour's.

```text

```

## Q1. Where did Imen's 50 BTC go?

<!-- Use demo step 2. Imen wanted to send 1.2 BTC but her transaction spent 50 BTC. Explain the inputs, the two outputs and the change, and compare with the account balances of Lab 2. What does "balance" mean in a UTXO wallet? 5 to 8 sentences. -->

## Q2. The fee nobody wrote down

<!-- There is no fee field in a Bitcoin transaction. Where is the fee, and who collects it? Then run python lab4/exercises/forgot_change.py and paste its output. Why did Bitcoin Core refuse the first broadcast, who ended up with Imen's 49 BTC after the second, and could she get them back? 5 to 8 sentences. -->

## Q3. The double spend

<!-- Use demo steps 3 and 4. Why was the same-fee replacement refused and the 5,000 sat one accepted? What does that mean for a shop that hands over goods as soon as a payment shows up in the mempool? Link it to the fork you saw in Lab 3. 5 to 8 sentences. -->

## Exercise 1. Walk the stack

<!-- For a valid P2PKH spend, write the stack after each step: after script_sig, then after OP_DUP, OP_HASH160, the push, OP_EQUALVERIFY and OP_CHECKSIG. Then explain in 2 or 3 sentences why script_sig must contain only pushes. -->

| After | Stack (bottom to top) |
|---|---|
| script_sig | |
| OP_DUP | |
| OP_HASH160 | |
| push hash | |
| OP_EQUALVERIFY | |
| OP_CHECKSIG | |

## Exercise 2. Read two real transactions

<!-- On https://mempool.space, open the 10,000 BTC pizza transaction a1075db55d416d3ca199f55b6084e2115b9345e16c5cf302fc80e9d5fbf5d48d and one recent transaction of your choice (paste its txid). Fill in the table, then answer below it: which output of your transaction is probably the change, and why? -->

| | Pizza (2010) | Your transaction |
|---|---|---|
| txid | a1075db5…d48d | |
| Block height | | |
| Inputs / outputs | | |
| Script types | | |
| Size / vsize | | |
| Fee (sats) and fee rate (sat/vB) | | |
| Likely change output | | |
