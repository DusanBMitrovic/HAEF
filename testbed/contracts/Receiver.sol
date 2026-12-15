// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;
/// Destination receiver (network B): k-of-n attestation with domain separation and replay protection.
contract Receiver {
    bytes32 public constant DOMAIN = keccak256("HAEF-TESTBED-v1");
    mapping(address => bool) public isAttestor;
    uint256 public immutable k;
    uint256 public immutable srcChainId;
    address public immutable srcEmitter;
    mapping(uint256 => bool) public consumed;
    event Accepted(uint256 indexed nonce, bytes32 deviceIdHash, uint64 seq, bytes32 dataHash);

    constructor(address[] memory attestors, uint256 k_, uint256 srcChainId_, address srcEmitter_) {
        for (uint256 i = 0; i < attestors.length; i++) isAttestor[attestors[i]] = true;
        k = k_; srcChainId = srcChainId_; srcEmitter = srcEmitter_;
    }

    function digest(uint256 n, bytes32 dev, uint64 seq, bytes32 h) public view returns (bytes32) {
        bytes32 inner = keccak256(abi.encode(DOMAIN, srcChainId, srcEmitter, block.chainid, address(this), n, dev, seq, h));
        return keccak256(abi.encodePacked("\x19Ethereum Signed Message:\n32", inner));
    }

    function accept(uint256 n, bytes32 dev, uint64 seq, bytes32 h, bytes[] calldata sigs) external {
        require(!consumed[n], "replay");
        bytes32 d = digest(n, dev, seq, h);
        address last = address(0);
        uint256 valid = 0;
        for (uint256 i = 0; i < sigs.length; i++) {
            address s = recover(d, sigs[i]);
            require(s > last, "unsorted/duplicate signer"); // strictly increasing => no duplicates
            require(isAttestor[s], "unknown signer");
            last = s;
            valid++;
        }
        require(valid >= k, "below threshold");
        consumed[n] = true;
        emit Accepted(n, dev, seq, h);
    }

    function recover(bytes32 d, bytes calldata sig) internal pure returns (address) {
        require(sig.length == 65, "sig len");
        bytes32 r; bytes32 s; uint8 v;
        assembly { r := calldataload(sig.offset) s := calldataload(add(sig.offset, 32)) v := byte(0, calldataload(add(sig.offset, 64))) }
        require(uint256(s) <= 0x7FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF5D576E7357A4501DDFE92F46681B20A0, "malleable");
        address a = ecrecover(d, v, r, s);
        require(a != address(0), "bad sig");
        return a;
    }
}
