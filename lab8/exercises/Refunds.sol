// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// Exercise 1: rewrite claimRefund() so it follows checks-effects-interactions.
/// Answer in your README: the rewritten function, and one sentence per line you moved saying why.
/// This file is reading material: it is not compiled with the lab (it lives outside contracts/).
contract Refunds {
    mapping(address => uint256) public refunds;
    uint256 public totalOwed;

    event Refunded(address indexed to, uint256 amount);

    function claimRefund() external {
        uint256 owed = refunds[msg.sender];
        (bool ok, ) = msg.sender.call{value: owed}("");
        require(ok, "transfer failed");
        require(owed > 0, "nothing owed");
        refunds[msg.sender] = 0;
        totalOwed -= owed;
        emit Refunded(msg.sender, owed);
    }
}
