// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// @title A shared custody log for containers at the Port of Rades (starter)
/// @notice The port authority registers a shipment; whoever holds it hands it on and moves its
///         status forward. Every step is an event that the shipping line, the customs broker and
///         the importer can all read. The bill of lading itself stays off chain: only its hash is here.
contract ShipmentRegistry {
    enum Status {
        None,       // 0: the shipment does not exist
        Created,    // 1: registered by the port authority
        InTransit,  // 2: on the way
        AtPort,     // 3: arrived at the terminal
        Released    // 4: cleared and handed to the importer; nothing can change after this
    }

    /// Stretch (step 6): this order uses three 32-byte storage slots. Reorder the fields to use two.
    struct Shipment {
        address custodian;
        bytes32 docHash;
        Status status;
        uint64 updatedAt;
    }

    address public immutable operator;
    uint256 public shipmentCount;
    mapping(uint256 => Shipment) private shipments;

    event ShipmentCreated(uint256 indexed id, address indexed custodian, bytes32 docHash);
    event CustodyTransferred(uint256 indexed id, address indexed from, address indexed to);
    event StatusChanged(uint256 indexed id, Status status);

    error NotOperator(address caller);
    error NotCustodian(uint256 id, address caller);
    error UnknownShipment(uint256 id);
    error InvalidStatus(Status current, Status requested);
    error AlreadyReleased(uint256 id);
    error ZeroAddress();

    constructor() {
        operator = msg.sender;
    }

    // Step 1
    /// @notice Only the operator registers shipments. Ids start at 1 and count up.
    function createShipment(address custodian, bytes32 docHash) external returns (uint256 id) {
        // TODO Step 1: only the operator; no zero custodian; id = ++shipmentCount; store; emit ShipmentCreated
        revert("TODO: createShipment");
    }

    /// @notice Read a shipment. Unknown ids revert instead of returning an empty record.
    function getShipment(uint256 id) external view returns (Shipment memory) {
        // TODO Step 1: return the shipment, through _existing so unknown ids revert
        revert("TODO: getShipment");
    }

    // Step 2
    /// @notice The current custodian hands the shipment to someone else, unless it is already released.
    function transferCustody(uint256 id, address to) external {
        // TODO Step 2: only the custodian; not after Released; no zero address; emit, then update
        revert("TODO: transferCustody");
    }

    // Step 3
    /// @notice The custodian moves the status strictly forward: Created -> InTransit -> AtPort -> Released.
    ///         Skipping ahead is allowed; going back or standing still is not.
    function updateStatus(uint256 id, Status next) external {
        // TODO Step 3: only the custodian; not after Released; strictly forward; update, then emit
        revert("TODO: updateStatus");
    }

    function _existing(uint256 id) internal view returns (Shipment storage s) {
        // TODO Step 1: load shipments[id]; revert UnknownShipment(id) if its status is None
        revert("TODO: _existing");
    }
}
