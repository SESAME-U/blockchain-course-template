// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {Test} from "forge-std/Test.sol";
import {Vault} from "../../contracts/Vault.sol";

/// Step 1, your own tests. Write at least 6 tests, at least 3 of them on reverts (expectRevert cheatcode).
/// Test behaviour the course tests don't already cover word for word: think like the desk's auditor.
/// Run with: npx hardhat test solidity test/student/MyVault.t.sol
contract MyVaultTest is Test {
    Vault vault;
    address trader = makeAddr("trader");

    function setUp() public {
        vault = new Vault();
        vm.deal(trader, 50 ether);
    }

    // An example to start from. Keep it, change it, or replace it.
    function test_TwoDepositsAddUp() public {
        vm.startPrank(trader);
        vault.deposit{value: 1 ether}();
        vault.deposit{value: 2 ether}();
        vm.stopPrank();
        assertEq(vault.balanceOf(trader), 3 ether);
    }

    // TODO: at least 5 more tests
}
