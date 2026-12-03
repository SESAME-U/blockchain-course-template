// SPDX-License-Identifier: MIT
pragma solidity ^0.8.34;

/// @title GasLab: one function per EVM cost you should know (provided, do not edit)
/// @notice scripts/gas-report.ts calls each function in a fresh, known state and prints the gas used.
contract GasLab {
    uint256 public number;
    mapping(uint256 => uint256) public values;
    string public note;
    bytes32 public noteHash;

    struct Loose {
        uint256 a;
        uint256 b;
        uint256 c;
    } // three 32-byte slots

    struct Packed {
        uint64 a;
        uint64 b;
        uint128 c;
    } // one 32-byte slot

    Loose public loose;
    Packed public packed;
    uint256[] public items;

    event Noted(bytes32 indexed hash, string text);

    function doNothing() external {}

    function setNumber(uint256 v) external {
        number = v;
    }

    function writeSlot(uint256 key, uint256 v) external {
        values[key] = v;
    }

    function storeString(string calldata text) external {
        note = text;
    }

    function storeHash(string calldata text) external {
        noteHash = keccak256(bytes(text));
    }

    function emitNote(string calldata text) external {
        emit Noted(keccak256(bytes(text)), text);
    }

    function setLoose(uint64 a, uint64 b, uint128 c) external {
        loose = Loose(a, b, c);
    }

    function setPacked(uint64 a, uint64 b, uint128 c) external {
        packed = Packed(a, b, c);
    }

    function pushItems(uint256 n) external {
        for (uint256 i = 0; i < n; ++i) {
            items.push(i);
        }
    }

    function sumItems() external view returns (uint256 total) {
        uint256 n = items.length;
        for (uint256 i = 0; i < n; ++i) {
            total += items[i];
        }
    }
}
