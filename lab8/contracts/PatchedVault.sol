// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// @title VulnerableVault, to be fixed in step 3
/// @notice Right now this is an exact copy of contracts/legacy/VulnerableVault.sol. Fix it with
///         two independent defences: checks-effects-interactions, and OpenZeppelin's ReentrancyGuard.
///         Honest users must see no difference.
contract PatchedVault {
    mapping(address => uint256) public balanceOf;

    function deposit() external payable {
        balanceOf[msg.sender] += msg.value;
    }

    // Step 3: TODO fix this function
    function withdraw() external {
        uint256 amount = balanceOf[msg.sender];
        require(amount > 0, "nothing to withdraw");
        (bool ok, ) = msg.sender.call{value: amount}("");
        require(ok, "transfer failed");
        balanceOf[msg.sender] = 0;
    }
}
