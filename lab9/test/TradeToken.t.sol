// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {Test} from "forge-std/Test.sol";
import {TradeToken} from "../contracts/TradeToken.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";
import {ERC20Capped} from "@openzeppelin/contracts/token/ERC20/extensions/ERC20Capped.sol";
import {IERC20Errors} from "@openzeppelin/contracts/interfaces/draft-IERC6093.sol";

/// Core tests for step 1. Run with: npx hardhat test solidity
contract TradeTokenTest is Test {
    TradeToken token;
    address issuer = address(this); // the test contract deploys, so it is the owner
    address supplier = makeAddr("supplier");
    address funder = makeAddr("funder");
    address mallory = makeAddr("mallory");

    event Transfer(address indexed from, address indexed to, uint256 value);
    event Approval(address indexed owner, address indexed spender, uint256 value);

    function setUp() public {
        token = new TradeToken();
    }

    function test_NameSymbolDecimals() public view {
        assertEq(token.name(), "Tunis Trade Token");
        assertEq(token.symbol(), "TTT");
        assertEq(token.decimals(), 18);
    }

    function test_InitialSupplyGoesToTheDeployer() public view {
        assertEq(token.totalSupply(), 100_000 ether);
        assertEq(token.balanceOf(issuer), 100_000 ether);
    }

    function test_CapAndOwner() public view {
        assertEq(token.cap(), 1_000_000 ether);
        assertEq(token.owner(), issuer);
    }

    function test_TransferMovesTokensAndEmits() public {
        vm.expectEmit(true, true, false, true, address(token));
        emit Transfer(issuer, supplier, 250 ether);
        assertTrue(token.transfer(supplier, 250 ether));
        assertEq(token.balanceOf(supplier), 250 ether);
        assertEq(token.balanceOf(issuer), 99_750 ether);
    }

    function test_CannotTransferMoreThanYouHave() public {
        vm.prank(supplier);
        vm.expectRevert(abi.encodeWithSelector(IERC20Errors.ERC20InsufficientBalance.selector, supplier, 0, 1));
        token.transfer(funder, 1);
    }

    function test_ApproveThenTransferFrom() public {
        token.transfer(supplier, 1_000 ether);
        vm.prank(supplier);
        vm.expectEmit(true, true, false, true, address(token));
        emit Approval(supplier, funder, 400 ether);
        token.approve(funder, 400 ether);
        vm.prank(funder);
        token.transferFrom(supplier, funder, 300 ether);
        assertEq(token.balanceOf(funder), 300 ether);
        assertEq(token.allowance(supplier, funder), 100 ether);
    }

    function test_TransferFromBeyondTheAllowanceReverts() public {
        token.approve(funder, 10 ether);
        vm.prank(funder);
        vm.expectRevert(abi.encodeWithSelector(IERC20Errors.ERC20InsufficientAllowance.selector, funder, 10 ether, 11 ether));
        token.transferFrom(issuer, funder, 11 ether);
    }

    function test_OwnerMints() public {
        token.mint(supplier, 5_000 ether);
        assertEq(token.balanceOf(supplier), 5_000 ether);
        assertEq(token.totalSupply(), 105_000 ether);
    }

    function test_NobodyElseMints() public {
        vm.prank(mallory);
        vm.expectRevert(abi.encodeWithSelector(Ownable.OwnableUnauthorizedAccount.selector, mallory));
        token.mint(mallory, 1 ether);
    }

    function test_MintingUpToTheCapWorks() public {
        token.mint(funder, 900_000 ether);
        assertEq(token.totalSupply(), token.cap());
    }

    function test_MintingPastTheCapReverts() public {
        vm.expectRevert(abi.encodeWithSelector(ERC20Capped.ERC20ExceededCap.selector, 1_000_000 ether + 1, 1_000_000 ether));
        token.mint(funder, 900_000 ether + 1);
    }

    function test_OwnershipCanBeHandedOver() public {
        token.transferOwnership(funder);
        vm.expectRevert(abi.encodeWithSelector(Ownable.OwnableUnauthorizedAccount.selector, issuer));
        token.mint(issuer, 1);
        vm.prank(funder);
        token.mint(funder, 1);
    }

    /// Fuzz: transfers never create or destroy tokens.
    function testFuzz_TransfersConserveSupply(uint256 amount) public {
        amount = bound(amount, 0, 100_000 ether);
        token.transfer(supplier, amount);
        assertEq(token.balanceOf(issuer) + token.balanceOf(supplier), token.totalSupply());
        assertEq(token.totalSupply(), 100_000 ether);
    }
}
