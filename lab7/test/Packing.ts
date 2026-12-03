// Stretch for Lab 7: pack the Shipment struct into two storage slots.
// Run with: npx hardhat test nodejs test/Packing.ts
import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { encodeAbiParameters, keccak256, toBytes, toHex } from "viem";
import { network } from "hardhat";

const BL = keccak256(toBytes("BL-RADES-2026-0042"));

describe("stretch: storage layout of Shipment", async function () {
  const { viem } = await network.create();
  const publicClient = await viem.getPublicClient();
  const [, line] = await viem.getWalletClients();

  it("one shipment occupies exactly two storage slots", async function () {
    const registry = await viem.deployContract("ShipmentRegistry");
    await registry.write.createShipment([line.account.address, BL]);
    // shipmentCount is slot 0, the shipments mapping is slot 1; entry 1 lives at keccak256(abi.encode(1, 1))
    const base = BigInt(keccak256(encodeAbiParameters([{ type: "uint256" }, { type: "uint256" }], [1n, 1n])));
    const slot = (i: bigint) => publicClient.getStorageAt({ address: registry.address, slot: toHex(base + i, { size: 32 }) });
    const [s0, s1, s2] = await Promise.all([slot(0n), slot(1n), slot(2n)]);
    assert.equal(BigInt(s2 ?? "0x0"), 0n, "a third slot is used: reorder the struct fields");
    assert.equal(s1, BL, "the second slot should hold docHash alone");
    assert.ok(BigInt(s0 ?? "0x0") > 0n);
  });

  it("creating a shipment costs less than 80,000 gas", async function () {
    const registry = await viem.deployContract("ShipmentRegistry");
    await registry.write.createShipment([line.account.address, BL]);           // warms shipmentCount
    const hash = await registry.write.createShipment([line.account.address, BL]);
    const receipt = await publicClient.waitForTransactionReceipt({ hash });
    assert.ok(receipt.gasUsed < 80_000n, `used ${receipt.gasUsed}: each extra storage slot costs about 22,000`);
  });
});
