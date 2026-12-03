// Lab 10, step 3: the same five transactions on any network. Provided.
//   npx hardhat run scripts/five-tx.ts --network hardhatMainnet     (simulated L1, no internet)
//   npx hardhat run scripts/five-tx.ts --network hardhatOp          (simulated OP Stack L2)
//   npx hardhat run scripts/five-tx.ts --network sepolia            (real L1 testnet)
//   npx hardhat run scripts/five-tx.ts --network opSepolia          (real L2 testnet; or baseSepolia)
// Writes results/<network>.json. Commit the two testnet files: they are your evidence.
import { mkdirSync, writeFileSync } from "node:fs";
import { network } from "hardhat";
import { getAddress, parseEther } from "viem";
import { feeBreakdown, formatEth } from "./lib/fees.js";

const connection = await network.create();
const { viem, networkName } = connection;
const publicClient = await viem.getPublicClient();
const [me] = await viem.getWalletClients();
const chainId = await publicClient.getChainId();
// A teammate's address, or a placeholder nobody controls. Never a private key.
const teammate = getAddress(process.env.TEAMMATE ?? "0x000000000000000000000000000000000000dEaD");

type Row = Record<string, string | number>; // "op" holds the OP Stack fee fields as a JSON string
const rows: Row[] = [];

async function measure(label: string, send: () => Promise<`0x${string}`>) {
  const started = Date.now();
  const hash = await send();
  const receipt = await publicClient.waitForTransactionReceipt({ hash });
  const seconds = (Date.now() - started) / 1000;
  if (receipt.status !== "success") throw new Error(`${label} failed: ${hash}`);
  const f = feeBreakdown(receipt as never);
  rows.push({
    label, hash, block: Number(receipt.blockNumber), seconds,
    gasUsed: f.gasUsed.toString(), gasPrice: f.gasPrice.toString(),
    executionFee: f.executionFee.toString(), l1DataFee: f.l1DataFee.toString(), totalFee: f.totalFee.toString(),
  });
  // On an OP Stack chain, keep the fields the L1 data fee is computed from (the stretch goal uses them).
  const r = receipt as unknown as Record<string, unknown>;
  if (r.l1Fee != null) {
    rows[rows.length - 1].op = JSON.stringify(Object.fromEntries(
      ["l1GasUsed", "l1GasPrice", "l1BaseFeeScalar", "l1BlobBaseFee", "l1BlobBaseFeeScalar", "operatorFeeScalar", "operatorFeeConstant"]
        .filter((k) => r[k] != null).map((k) => [k, BigInt(r[k] as string).toString()])));
  }
  console.log(`  ${label.padEnd(33)} gas ${f.gasUsed.toString().padStart(8)}  exec ${formatEth(f.executionFee, 12)}  L1 data ${formatEth(f.l1DataFee, 12)}  total ${formatEth(f.totalFee, 12)} ETH  ${seconds.toFixed(1)} s`);
  return receipt;
}

console.log(`network ${networkName}, chain ${chainId}, sender ${me.account.address}`);
const { contract: token, deploymentTransaction } = await viem.sendDeploymentTransaction("TradeToken");
await measure("1. deploy TradeToken", async () => deploymentTransaction.hash);
await measure("2. mint 1,000 TTT to me", () => token.write.mint([me.account.address, parseEther("1000")]));
await measure("3. transfer 100 TTT (new holder)", () => token.write.transfer([teammate, parseEther("100")]));
await measure("4. approve teammate 50 TTT", () => token.write.approve([teammate, parseEther("50")]));
await measure("5. transfer 1 TTT (again)", () => token.write.transfer([teammate, parseEther("1")]));

mkdirSync("results", { recursive: true });
writeFileSync(`results/${networkName}.json`, JSON.stringify({ network: networkName, chainId, token: token.address, rows }, null, 2) + "\n");
console.log(`wrote results/${networkName}.json`);
