# Lab 8: Test, attack, fix, analyze, deploy

Full instructions are in the Lab 8 handout. This file is your report: fill in the sections below.

## How to run

```bash
cd lab8
npm ci                                                          # once
npx hardhat test solidity test/Vault.t.sol test/Attack.t.sol    # the 21 course tests
npx hardhat test solidity test/student/MyVault.t.sol            # your own tests (step 1)
npx hardhat test solidity test/student/MyVault.t.sol --coverage # coverage of Vault by your tests
npx hardhat test nodejs test/Pause.ts                           # 3 stretch tests
npx hardhat build --no-tests && slither . --hardhat-ignore-compile --filter-paths node_modules   # step 4
```

Your Sepolia RPC URL, private key and Etherscan API key live in Hardhat's encrypted keystore (`npx hardhat keystore set ...`), never in this repository. Attacker.sol is for local tests only: never deploy it to a public network.

## Author

- Name:
- Did you do the stretch goal (pause)? yes / no
- AI tools used, and for what (or "none"):

## Coverage

Paste the coverage table from `npx hardhat test solidity test/student/MyVault.t.sol --coverage`.

```text

```

## Attack transcript

Paste the output of `npx hardhat test solidity test/Attack.t.sol` after step 3.

```text

```

## Slither triage

One row per finding. Verdict is fixed, accepted (with a reason) or false positive (with a reason).

| Detector | Contract and line | Severity | Verdict | Reason |
| --- | --- | --- | --- | --- |
| | | | | |

## Sepolia deployment

- Vault address:
- Deployment transaction hash:
- Etherscan link showing the verified source:

## Q1. Anatomy of the drain

<!-- Walk through the attack in order, with your numbers: who deposits what, how many times withdraw() runs, when balanceOf is finally set to zero, and where the 31 ETH ends up. Why did the contractor's own test (test_TheBugIsInTheVaultNotInTheTests) pass? 6 to 10 sentences. -->

## Q2. Two defences

<!-- Your PatchedVault has two independent defences. Explain each one, and show which test proves each one is there. If you could keep only one, which, and why do auditors still want both? Why does Vault refuse plain ETH, and why did you check the return value of call? 6 to 10 sentences. -->

## Q3. Keys and the escrow desk

<!-- Where exactly is your Sepolia private key stored now, and what would have happened if you had put it in hardhat.config.ts and pushed? For the trade-settlement escrow in the lecture: which bug would cost the most, and who would notice first? 5 to 8 sentences. -->

## Exercise 1. Checks-effects-interactions

<!-- Rewrite exercises/Refunds.sol claimRefund() and explain each move in one sentence. -->

## Exercise 2. Audit without running

<!-- exercises/TradeEscrow.sol: at least two vulnerabilities (there are three). For each: the line, the attack, the cost, the fix. -->
