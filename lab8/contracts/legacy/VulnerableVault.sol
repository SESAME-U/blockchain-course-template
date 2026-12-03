// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// @title The vault a contractor delivered last year (provided, do not edit)
/// @notice It passed every functional test the desk wrote. It is also broken: find out how in step 2.
contract VulnerableVault {
    mapping(address => uint256) public balanceOf;

    function deposit() external payable {
        balanceOf[msg.sender] += msg.value;
    }

    /// @notice Withdraw your whole balance.
    function withdraw() external {
        uint256 amount = balanceOf[msg.sender];
        require(amount > 0, "nothing to withdraw");
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "transfer failed");
        balanceOf[msg.sender] = 0;
    }
}
