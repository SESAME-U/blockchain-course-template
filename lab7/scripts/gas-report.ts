// Lab 7, step 4: what does each EVM operation cost? Run with: npx hardhat run scripts/gas-report.ts
// Every number is the gasUsed of one real transaction on Hardhat's simulated chain.
import { network } from "hardhat";
import { parseEther } from "viem";

const { viem } = await network.create();
const publicClient = await viem.getPublicClient();
const [me, friend] = await viem.getWalletClients();

async function gasOf(label: string, send: () => Promise<`0x${string}`>) {
  const receipt = await publicClient.waitForTransactionReceipt({ hash: await send() });
  console.log(`  ${label.padEnd(52)} ${receipt.gasUsed.toString().padStart(9)}`);
  return receipt.gasUsed;
}

const text = "Container MSCU1234567, 40ft, Tunis to Marseille, reefer, 21 tonnes, ETA 2026-12-02 06:00";
console.log(`  ${"transaction".padEnd(52)} ${"gasUsed".padStart(9)}`);
await gasOf("plain ETH transfer, 1 ETH", () => me.sendTransaction({ to: friend.account.address, value: parseEther("1") }));

const lab = await viem.deployContract("GasLab");
await gasOf("call a function that does nothing", () => lab.write.doNothing());
await gasOf("setNumber(1): storage slot 0 -> non-zero", () => lab.write.setNumber([1n]));
await gasOf("setNumber(2): non-zero -> non-zero", () => lab.write.setNumber([2n]));
await gasOf("setNumber(0): non-zero -> 0 (refund)", () => lab.write.setNumber([0n]));
await gasOf("writeSlot(7, 1): a new mapping entry", () => lab.write.writeSlot([7n, 1n]));
await gasOf(`storeString: ${text.length}-character string in storage`, () => lab.write.storeString([text]));
await gasOf("storeHash: its 32-byte keccak256 in storage", () => lab.write.storeHash([text]));
await gasOf("emitNote: the string in an event log only", () => lab.write.emitNote([text]));
await gasOf("setLoose: three values in 3 slots", () => lab.write.setLoose([1n, 2n, 3n]));
await gasOf("setPacked: the same three values in 1 slot", () => lab.write.setPacked([1n, 2n, 3n]));
await gasOf("pushItems(1)", () => lab.write.pushItems([1n]));
await gasOf("pushItems(10)", () => lab.write.pushItems([10n]));
await gasOf("pushItems(50)", () => lab.write.pushItems([50n]));
const sumGas = await publicClient.estimateGas({ account: me.account, to: lab.address,
  data: (await import("viem")).encodeFunctionData({ abi: lab.abi, functionName: "sumItems" }) });
console.log(`  ${"sumItems() over 61 items, as a transaction (estimate)".padEnd(52)} ${sumGas.toString().padStart(9)}`);
console.log(`  ${"sumItems() as a read-only call".padEnd(52)} ${"0 (free)".padStart(9)}  -> ${await lab.read.sumItems()}`);
