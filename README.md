# Blockchain et cryptomonnaies: course labs

SESAME University, 3rd year engineering cycle. One repository for all ten labs.

## Getting started

1. Activate the [GitHub Student Developer Pack](https://education.github.com/pack) so Codespaces hours are free.
2. Accept the GitHub Classroom assignment link from the instructor. You get your own copy of this repository.
3. On your copy, click **Code > Codespaces > Create codespace on main**. The first start takes a few minutes; later starts take seconds.
4. In the terminal, check the setup:

   ```bash
   python --version          # 3.12.x
   pytest -q lab1 -m "not stretch"
   ```

   On a fresh copy, Lab 1 tests fail. That is expected: making them pass is the lab.

5. **Stop your Codespace when you leave** (Codespaces panel > Stop). Idle machines still use your monthly hours.

## Layout

| Folder | Week | What it holds |
| --- | --- | --- |
| `lab1/` | 1 | A blockchain from scratch in Python |
| `lab2/` | 2 | Signed transactions, Merkle proofs, a nonce-reuse attack |
| `lab3/` | 3 | Proof of Work and a 3-node network |
| `lab4/` to `lab6/` | 4 to 6 | Bitcoin Core regtest labs |
| `lab7/` | 7 | Ethereum and the EVM: a first contract with Hardhat 3 (run `npm ci` inside `lab7/` once) |
| `lab8/` | 8 | Smart contract security: test, attack, fix, analyse and deploy a vault (`npm ci` inside) |
| `lab9/` | 9 | An ERC-20 token, a minimal dApp with Vite and ethers, and an AMM in Python (`npm ci` inside) |
| `lab10/` | 10 | The same token on Sepolia and on an OP Stack L2, fees compared (`npm ci` inside) |

## Getting a new lab

Each week's starter is published in the course template. Pull only the new folder into your repository:

```bash
git remote add course https://github.com/SESAME-U/blockchain-course-template   # once
git fetch course
git checkout course/main -- lab2        # replace lab2 with this week's folder
git commit -m "Add lab2 starter"
```

This copies the new folder and touches nothing else in your repository.

## Rules that are graded

- Testnets and regtest only. No real cryptocurrency, ever.
- No private key, seed phrase or `.env` file in Git. The pre-commit hook in `.githooks/` blocks the obvious cases. Do not disable it.
- Each lab must run from a fresh Codespace with the commands in its own README.
- If you use an AI assistant, say which one and for what in the lab README. You must be able to explain every line you submit.

## Help

Book chapters for each week are listed in the syllabus. Interactive tools: [Blockchain Academy](https://blockchain.tech-tech.life/).
