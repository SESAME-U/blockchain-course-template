// Core tests for step 3: the page's four functions, against a local chain and a stand-in wallet.
// Run with: npx hardhat test nodejs test/frontend.ts
import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { network } from "hardhat";
import { connect, readBalance, recentTransfers, sendTransfer, tokenAt } from "../frontend/src/token.js";

describe("the dApp's token.js, against a local chain", async function () {
  const { viem, provider } = await network.create();
  const publicClient = await viem.getPublicClient();
  const [, supplier] = await viem.getWalletClients();

  // A stand-in for MetaMask: it answers eth_requestAccounts the way a wallet does after the user clicks Connect.
  const wallet = {
    request: (args: { method: string; params?: unknown[] }) =>
      args.method === "eth_requestAccounts" ? provider.request({ method: "eth_accounts" }) : provider.request(args),
  };

  async function setup() {
    const deployed = await viem.deployContract("TradeToken");
    const session = await connect(wallet);
    return { session, token: tokenAt(deployed.address, session.signer), reader: tokenAt(deployed.address, session.provider) };
  }

  it("connect returns the wallet's first account and the chain id", async function () {
    const { session } = await setup();
    const [first] = (await provider.request({ method: "eth_accounts" })) as string[];
    assert.equal(session.account.toLowerCase(), first.toLowerCase());
    assert.equal(session.chainId, 31337n);
  });

  it("connect without a wallet gives a clear error", async function () {
    await assert.rejects(connect(undefined), /No wallet found/);
  });

  it("readBalance formats with the token's decimals and symbol", async function () {
    const { session, reader } = await setup();
    assert.equal(await readBalance(reader, session.account), "100000.0 TTT");
  });

  it("sendTransfer moves tokens and returns the hash of a successful transaction", async function () {
    const { reader, token } = await setup();
    const hash = await sendTransfer(token, supplier.account.address, "12.5");
    const receipt = await publicClient.getTransactionReceipt({ hash: hash as `0x${string}` });
    assert.equal(receipt.status, "success");
    assert.equal(await readBalance(reader, supplier.account.address), "12.5 TTT");
  });

  it("sendTransfer refuses a bad address or amount before sending anything", async function () {
    const { session, token } = await setup();
    const nonce = await publicClient.getTransactionCount({ address: session.account as `0x${string}` });
    await assert.rejects(sendTransfer(token, "0x1234", "1"), /invalid address/);
    await assert.rejects(sendTransfer(token, supplier.account.address, "0"), /amount must be positive/);
    await assert.rejects(sendTransfer(token, supplier.account.address, "-3"), /amount must be positive/);
    assert.equal(await publicClient.getTransactionCount({ address: session.account as `0x${string}` }), nonce);
  });

  it("recentTransfers lists Transfer events newest first, formatted", async function () {
    const { session, reader, token } = await setup();
    const from = Number(await publicClient.getBlockNumber());
    await sendTransfer(token, supplier.account.address, "1");
    await sendTransfer(token, supplier.account.address, "2.25");
    const rows = await recentTransfers(reader, from);
    assert.equal(rows.length, 3, "the mint at deployment, then two transfers");
    assert.deepEqual(rows.map((r: { value: string }) => r.value), ["2.25", "1.0", "100000.0"]);
    assert.equal(rows[2].from, "0x0000000000000000000000000000000000000000", "a mint is a transfer from address zero");
    assert.equal(rows[0].to.toLowerCase(), supplier.account.address.toLowerCase());
    assert.ok(rows[0].block > rows[1].block && /^0x[0-9a-f]{64}$/.test(rows[0].tx));
    assert.equal(rows[1].from.toLowerCase(), session.account.toLowerCase());
  });
});
