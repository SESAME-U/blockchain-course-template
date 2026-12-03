// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

import {Test} from "forge-std/Test.sol";
import {ShipmentRegistry} from "../contracts/ShipmentRegistry.sol";

/// Core tests for Lab 7. Run with: npx hardhat test solidity
contract ShipmentRegistryTest is Test {
    ShipmentRegistry registry;

    address port = address(this); // the test contract deploys, so it is the operator
    address shippingLine = makeAddr("shippingLine");
    address broker = makeAddr("broker");
    address importer = makeAddr("importer");
    address mallory = makeAddr("mallory");
    bytes32 constant BILL_OF_LADING = keccak256("BL-RADES-2026-0042");

    event ShipmentCreated(uint256 indexed id, address indexed custodian, bytes32 docHash);
    event CustodyTransferred(uint256 indexed id, address indexed from, address indexed to);
    event StatusChanged(uint256 indexed id, ShipmentRegistry.Status status);

    function setUp() public {
        registry = new ShipmentRegistry();
    }

    function _created() internal returns (uint256) {
        return registry.createShipment(shippingLine, BILL_OF_LADING);
    }

    // ---- Step 1: create and read ---------------------------------------------------------------
    function test_DeployerIsTheOperator() public view {
        assertEq(registry.operator(), port);
        assertEq(registry.shipmentCount(), 0);
    }

    function test_CreateStoresTheShipment() public {
        vm.warp(1_767_225_600);
        uint256 id = _created();
        assertEq(id, 1);
        ShipmentRegistry.Shipment memory s = registry.getShipment(id);
        assertEq(s.custodian, shippingLine);
        assertEq(uint8(s.status), uint8(ShipmentRegistry.Status.Created));
        assertEq(s.updatedAt, 1_767_225_600);
        assertEq(s.docHash, BILL_OF_LADING);
    }

    function test_IdsCountUp() public {
        assertEq(_created(), 1);
        assertEq(registry.createShipment(broker, bytes32(0)), 2);
        assertEq(registry.shipmentCount(), 2);
    }

    function test_CreateEmitsAnEvent() public {
        vm.expectEmit(true, true, false, true, address(registry));
        emit ShipmentCreated(1, shippingLine, BILL_OF_LADING);
        _created();
    }

    function test_OnlyTheOperatorCreates() public {
        vm.prank(mallory);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.NotOperator.selector, mallory));
        registry.createShipment(mallory, BILL_OF_LADING);
    }

    function test_CustodianCannotBeZero() public {
        vm.expectRevert(ShipmentRegistry.ZeroAddress.selector);
        registry.createShipment(address(0), BILL_OF_LADING);
    }

    function test_UnknownShipmentReverts() public {
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.UnknownShipment.selector, 7));
        registry.getShipment(7);
    }

    // ---- Step 2: custody -------------------------------------------------------------------------
    function test_CustodianHandsOver() public {
        uint256 id = _created();
        vm.expectEmit(true, true, true, false, address(registry));
        emit CustodyTransferred(id, shippingLine, broker);
        vm.prank(shippingLine);
        registry.transferCustody(id, broker);
        assertEq(registry.getShipment(id).custodian, broker);
    }

    function test_OnlyTheCustodianHandsOver() public {
        uint256 id = _created();
        vm.prank(mallory);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.NotCustodian.selector, id, mallory));
        registry.transferCustody(id, mallory);
    }

    function test_EvenTheOperatorIsNotTheCustodian() public {
        uint256 id = _created();
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.NotCustodian.selector, id, port));
        registry.transferCustody(id, port);
    }

    function test_PreviousCustodianLosesControl() public {
        uint256 id = _created();
        vm.prank(shippingLine);
        registry.transferCustody(id, broker);
        vm.prank(shippingLine);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.NotCustodian.selector, id, shippingLine));
        registry.transferCustody(id, shippingLine);
    }

    function test_CannotHandToTheZeroAddress() public {
        uint256 id = _created();
        vm.prank(shippingLine);
        vm.expectRevert(ShipmentRegistry.ZeroAddress.selector);
        registry.transferCustody(id, address(0));
    }

    function test_TransferUpdatesTheTimestamp() public {
        uint256 id = _created();
        vm.warp(block.timestamp + 3 days);
        vm.prank(shippingLine);
        registry.transferCustody(id, broker);
        assertEq(registry.getShipment(id).updatedAt, block.timestamp);
    }

    function test_TransferOfAnUnknownShipmentReverts() public {
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.UnknownShipment.selector, 99));
        registry.transferCustody(99, broker);
    }

    // ---- Step 3: status ---------------------------------------------------------------------------
    function test_StatusMovesForward() public {
        uint256 id = _created();
        vm.startPrank(shippingLine);
        vm.expectEmit(true, false, false, true, address(registry));
        emit StatusChanged(id, ShipmentRegistry.Status.InTransit);
        registry.updateStatus(id, ShipmentRegistry.Status.InTransit);
        registry.updateStatus(id, ShipmentRegistry.Status.AtPort);
        vm.stopPrank();
        assertEq(uint8(registry.getShipment(id).status), uint8(ShipmentRegistry.Status.AtPort));
    }

    function test_StatusCanSkipAhead() public {
        uint256 id = _created();
        vm.prank(shippingLine);
        registry.updateStatus(id, ShipmentRegistry.Status.AtPort);
        assertEq(uint8(registry.getShipment(id).status), uint8(ShipmentRegistry.Status.AtPort));
    }

    function test_StatusNeverMovesBack() public {
        uint256 id = _created();
        vm.startPrank(shippingLine);
        registry.updateStatus(id, ShipmentRegistry.Status.AtPort);
        vm.expectRevert(abi.encodeWithSelector(
            ShipmentRegistry.InvalidStatus.selector, ShipmentRegistry.Status.AtPort, ShipmentRegistry.Status.InTransit));
        registry.updateStatus(id, ShipmentRegistry.Status.InTransit);
        vm.stopPrank();
    }

    function test_StatusCannotStandStill() public {
        uint256 id = _created();
        vm.prank(shippingLine);
        vm.expectRevert(abi.encodeWithSelector(
            ShipmentRegistry.InvalidStatus.selector, ShipmentRegistry.Status.Created, ShipmentRegistry.Status.Created));
        registry.updateStatus(id, ShipmentRegistry.Status.Created);
    }

    function test_OnlyTheCustodianUpdatesStatus() public {
        uint256 id = _created();
        vm.prank(mallory);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.NotCustodian.selector, id, mallory));
        registry.updateStatus(id, ShipmentRegistry.Status.Released);
    }

    function test_ReleasedIsFinal() public {
        uint256 id = _created();
        vm.startPrank(shippingLine);
        registry.updateStatus(id, ShipmentRegistry.Status.Released);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.AlreadyReleased.selector, id));
        registry.transferCustody(id, importer);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.AlreadyReleased.selector, id));
        registry.updateStatus(id, ShipmentRegistry.Status.Released);
        vm.stopPrank();
    }

    function test_FullJourney() public {
        uint256 id = _created();
        vm.prank(shippingLine);
        registry.updateStatus(id, ShipmentRegistry.Status.InTransit);
        vm.prank(shippingLine);
        registry.transferCustody(id, broker);
        vm.prank(broker);
        registry.updateStatus(id, ShipmentRegistry.Status.AtPort);
        vm.prank(broker);
        registry.transferCustody(id, importer);
        vm.prank(importer);
        registry.updateStatus(id, ShipmentRegistry.Status.Released);
        ShipmentRegistry.Shipment memory s = registry.getShipment(id);
        assertEq(s.custodian, importer);
        assertEq(uint8(s.status), uint8(ShipmentRegistry.Status.Released));
    }

    /// Fuzz: whatever the custodian, only that address can act on the shipment.
    function testFuzz_OnlyTheCustodianActs(address custodian, address stranger) public {
        vm.assume(custodian != address(0) && stranger != custodian);
        uint256 id = registry.createShipment(custodian, BILL_OF_LADING);
        vm.prank(stranger);
        vm.expectRevert(abi.encodeWithSelector(ShipmentRegistry.NotCustodian.selector, id, stranger));
        registry.updateStatus(id, ShipmentRegistry.Status.InTransit);
        vm.prank(custodian);
        registry.updateStatus(id, ShipmentRegistry.Status.InTransit);
    }
}
