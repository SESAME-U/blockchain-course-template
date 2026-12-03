# Lab 7: Ethereum, the EVM and a first contract with Hardhat 3

Full instructions are in the Lab 7 handout. This file is your report: fill in the sections below.

## How to run

```bash
cd lab7
npm ci                                            # once: installs Hardhat 3, viem and forge-std
npx hardhat test solidity                          # 22 Solidity tests
npx hardhat test nodejs test/ShipmentRegistry.ts   # 4 integration tests (core total: 26)
npx hardhat test nodejs test/Packing.ts            # 2 stretch tests
npx hardhat run scripts/gas-report.ts              # step 4
npx hardhat node                                   # step 5, then in another terminal: python lab7/py/account_model.py
```

Never put a private key or a seed phrase in this repository. Week 8 shows how Hardhat keeps a deployment key out of your files.

## Author

- Name:
- Did you do the stretch goal (pack the struct)? yes / no
- AI tools used, and for what (or "none"):

## Gas report

Paste the full output of `npx hardhat run scripts/gas-report.ts`.

```text

```

## Account model transcript

Paste the full output of `python lab7/py/account_model.py`.

```text

```

## Q1. Accounts, not coins

<!-- Use the account model transcript. Where did the fee go, and why is there no change output? What exactly does the nonce do, and why was the replay refused? Compare with Lab 2's tx_nonce and Lab 4's UTXOs: what does each model make easy, and what does it make hard? 6 to 10 sentences. -->

## Q2. What costs gas, and why

<!-- Use your gas report. Explain at least five of its rows: the 21,000 floor, the first write to a storage slot against an update, the refund when a slot goes back to zero, string against hash against event, loose against packed, and the loop. Why is storage priced so much higher than everything else? What risk does a loop over a growing array create? 8 to 12 sentences. -->

## Q3. Who can do what in ShipmentRegistry?

<!-- List each function, who may call it and what stops everyone else. What happens if the port authority's key is stolen? Why is the bill of lading stored as a hash, not as text? Once deployed, how would you fix a bug in this contract? 6 to 10 sentences. -->

## Exercise 1. Gas statistics

<!-- Run `npx hardhat test solidity --gas-stats` and paste the ShipmentRegistry table. Which function costs the most and why? Why is createShipment's minimum lower than its average? The figures don't include the 21,000 base cost of a transaction: check that against the gas report. -->

## Exercise 2. Gas in money

<!-- Look up today's typical gas price on Ethereum mainnet and the ETH price in USD (cite both sources and the date). Using your own numbers, what would deploying ShipmentRegistry cost, and what would one container's full journey cost (1 creation, 2 handovers, 3 status updates)? Who should pay, and would the port accept it? 4 to 6 sentences. -->
