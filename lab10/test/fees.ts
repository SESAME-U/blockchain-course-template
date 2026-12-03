// Core tests for Lab 10, step 2: where an L1 fee and an L2 fee come from.
// Run with: npx hardhat test nodejs test/fees.ts   (two simulated chains, no internet)
import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { network } from "hardhat";
import { parseEther } from "viem";
import { feeBreakdown, formatEth } from "../scripts/lib/fees.js";

async function transferOn(chain: "hardhatMainnet" | "hardhatOp") {
  const { viem } = await network.create(chain);
  const publicClient = await viem.getPublicClient();
  const [me, friend] = await viem.getWalletClients();
  const token = await viem.deployContract("TradeToken");
  const before = await publicClient.getBalance({ address: me.account.address });
  const hash = await token.write.transfer([friend.account.address, parseEther("100")]);
  const receipt = await publicClient.waitForTransactionReceipt({ hash });
  const after = await publicClient.getBalance({ address: me.account.address });
  return { receipt: receipt as never as { gasUsed: bigint; effectiveGasPrice: bigint; l1Fee?: string | bigint }, spent: before - after };
}

describe("fees on a simulated L1 and a simulated OP Stack L2", async function () {
  it("on the L1, the fee is gas used times gas price, and nothing else", async function () {
    const { receipt, spent } = await transferOn("hardhatMainnet");
    const f = feeBreakdown(receipt);
    assert.equal(f.l1DataFee, 0n);
    assert.equal(f.executionFee, receipt.gasUsed * receipt.effectiveGasPrice);
    assert.equal(f.totalFee, spent, "the sender's balance fell by exactly the fee");
  });

  it("on the L2, the sender also pays an L1 data fee, and the total is exactly what left the balance", async function () {
    const { receipt, spent } = await transferOn("hardhatOp");
    const f = feeBreakdown(receipt);
    assert.ok(f.l1DataFee > 0n, "an OP Stack receipt carries l1Fee");
    assert.equal(f.l1DataFee, BigInt(receipt.l1Fee!));
    assert.equal(f.totalFee, f.executionFee + f.l1DataFee);
    assert.equal(f.totalFee, spent);
  });

  it("the same transaction uses the same gas on both: same EVM, same code", async function () {
    const l1 = await transferOn("hardhatMainnet");
    const l2 = await transferOn("hardhatOp");
    assert.equal(feeBreakdown(l1.receipt).gasUsed, feeBreakdown(l2.receipt).gasUsed);
  });

  it("feeBreakdown reads l1Fee whether the client gives a hex string, a bigint or nothing", function () {
    const base = { gasUsed: 21_000n, effectiveGasPrice: 2n };
    assert.equal(feeBreakdown({ ...base, l1Fee: "0x10" }).totalFee, 42_016n);
    assert.equal(feeBreakdown({ ...base, l1Fee: 16n }).l1DataFee, 16n);
    assert.equal(feeBreakdown({ ...base, l1Fee: null }).l1DataFee, 0n);
    assert.equal(feeBreakdown(base).totalFee, 42_000n);
  });

  it("formatEth prints exact decimals, rounded down", function () {
    assert.equal(formatEth(0n), "0.000000000");
    assert.equal(formatEth(1_234_567_890_123n), "0.000001234");
    assert.equal(formatEth(1_500_000_000_000_000_000n, 4), "1.5000");
    assert.equal(formatEth(2_999_999_999_999_999_999n, 0), "2");
    assert.equal(formatEth(56_717_965_000_000n, 12), "0.000056717965");
  });
});
