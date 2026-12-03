// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

// Step 1: import OpenZeppelin's ReentrancyGuard and inherit it.
// import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

/// @title A settlement vault for a trade desk
/// @notice Counterparties deposit ETH as collateral and withdraw what is theirs, nothing more.
///         Write it the safe way from the start: checks, then effects, then the external call.
contract Vault {
    mapping(address => uint256) public balanceOf;
    uint256 public totalDeposits;

    event Deposited(address indexed account, uint256 amount);
    event Withdrawn(address indexed account, uint256 amount);

    error ZeroAmount();
    error InsufficientBalance(uint256 requested, uint256 available);
    error TransferFailed();
    error UseDeposit();

    // Step 1
    /// @notice Credit the sender with the ETH sent. Zero is refused with ZeroAmount().
    function deposit() external payable {
        revert("TODO: deposit");
    }

    /// @notice Send `amount` back to the sender. Refuse zero (ZeroAmount) and more than the
    ///         sender's balance (InsufficientBalance(requested, available)). Update the books,
    ///         emit Withdrawn, and only then send the ETH with call; revert with TransferFailed()
    ///         if the call fails. Protect it with nonReentrant.
    function withdraw(uint256 amount) external {
        revert("TODO: withdraw");
    }

    /// @notice Plain ETH transfers must be refused with UseDeposit(): money that bypasses
    ///         deposit() would belong to nobody.
    receive() external payable {
        revert("TODO: receive");
    }
}
