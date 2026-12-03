# Lab 10: The same contract on two layers

Full instructions are in the Lab 10 handout. This file is your report: fill in the sections below.

## How to run

```bash
cd lab10
npm ci                                                          # once
cp ../lab9/contracts/TradeToken.sol contracts/                  # your own Lab 9 token
npx hardhat test nodejs test/fees.ts                            # 5 fee tests, simulated L1 and L2
cd .. && pytest -q lab10 -m "not stretch" && cd lab10           # 8 comparison tests
npx hardhat run scripts/five-tx.ts --network sepolia            # step 3, real L1 testnet
npx hardhat run scripts/five-tx.ts --network opSepolia          # step 3, real L2 testnet (or baseSepolia)
python ../lab10/py/compare.py results/sepolia.json results/opSepolia.json
```

The same private key signs on both testnets: it lives in Hardhat's encrypted keystore, never in this repository. Commit the two `results/*.json` files from the testnets: they are your evidence.

## Author

- Name:
- L2 you used (opSepolia or baseSepolia):
- Did you do the stretch goal (rebuild the L1 data fee)? yes / no
- AI tools used, and for what (or "none"):

## Comparison table

Paste the output of `compare.py` for your two testnet runs.

## Q1. Where the L2 fee comes from

<!-- Use your own numbers. The L2 fee has two parts: name them, say who receives each one, and say which part dominated each of your five transactions. Why does the deployment have a much larger L1 data fee than a transfer, while the gas used is identical on both chains? 6 to 10 sentences. -->

## Q2. What the L2 trusts

<!-- Your L2 transaction was confirmed in about two seconds. Final in what sense? What would have to happen for it to be reverted, and how long is the window on an optimistic rollup? What does the sequencer control, and what can it not do? Compare with Sepolia's finality after two epochs. 6 to 10 sentences. -->

## Q3. Money on mainnet

<!-- Testnet gas prices are not real prices. Look up today's typical gas price on Ethereum mainnet and the typical fee of a token transfer on your L2's mainnet (cite both sources and the date). What would your five transactions cost on each, in USD? For the supply-chain finance case of week 9, which layer would you choose, and what would you have to accept in exchange? 5 to 8 sentences. -->
