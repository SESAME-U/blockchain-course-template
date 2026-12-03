// Stretch for Lab 8: least privilege with an emergency switch.
// Run with: npx hardhat test nodejs test/Pause.ts
import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { parseAbi, parseEther } from "viem";
import { network } from "hardhat";

// Written by hand so this file compiles before Vault has pause(): calls simply fail until it does.
const abi = parseAbi([
  "function pause()",
  "function unpause()",
  "function paused() view returns (bool)",
  "function deposit() payable",
  "function withdraw(uint256 amount)",
  "function balanceOf(address) view returns (uint256)",
]);

describe("stretch: an owner can pause deposits, never withdrawals", async function () {
  const { viem } = await network.create();
  const [owner, trader, stranger] = await viem.getWalletClients();

  async function deployed() {
    return (await viem.deployContract("Vault")).address;
  }

  it("the owner pauses, and deposits stop", async function () {
    const address = await deployed();
    await owner.writeContract({ address, abi, functionName: "pause" });
    const publicClient = await viem.getPublicClient();
    assert.equal(await publicClient.readContract({ address, abi, functionName: "paused" }), true);
    await assert.rejects(
      trader.writeContract({ address, abi, functionName: "deposit", value: parseEther("1") }),
      /EnforcedPause/,
    );
  });

  it("withdrawals still work while paused", async function () {
    const address = await deployed();
    const publicClient = await viem.getPublicClient();
    await trader.writeContract({ address, abi, functionName: "deposit", value: parseEther("2") });
    await owner.writeContract({ address, abi, functionName: "pause" });
    await trader.writeContract({ address, abi, functionName: "withdraw", args: [parseEther("2")] });
    const left = await publicClient.readContract({ address, abi, functionName: "balanceOf", args: [trader.account.address] });
    assert.equal(left, 0n);
  });

  it("nobody else can pause", async function () {
    const address = await deployed();
    await assert.rejects(stranger.writeContract({ address, abi, functionName: "pause" }), /OwnableUnauthorizedAccount/);
  });
});
