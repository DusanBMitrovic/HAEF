"""One attestor as its own OS process. Every RPC call and the submission to the relayer pass an injected network delay."""
import hashlib, json, math, os, random, sys, time, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "testbed"))
from eth_abi import encode; from eth_account import Account; from web3 import Web3
from tb import BUILD
idx, d, rtt_ms, seed, src_addr, rcv_addr, port_a, relay_port = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6], sys.argv[7], sys.argv[8]
key = "0x" + hashlib.sha256(f"attestor-{idx}".encode()).hexdigest(); rng = random.Random(seed * 100 + idx)
def net():  # round trip: log-normal around the median RTT (sigma 0.3)
    if rtt_ms > 0: time.sleep(rtt_ms / 1000 * math.exp(rng.gauss(0, .3)))
w = Web3(Web3.HTTPProvider(f"http://127.0.0.1:{port_a}")); src = w.eth.contract(address=src_addr, abi=BUILD["SourceRegistry"]["abi"])
DOMAIN = Web3.keccak(text="HAEF-TESTBED-v1"); last = 0
while True:
    head = w.eth.block_number; net(); upto = head - d
    if upto > last:
        logs = src.events.Recorded().get_logs(from_block=last + 1, to_block=upto); net()
        seen = time.time(); batch = []
        for l in logs:
            a = l.args
            inner = Web3.keccak(encode(["bytes32", "uint256", "address", "uint256", "address", "uint256", "bytes32", "uint64", "bytes32"], [DOMAIN, 1001, src_addr, 1002, rcv_addr, a.nonce, a.deviceIdHash, a.seq, a.dataHash]))
            sig = Account.unsafe_sign_hash(Web3.keccak(b"\x19Ethereum Signed Message:\n32" + inner), key).signature
            batch.append([a.nonce, "0x" + bytes(a.deviceIdHash).hex(), a.seq, "0x" + bytes(a.dataHash).hex(), "0x" + bytes(sig).hex(), l.blockNumber])
        if batch:
            net(); urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{relay_port}", data=json.dumps({"i": idx, "seen": seen, "b": batch}).encode()), timeout=30).read()
        last = upto
    time.sleep(0.02)
