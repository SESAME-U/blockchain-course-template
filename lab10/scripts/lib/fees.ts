// Step 2: where a fee comes from. Used by scripts/five-tx.ts and checked by test/fees.ts.

/** The receipt fields this lab reads. OP Stack chains add l1Fee (hex string or bigint, depending on the client). */
export interface ReceiptLike {
  gasUsed: bigint;
  effectiveGasPrice: bigint;
  l1Fee?: bigint | string | null;
}

export interface FeeBreakdown {
  gasUsed: bigint;
  gasPrice: bigint;     // effective gas price on the chain that executed the transaction, in wei per gas
  executionFee: bigint; // gasUsed * gasPrice
  l1DataFee: bigint;    // what an OP Stack L2 charges to post the transaction's data to Ethereum; 0 on an L1
  totalFee: bigint;     // what left the sender's balance, on top of the value sent
}

/** Split a receipt's cost into execution and L1 data. Exact integer arithmetic in wei: no floats. */
export function feeBreakdown(receipt: ReceiptLike): FeeBreakdown {
  // TODO: executionFee = gasUsed * effectiveGasPrice; l1DataFee from receipt.l1Fee (hex string, bigint, or missing)
  throw new Error("TODO: feeBreakdown");
}

/** wei as a decimal ETH string with exactly `digits` decimals, rounded down: 1234567890123n, 9 -> "0.000001234". */
export function formatEth(wei: bigint, digits = 9): string {
  // TODO: integer division only, never Number(wei)
  throw new Error("TODO: formatEth");
}
