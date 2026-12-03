// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {Test} from "forge-std/Test.sol";
import {VulnerableVault} from "../contracts/legacy/VulnerableVault.sol";
import {PatchedVault} from "../contracts/PatchedVault.sol";
import {Attacker, IVault} from "../contracts/attack/Attacker.sol";
import {ReentrancyGuard} from "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

/// Records what the vault's books say at the moment the payment arrives.
contract Witness {
    IVault immutable v;
    uint256 public balanceSeenDuringPayment = type(uint256).max;
    bytes4 public reentryError;
    constructor(IVault v_) { v = v_; }
    function run() external payable { v.deposit{value: msg.value}(); v.withdraw(); }
    receive() external payable {
        balanceSeenDuringPayment = PatchedVault(payable(address(v))).balanceOf(address(this));
        try v.withdraw() {} catch (bytes memory err) { reentryError = bytes4(err); }
    }
}

/// Core tests for steps 2 and 3. Run with: npx hardhat test solidity test/Attack.t.sol
contract AttackTest is Test {
    address[3] victims = [makeAddr("bank"), makeAddr("broker"), makeAddr("fund")];
    address mallory = makeAddr("mallory");
    bytes32 constant GUARD_SLOT = 0x9b779b17422d0df92223018b32b4d1fa46e071723d6817e2486d003becc55f00;

    function _fund(IVault v) internal {
        for (uint256 i = 0; i < 3; i++) {
            vm.deal(victims[i], 10 ether);
            vm.prank(victims[i]);
            v.deposit{value: 10 ether}();
        }
        vm.deal(mallory, 1 ether);
    }

    // ---- Step 2: the attack -----------------------------------------------------------------------
    function test_AttackerDrainsTheVulnerableVault() public {
        VulnerableVault v = new VulnerableVault();
        _fund(IVault(address(v)));
        vm.prank(mallory);
        Attacker a = new Attacker(address(v));
        vm.prank(mallory);
        a.attack{value: 1 ether}();
        assertEq(address(v).balance, 0, "the vault should be empty");
        assertEq(address(a).balance, 31 ether, "1 ether stake + 30 ether stolen");
        assertEq(a.reentries(), 30);
    }

    function test_TheLootGoesToTheOwner() public {
        VulnerableVault v = new VulnerableVault();
        _fund(IVault(address(v)));
        vm.startPrank(mallory);
        Attacker a = new Attacker(address(v));
        a.attack{value: 1 ether}();
        a.withdrawLoot();
        vm.stopPrank();
        assertEq(mallory.balance, 31 ether);
        assertEq(address(a).balance, 0);
    }

    function test_OnlyTheOwnerCanAttack() public {
        VulnerableVault v = new VulnerableVault();
        vm.prank(mallory);
        Attacker a = new Attacker(address(v));
        vm.deal(address(this), 1 ether);
        vm.expectRevert(bytes("not owner"));
        a.attack{value: 1 ether}();
    }

    function test_TheBugIsInTheVaultNotInTheTests() public {
        // The contractor's own tests: an honest deposit and withdrawal work fine.
        VulnerableVault v = new VulnerableVault();
        vm.deal(victims[0], 5 ether);
        vm.startPrank(victims[0]);
        v.deposit{value: 5 ether}();
        v.withdraw();
        vm.stopPrank();
        assertEq(victims[0].balance, 5 ether);
    }

    // ---- Step 3: the fix ----------------------------------------------------------------------------
    function test_PatchedVaultStillServesHonestUsers() public {
        PatchedVault v = new PatchedVault();
        _fund(IVault(address(v)));
        vm.prank(victims[1]);
        v.withdraw();
        assertEq(victims[1].balance, 10 ether);
        assertEq(v.balanceOf(victims[1]), 0);
        assertEq(address(v).balance, 20 ether);
        vm.prank(victims[1]);
        vm.expectRevert(bytes("nothing to withdraw"));
        v.withdraw();
    }

    function test_PatchedVaultSurvivesTheAttack() public {
        // The same attacker must still work against the old vault, so a failure below means the fix holds.
        VulnerableVault old = new VulnerableVault();
        _fund(IVault(address(old)));
        vm.prank(mallory);
        Attacker sanity = new Attacker(address(old));
        vm.prank(mallory);
        sanity.attack{value: 1 ether}();
        assertEq(address(old).balance, 0, "your attacker must drain VulnerableVault first (step 2)");

        PatchedVault v = new PatchedVault();
        _fund(IVault(address(v)));
        vm.prank(mallory);
        Attacker a = new Attacker(address(v));
        vm.prank(mallory);
        vm.expectRevert();
        a.attack{value: 1 ether}();
        assertEq(address(v).balance, 30 ether, "not one wei may leave");
        assertEq(address(a).balance, 0, "the failed attack is rolled back");
    }

    function test_PatchedVaultUpdatesItsBooksBeforePaying() public {
        PatchedVault v = new PatchedVault();
        Witness w = new Witness(IVault(address(v)));
        w.run{value: 1 ether}();
        assertEq(w.balanceSeenDuringPayment(), 0, "checks-effects-interactions: zero the balance before the call");
    }

    function test_PatchedVaultUsesReentrancyGuard() public {
        PatchedVault v = new PatchedVault();
        assertEq(uint256(vm.load(address(v), GUARD_SLOT)), 1, "PatchedVault must inherit ReentrancyGuard");
        Witness w = new Witness(IVault(address(v)));
        w.run{value: 1 ether}();
        assertEq(w.reentryError(), ReentrancyGuard.ReentrancyGuardReentrantCall.selector, "withdraw must be nonReentrant");
    }
}
