// Integration tests for Lab 7, from the outside: transactions, receipts, events, nonces.
// Run with: npx hardhat test nodejs test/ShipmentRegistry.ts
import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { keccak256, toBytes } from "viem";
import { network } from "hardhat";

const BL = keccak256(toBytes("BL-RADES-2026-0042"));
const Status = { None: 0, Created: 1, InTransit: 2, AtPort: 3, Released: 4 } as const;

describe("ShipmentRegistry, seen from outside", async function () {
  const { viem } = await network.create();
  const publicClient = await viem.getPublicClient();
  const [port, line, broker, importer, mallory] = await viem.getWalletClients();

  it("rebuilds the whole chain of custody from events alone", async function () {
    const registry = await viem.deployContract("ShipmentRegistry");
    const from = await publicClient.getBlockNumber();
    await registry.write.createShipment([line.account.address, BL]);
    await registry.write.updateStatus([1n, Status.InTransit], { account: line.account });
    await registry.write.transferCustody([1n, broker.account.address], { account: line.account });
    await registry.write.updateStatus([1n, Status.AtPort], { account: broker.account });
    await registry.write.transferCustody([1n, importer.account.address], { account: broker.account });
    await registry.write.updateStatus([1n, Status.Released], { account: importer.account });

    const handovers = await publicClient.getContractEvents({
      address: registry.address, abi: registry.abi, eventName: "CustodyTransferred", fromBlock: from, strict: true,
    });
    const statuses = await publicClient.getContractEvents({
      address: registry.address, abi: registry.abi, eventName: "StatusChanged", fromBlock: from, strict: true,
    });
    const lower = (a: string) => a.toLowerCase();
    assert.deepEqual(handovers.map((e) => [lower(e.args.from), lower(e.args.to)]), [
      [lower(line.account.address), lower(broker.account.address)],
      [lower(broker.account.address), lower(importer.account.address)],
    ]);
    assert.deepEqual(statuses.map((e) => Number(e.args.status)), [Status.InTransit, Status.AtPort, Status.Released]);
  });

  it("refuses a stranger with the right custom error", async function () {
    const registry = await viem.deployContract("ShipmentRegistry");
    await registry.write.createShipment([line.account.address, BL]);
    await viem.assertions.revertWithCustomErrorWithArgs(
      registry.write.updateStatus([1n, Status.Released], { account: mallory.account }),
      registry,
      "NotCustodian",
      [1n, mallory.account.address],
    );
  });

  it("every successful transaction bumps its sender's nonce by one", async function () {
    const registry = await viem.deployContract("ShipmentRegistry");
    const before = await publicClient.getTransactionCount({ address: port.account.address });
    await registry.write.createShipment([line.account.address, BL]);
    await registry.write.createShipment([broker.account.address, BL]);
    const after = await publicClient.getTransactionCount({ address: port.account.address });
    assert.equal(after - before, 2);
  });

  it("a receipt tells you exactly what a transaction cost", async function () {
    const registry = await viem.deployContract("ShipmentRegistry");
    const hash = await registry.write.createShipment([line.account.address, BL]);
    const receipt = await publicClient.waitForTransactionReceipt({ hash });
    assert.equal(receipt.status, "success");
    assert.ok(receipt.gasUsed > 21_000n, "more than a plain transfer");
    assert.equal(receipt.logs.length, 1, "one event: ShipmentCreated");
    const fee = receipt.gasUsed * receipt.effectiveGasPrice;
    assert.ok(fee > 0n);
  });
});
