"""Lab 7, step 5: Ethereum's account model, seen from Python with web3.py.

Start a local node in one terminal:   cd lab7 && npx hardhat node
Then in another:                      python lab7/py/account_model.py

Compare every line with Lab 4: there, a payment destroyed coins and created change.
Here, a payment edits two balances and one nonce in a global state.
"""
from web3 import Web3

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:8545"))
if not w3.is_connected():
    raise SystemExit("No node on 127.0.0.1:8545. Run `npx hardhat node` in lab7/ first.")

alice, bob = w3.eth.accounts[0], w3.eth.accounts[1]   # test accounts the local node unlocks for you
print(f"chain id {w3.eth.chain_id}, block {w3.eth.block_number}")


def state(label):
    print(f"  {label:<7} alice: {w3.from_wei(w3.eth.get_balance(alice), 'ether'):>24} ETH  nonce {w3.eth.get_transaction_count(alice)}"
          f"   bob: {w3.from_wei(w3.eth.get_balance(bob), 'ether'):>24} ETH")


print("\n1. Alice pays Bob 1.5 ETH")
before_a, before_b = w3.eth.get_balance(alice), w3.eth.get_balance(bob)
state("before")
tx_hash = w3.eth.send_transaction({"from": alice, "to": bob, "value": w3.to_wei(1.5, "ether")})
receipt = w3.eth.wait_for_transaction_receipt(tx_hash)
state("after")
fee = receipt.gasUsed * receipt.effectiveGasPrice
print(f"  gasUsed {receipt.gasUsed}  x  effectiveGasPrice {w3.from_wei(receipt.effectiveGasPrice, 'gwei')} gwei"
      f"  =  fee {w3.from_wei(fee, 'ether')} ETH")
paid = before_a - w3.eth.get_balance(alice)
print(f"  Alice's balance fell by value + fee: {paid == w3.to_wei(1.5, 'ether') + fee}")
print(f"  Bob's balance rose by exactly the value: {w3.eth.get_balance(bob) - before_b == w3.to_wei(1.5, 'ether')}")

print("\n2. The transaction itself")
tx = w3.eth.get_transaction(tx_hash)
print(f"  from {tx['from']}  nonce {tx['nonce']}  to {tx['to']}  type {tx['type']}")
print(f"  inputs and outputs? none: no coins, no change. Just the sender, a nonce, and a value.")

print("\n3. Replaying it")
# The local node's accounts come from Hardhat's PUBLIC test mnemonic. Anyone can derive these keys:
# never send real funds to them, on any network.
w3.eth.account.enable_unaudited_hdwallet_features()
signer = w3.eth.account.from_mnemonic("test test test test test test test test test test test junk",
                                      account_path="m/44'/60'/0'/0/2")
pay = {"to": bob, "value": w3.to_wei(1, "ether"), "gas": 21_000, "nonce": w3.eth.get_transaction_count(signer.address),
       "maxFeePerGas": w3.to_wei(5, "gwei"), "maxPriorityFeePerGas": w3.to_wei(1, "gwei"), "chainId": w3.eth.chain_id}
raw = signer.sign_transaction(pay).raw_transaction
w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(raw))
print(f"  account 2 signed and sent 1 ETH with nonce {pay['nonce']}; its nonce is now {w3.eth.get_transaction_count(signer.address)}")
try:
    w3.eth.send_raw_transaction(raw)
    print("  the same signed bytes were accepted again")
except Exception as e:
    print(f"  the same signed bytes again: REFUSED ({str(e)[:80]})")
