// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
// Step 1: you will need these too.
// import {ERC20Capped} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Capped.sol";
// import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";

/// @title Tunis Trade Token
/// @notice A capped ERC-20 for the supply-chain finance case: the owner can mint up to the cap,
///         nobody else can mint at all. Write as little code as you can: OpenZeppelin has it all.
///         Name "Tunis Trade Token", symbol "TTT", 18 decimals, the cap and initial supply below.
contract TradeToken is ERC20 {
    uint256 public constant CAP = 1_000_000 ether;            // 1,000,000 TTT, 18 decimals
    uint256 public constant INITIAL_SUPPLY = 100_000 ether;   // minted to the deployer

    // Step 1: inherit ERC20Capped and Ownable, mint INITIAL_SUPPLY to the deployer, and delete the
    // placeholder functions below once the inherited ones replace them.
    constructor() ERC20("TODO", "TODO") {}

    /// @notice Only the owner mints, and never past the cap.
    function mint(address, uint256) external pure {
        revert("TODO: mint");
    }

    function cap() public pure returns (uint256) {
        revert("TODO: inherit ERC20Capped");
    }

    function owner() public pure returns (address) {
        revert("TODO: inherit Ownable");
    }

    function transferOwnership(address) public pure {
        revert("TODO: inherit Ownable");
    }
}
