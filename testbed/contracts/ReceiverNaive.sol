// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;
/// Intentionally vulnerable variant (control case for negative tests):
/// lacks domain separation and does not reject repeated signatures from the same attestor
/// (error class similar to the reported cross-chain voting vulnerability, Celer 2023).
contract ReceiverNaive {
    mapping(address => bool) public isAttestor;
    uint256 public immutable k;
    mapping(uint256 => bool) public consumed;
    event Accepted(uint256 indexed nonce, bytes32 deviceIdHash, uint64 seq, bytes32 dataHash);
    constructor(address[] memory attestors, uint256 k_) {
        for (uint256 i = 0; i < attestors.length; i++) isAttestor[attestors[i]] = true;
        k = k_;
    }
    function digest(uint256 n, bytes32 dev, uint64 seq, bytes32 h) public pure returns (bytes32) {
        bytes32 inner = keccak256(abi.encode(n, dev, seq, h));
        return keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", inner));
    }
    function accept(uint256 n, bytes32 dev, uint64 seq, bytes32 h, bytes[] calldata sigs) external {
        require(!consumed[n], "replay");
        bytes32 d = digest(n, dev, seq, h);
        uint256 valid = 0;
        for (uint256 i = 0; i < sigs.length; i++) {
            (bytes32 r, bytes32 s, uint8 v) = abi.decode(abi.encodePacked(sigs[i][0:64], bytes32(uint256(uint8(sigs[i][64])))), (bytes32, bytes32, uint8));
            if (isAttestor[ecrecover(d, v, r, s)]) valid++;
        }
        require(valid >= k, "below threshold");
        consumed[n] = true;
        emit Accepted(n, dev, seq, h);
    }
}
