// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// Exercise 2: a buyer locks payment for a shipment; the payment goes to the seller on delivery,
/// or back to the buyer if the deal falls through. Read it without running it.
/// Find at least two vulnerabilities (there are three). For each: the line, what an attacker does,
/// what it costs, and the fix.
contract TradeEscrow {
    address public owner;
    address public buyer;
    address public seller;
    uint256 public amount;
    bool public settled;

    constructor(address seller_) payable {
        owner = msg.sender;
        buyer = msg.sender;
        seller = seller_;
        amount = msg.value;
    }

    modifier onlyOwner() {
        require(tx.origin == owner, "not owner");
        _;
    }

    function confirmDelivery() external onlyOwner {
        require(!settled, "settled");
        settled = true;
        payable(seller).send(amount);
    }

    function cancel() external onlyOwner {
        require(!settled, "settled");
        settled = true;
        payable(buyer).transfer(amount);
    }

    function updateSeller(address newSeller) external {
        seller = newSeller;
    }
}
