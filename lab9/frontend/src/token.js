// Step 3: the four functions the page needs. Pure ethers v6, no framework.
// main.js calls them; test/frontend.ts checks them against a local chain with a stand-in wallet.
// eslint-disable-next-line no-unused-vars
import { BrowserProvider, Contract, formatUnits, isAddress, parseUnits } from "ethers";

/** The only ABI the page needs: human-readable fragments, the same functions every ERC-20 has. */
export const TOKEN_ABI = [
  "function name() view returns (string)",
  "function symbol() view returns (string)",
  "function decimals() view returns (uint8)",
  "function balanceOf(address owner) view returns (uint256)",
  "function transfer(address to, uint256 value) returns (bool)",
  "event Transfer(address indexed from, address indexed to, uint256 value)",
];

/**
 * Ask the wallet (an EIP-1193 provider such as window.ethereum) for an account.
 * Returns { provider, signer, account, chainId } with chainId as a bigint.
 * Throws Error("No wallet found: install MetaMask") when there is no wallet.
 */
export async function connect(ethereum) {
  // TODO: eth_requestAccounts, then a BrowserProvider, its signer and its network
  throw new Error("TODO");
}

/** A contract object for the token at `address`, reading through a provider or signing through a signer. */
export function tokenAt(address, runner) {
  return new Contract(address, TOKEN_ABI, runner);
}

/** The balance of `account` as a human string, for example "100000.0 TTT". Never a float. */
export async function readBalance(token, account) {
  // TODO: balanceOf, decimals and symbol, then formatUnits
  throw new Error("TODO");
}

/**
 * Send `amount` (a decimal string such as "12.5") to `to`, wait for one confirmation, return the transaction hash.
 * Refuse a bad address (Error "invalid address") or a non-positive amount (Error "amount must be positive")
 * BEFORE anything is sent: a wallet prompt for a doomed transaction wastes the user's gas.
 */
export async function sendTransfer(token, to, amount) {
  // TODO: validate with isAddress and parseUnits first, then transfer and wait()
  throw new Error("TODO");
}

/**
 * Transfer events since `fromBlock`, newest first, as plain objects:
 * { from, to, value (decimal string), block, tx }.
 */
export async function recentTransfers(token, fromBlock = 0) {
  // TODO: queryFilter(token.filters.Transfer(), fromBlock), then map and reverse
  throw new Error("TODO");
}
