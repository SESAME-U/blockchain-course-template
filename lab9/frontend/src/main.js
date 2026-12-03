// The page itself (provided). It only wires buttons to the functions you write in token.js.
import { connect, readBalance, recentTransfers, sendTransfer, tokenAt } from "./token.js";
import { DEPLOY_BLOCK, EXPECTED_CHAIN_ID, EXPLORER, TOKEN_ADDRESS } from "./config.js";

const $ = (id) => document.getElementById(id);
const short = (a) => `${a.slice(0, 6)}…${a.slice(-4)}`;
let session = null;

function say(text, kind = "") {
  $("status").textContent = text;
  $("status").className = kind;
}

async function refresh() {
  const reader = tokenAt(TOKEN_ADDRESS, session.provider);
  $("balance").textContent = await readBalance(reader, session.account);
  const latest = await session.provider.getBlockNumber();
  // Public RPCs limit how many blocks one log query may span: look back 450 blocks at most.
  const from = Math.max(DEPLOY_BLOCK, latest - 450);
  const rows = await recentTransfers(reader, from);
  $("events").innerHTML = rows.length
    ? rows.map((r) => `<li><a href="${EXPLORER}/tx/${r.tx}" target="_blank" rel="noopener">block ${r.block}</a>: ${short(r.from)} → ${short(r.to)}, ${r.value}</li>`).join("")
    : "<li>No transfers in the last 450 blocks.</li>";
}

$("connect").onclick = async () => {
  try {
    session = await connect(window.ethereum);
    $("account").textContent = session.account;
    if (session.chainId !== EXPECTED_CHAIN_ID) {
      say(`Wrong network (chain ${session.chainId}). Switch your wallet to Sepolia and reconnect.`, "error");
      return;
    }
    say("Connected.", "ok");
    $("send").disabled = false;
    await refresh();
  } catch (e) {
    say(e.shortMessage ?? e.message, "error");
  }
};

$("transfer").onsubmit = async (event) => {
  event.preventDefault();
  try {
    say("Confirm in your wallet, then wait for the block…");
    const signerToken = tokenAt(TOKEN_ADDRESS, session.signer);
    const hash = await sendTransfer(signerToken, $("to").value.trim(), $("amount").value.trim());
    say(`Sent: ${hash}`, "ok");
    await refresh();
  } catch (e) {
    say(e.shortMessage ?? e.message, "error");
  }
};

window.ethereum?.on?.("accountsChanged", () => location.reload());
window.ethereum?.on?.("chainChanged", () => location.reload());
