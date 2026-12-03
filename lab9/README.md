# Lab 9: An ERC-20 token, a minimal dApp and an AMM by hand

Full instructions are in the Lab 9 handout. This file is your report: fill in the sections below.

## How to run

```bash
cd lab9
npm ci                                              # once
npx hardhat test solidity test/TradeToken.t.sol     # 13 token tests
npx hardhat test nodejs test/frontend.ts            # 6 front-end tests
cd .. && pytest -q lab9 -m "not stretch" && cd lab9 # 18 AMM tests
npx hardhat test solidity test/Permit.t.sol         # stretch: 3 permit tests (+ 2 stretch AMM tests)
npm run dev                                         # the page, on port 5173
```

Your Sepolia RPC URL, private key and Etherscan API key live in Hardhat's encrypted keystore, never in this repository. A contract address is public and safe to commit; a key never is.

## Author

- Name:
- Teammate who received your tokens:
- Did you do the stretch goal (permit and impermanent loss)? yes / no
- AI tools used, and for what (or "none"):

## Sepolia deployment

- TradeToken address:
- Etherscan link showing the verified source:
- Hash of your transfer to your teammate:
- Hash of a transfer sent from your web page:

## Front end

Commit a screenshot of your page after a transfer as `lab9/frontend.png`, showing your balance and the transfer list.

## AMM report

Paste the output of `python lab9/py/amm.py`.

```text

```

## Q1. One transfer, end to end

<!-- Follow one transfer sent from your page: what token.js asked the wallet (which EIP-1193 requests), what MetaMask showed you and what it did not show, what reached the RPC node, and when the Transfer event appeared in your list. Which values does your page take on trust from the RPC node? 6 to 10 sentences. -->

## Q2. Price impact and slippage

<!-- Use your AMM report. Why does the average price get worse as the trade grows, and why is impact a matter of share of the pool and not of absolute size? What does min_amount_out protect against, and what does a sandwich attacker do when the tolerance is too wide? Where does the 0.3 % fee go? 6 to 10 sentences. -->

## Q3. Tokenized invoices

<!-- In the lecture's supply-chain finance case, a supplier's invoice is tokenized so a funder can pay early. Would you make an invoice an ERC-20, an ERC-721 or an ERC-1155, and why? What must stay off chain? Which controls in your TradeToken (cap, onlyOwner) would a funder care about, and who should own the contract? 5 to 8 sentences. -->

## Exercise 1. The approve race

<!-- Explain the race when an allowance is changed from N to M with approve, step by step, with numbers. How do the "set to zero first" and increase/decrease patterns change it, and what does EIP-2612 permit change? -->

## Exercise 2. A price from one pool

<!-- Why does a lending protocol that reads its collateral price from a single AMM pool invite a flash-loan attack? Walk through the attack in four steps, with your Pool class if you like, and name two defences. -->
