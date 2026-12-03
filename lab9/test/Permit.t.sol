// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {Test} from "forge-std/Test.sol";

/// The EIP-2612 functions, declared here so this file compiles before TradeToken has them.
interface IPermit {
    function permit(address owner, address spender, uint256 value, uint256 deadline, uint8 v, bytes32 r, bytes32 s) external;
    function nonces(address owner) external view returns (uint256);
    function DOMAIN_SEPARATOR() external view returns (bytes32);
    function allowance(address owner, address spender) external view returns (uint256);
    function transfer(address to, uint256 value) external returns (bool);
}

/// Stretch for Lab 9: signed approvals (EIP-2612). Run with: npx hardhat test solidity test/Permit.t.sol
contract PermitTest is Test {
    IPermit token;
    uint256 supplierKey = 0xA11CE;
    address supplier = vm.addr(supplierKey);
    address funder = makeAddr("funder");
    bytes32 constant PERMIT_TYPEHASH =
        keccak256("Permit(address owner,address spender,uint256 value,uint256 nonce,uint256 deadline)");

    function setUp() public {
        token = IPermit(deployCode("TradeToken.sol:TradeToken"));
        token.transfer(supplier, 1_000 ether);
    }

    function _sign(uint256 value, uint256 nonce, uint256 deadline) internal view returns (uint8, bytes32, bytes32) {
        bytes32 structHash = keccak256(abi.encode(PERMIT_TYPEHASH, supplier, funder, value, nonce, deadline));
        bytes32 digest = keccak256(abi.encodePacked("\x19\x01", token.DOMAIN_SEPARATOR(), structHash));
        return vm.sign(supplierKey, digest);
    }

    function test_SignedApprovalWorksWithoutAGasPayingSupplier() public {
        (uint8 v, bytes32 r, bytes32 s) = _sign(500 ether, 0, block.timestamp + 1 hours);
        vm.prank(funder); // the funder submits the supplier's signature and pays the gas
        token.permit(supplier, funder, 500 ether, block.timestamp + 1 hours, v, r, s);
        assertEq(token.allowance(supplier, funder), 500 ether);
        assertEq(token.nonces(supplier), 1);
    }

    function test_ASignatureCannotBeReplayed() public {
        (uint8 v, bytes32 r, bytes32 s) = _sign(500 ether, 0, block.timestamp + 1 hours);
        token.permit(supplier, funder, 500 ether, block.timestamp + 1 hours, v, r, s);
        vm.expectRevert();
        token.permit(supplier, funder, 500 ether, block.timestamp + 1 hours, v, r, s);
    }

    function test_AnExpiredSignatureIsRefused() public {
        uint256 deadline = block.timestamp + 1 hours;
        (uint8 v, bytes32 r, bytes32 s) = _sign(500 ether, 0, deadline);
        vm.warp(deadline + 1);
        vm.expectRevert();
        token.permit(supplier, funder, 500 ether, deadline, v, r, s);
    }
}
