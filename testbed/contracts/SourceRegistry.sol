// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;
/// Source registry (network A): gateway writes an IoT event attestation (hash only, no raw data).
contract SourceRegistry {
    mapping(address => bool) public gateway;
    uint256 public nonce;
    event Recorded(uint256 indexed nonce, bytes32 deviceIdHash, uint64 seq, bytes32 dataHash);
    constructor(address gw) { gateway[gw] = true; }
    function submit(bytes32 deviceIdHash, uint64 seq, bytes32 dataHash) external returns (uint256 n) {
        require(gateway[msg.sender], "not gateway");
        n = ++nonce;
        emit Recorded(n, deviceIdHash, seq, dataHash);
    }
}
