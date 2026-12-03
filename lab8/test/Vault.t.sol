// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {Test} from "forge-std/Test.sol";
import {Vault} from "../contracts/Vault.sol";

/// A counterparty whose wallet refuses ETH: its withdrawal must fail cleanly.
contract RejectingReceiver {
    function depositInto(Vault v) external payable { v.deposit{value: msg.value}(); }
    function withdrawFrom(Vault v, uint256 amount) external { v.withdraw(amount); }
    receive() external payable { revert("no thanks"); }
}

/// Tries to call withdraw again from inside the payment.
contract GreedyReceiver {
    Vault immutable v;
    constructor(Vault v_) { v = v_; }
    function start() external payable { v.deposit{value: msg.value}(); v.withdraw(msg.value / 2); }
    receive() external payable { if (address(v).balance > 0) v.withdraw(msg.value); }
}

/// Re-enters withdraw with money it really owns, and records whether the vault let it in.
contract PoliteReentrant {
    Vault immutable v;
    bool public reentered;
    bool public tried;
    uint256 public bookedDuringPayment = type(uint256).max;
    constructor(Vault v_) { v = v_; }
    function start() external payable { v.deposit{value: msg.value}(); v.withdraw(1 ether); }
    receive() external payable {
        bookedDuringPayment = v.balanceOf(address(this));
        if (!tried) {
            tried = true;
            try v.withdraw(1 ether) { reentered = true; } catch {}
        }
    }
}

/// Core tests for step 1. Run with: npx hardhat test solidity test/Vault.t.sol
contract VaultTest is Test {
    Vault vault;
    address alice = makeAddr("alice");
    address bob = makeAddr("bob");
    bytes32 constant GUARD_SLOT = 0x9b779b17422d0df92223018b32b4d1fa46e071723d6817e2486d003becc55f00;

    event Deposited(address indexed account, uint256 amount);
    event Withdrawn(address indexed account, uint256 amount);

    function setUp() public {
        vault = new Vault();
        vm.deal(alice, 100 ether);
        vm.deal(bob, 100 ether);
    }

    function test_DepositCreditsTheSender() public {
        vm.prank(alice);
        vault.deposit{value: 3 ether}();
        assertEq(vault.balanceOf(alice), 3 ether);
        assertEq(vault.totalDeposits(), 3 ether);
        assertEq(address(vault).balance, 3 ether);
    }

    function test_DepositEmitsAnEvent() public {
        vm.expectEmit(true, false, false, true, address(vault));
        emit Deposited(alice, 2 ether);
        vm.prank(alice);
        vault.deposit{value: 2 ether}();
    }

    function test_ZeroDepositReverts() public {
        vm.prank(alice);
        vm.expectRevert(Vault.ZeroAmount.selector);
        vault.deposit{value: 0}();
    }

    function test_WithdrawPaysTheSender() public {
        vm.startPrank(alice);
        vault.deposit{value: 5 ether}();
        uint256 before = alice.balance;
        vault.withdraw(2 ether);
        vm.stopPrank();
        assertEq(alice.balance - before, 2 ether);
        assertEq(vault.balanceOf(alice), 3 ether);
        assertEq(vault.totalDeposits(), 3 ether);
    }

    function test_WithdrawEmitsAnEvent() public {
        vm.startPrank(alice);
        vault.deposit{value: 5 ether}();
        vm.expectEmit(true, false, false, true, address(vault));
        emit Withdrawn(alice, 5 ether);
        vault.withdraw(5 ether);
        vm.stopPrank();
    }

    function test_CannotWithdrawMoreThanYourBalance() public {
        vm.prank(bob);
        vault.deposit{value: 10 ether}();
        vm.startPrank(alice);
        vault.deposit{value: 1 ether}();
        vm.expectRevert(abi.encodeWithSelector(Vault.InsufficientBalance.selector, 2 ether, 1 ether));
        vault.withdraw(2 ether);
        vm.stopPrank();
    }

    function test_ZeroWithdrawReverts() public {
        vm.startPrank(alice);
        vault.deposit{value: 1 ether}();
        vm.expectRevert(Vault.ZeroAmount.selector);
        vault.withdraw(0);
        vm.stopPrank();
    }

    function test_AccountsAreIndependent() public {
        vm.prank(alice);
        vault.deposit{value: 4 ether}();
        vm.prank(bob);
        vault.deposit{value: 6 ether}();
        vm.prank(bob);
        vault.withdraw(6 ether);
        assertEq(vault.balanceOf(alice), 4 ether);
        assertEq(vault.balanceOf(bob), 0);
        assertEq(vault.totalDeposits(), 4 ether);
    }

    function test_PlainEtherIsRefused() public {
        vm.prank(alice);
        (bool ok, bytes memory ret) = address(vault).call{value: 1 ether}("");
        assertFalse(ok);
        assertEq(bytes4(ret), Vault.UseDeposit.selector);
    }

    function test_FailedPaymentRollsBack() public {
        RejectingReceiver r = new RejectingReceiver();
        r.depositInto{value: 1 ether}(vault);
        vm.expectRevert(Vault.TransferFailed.selector);
        r.withdrawFrom(vault, 1 ether);
        assertEq(vault.balanceOf(address(r)), 1 ether);
        assertEq(vault.totalDeposits(), 1 ether);
    }

    function test_ReentryIsRefused() public {
        vm.prank(alice);
        vault.deposit{value: 10 ether}();
        GreedyReceiver g = new GreedyReceiver(vault);
        vm.expectRevert(Vault.TransferFailed.selector);
        g.start{value: 2 ether}();
        assertEq(address(vault).balance, 10 ether);
    }

    function test_BooksAreUpdatedBeforeThePayment() public {
        PoliteReentrant p = new PoliteReentrant(vault);
        p.start{value: 3 ether}();
        assertEq(p.bookedDuringPayment(), 2 ether, "checks-effects-interactions: update balanceOf before the call");
    }

    function test_WithdrawIsNonReentrant() public {
        PoliteReentrant p = new PoliteReentrant(vault);
        p.start{value: 3 ether}();
        assertTrue(p.tried());
        assertFalse(p.reentered(), "withdraw must carry the nonReentrant modifier");
    }

    function test_UsesOpenZeppelinReentrancyGuard() public view {
        assertEq(uint256(vm.load(address(vault), GUARD_SLOT)), 1, "Vault must inherit ReentrancyGuard");
    }

    /// Fuzz: whatever the amounts, the books always match the ETH actually held.
    function testFuzz_BooksMatchTheBalance(uint96 a, uint96 b, uint96 out) public {
        vm.assume(a > 0 && b > 0);
        vm.deal(alice, a);
        vm.deal(bob, b);
        vm.prank(alice);
        vault.deposit{value: a}();
        vm.prank(bob);
        vault.deposit{value: b}();
        uint256 w = bound(out, 1, a);
        vm.prank(alice);
        vault.withdraw(w);
        assertEq(vault.totalDeposits(), address(vault).balance);
        assertEq(vault.balanceOf(alice) + vault.balanceOf(bob), vault.totalDeposits());
    }
}
