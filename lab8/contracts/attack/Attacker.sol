// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// The two functions every vault in this lab exposes.
interface IVault {
    function deposit() external payable;
    function withdraw() external;
}

/// @title Reentrancy attacker. Local chains only: never deploy this to a public network.
/// @notice Deposits a small stake, then withdraws it again and again from inside its own receive().
contract Attacker {
    IVault public immutable vault;
    address public immutable owner;
    uint256 public stake;
    uint256 public reentries;

    constructor(address vault_) {
        vault = IVault(vault_);
        owner = msg.sender;
    }

    // Step 2
    /// @notice Only the owner may call it ("not owner"), with a non-zero stake ("need a stake").
    ///         Record the stake, deposit it into the vault, then call withdraw() once.
    function attack() external payable {
        revert("TODO: attack");
    }

    /// @notice Every payment from the vault lands here, before the vault has updated its books.
    ///         While the payment comes from the vault and the vault still holds at least one stake,
    ///         count a reentry and call withdraw() again.
    receive() external payable {
        // TODO
    }

    /// @notice Send everything this contract holds to its owner.
    function withdrawLoot() external {
        require(msg.sender == owner, "not owner");
        (bool ok, ) = owner.call{value: address(this).balance}("");
        require(ok, "transfer failed");
    }
}
