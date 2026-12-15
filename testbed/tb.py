"""Local HAEF testbed: IoT device -> gateway -> network A -> k-of-n attestors -> network B.

Two local EVM networks (Anvil). Devices sign readings with Ed25519 keys.
The gateway verifies the signature and writes only the hash to SourceRegistry on A.
Attestors wait for d confirmations, sign the domain-separated message, and a relayer
submits k signatures to Receiver on B. Timing labels t0..t5 (seconds, perf_counter):
  t0 device signs reading                  t3 k signatures collected
  t1 event observed in network A block     t4 transaction submitted to network B
  t2 d confirmations reached               t5 accepted on B
"""
from __future__ import annotations

import json, os, subprocess, threading, time, hashlib, statistics
from dataclasses import dataclass, field

from eth_account import Account
from eth_account.messages import encode_defunct
from web3 import Web3
import nacl.signing

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = json.load(open(os.path.join(HERE, "build.json")))
ANVIL = os.path.expanduser("~/.foundry/bin/anvil")
MNEMONIC_KEYS = [  # default Anvil accounts 0..4
    "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80",
    "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d",
    "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a",
    "0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6",
    "0x47e54a7d64e6e5bd5c79f40b4a48c9e3c4ebb0e9f1df7df4c63e60c6d8a1c3f2",
]


def start_anvil(port, chain_id, block_time=None, extra=()):
    args = [ANVIL, "--port", str(port), "--chain-id", str(chain_id), "--silent"]
    if block_time:
        args += ["--block-time", str(block_time)]
    args += list(extra)
    p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = Web3(Web3.HTTPProvider(f"http://127.0.0.1:{port}", request_kwargs={"timeout": 30}))
    for _ in range(100):
        try:
            w.eth.block_number
            break
        except Exception:
            time.sleep(0.1)
    return p, w


class Sender:
    """Signs and sends transactions with a local nonce counter (without waiting for confirmation)."""

    def __init__(self, w3, key):
        self.w3, self.acct = w3, Account.from_key(key)
        self.nonce = w3.eth.get_transaction_count(self.acct.address)
        self.lock = threading.Lock()
        self.chain_id = w3.eth.chain_id

    def send(self, fn, gas=400_000):
        with self.lock:
            tx = fn.build_transaction({"from": self.acct.address, "nonce": self.nonce, "gas": gas,
                                       "maxFeePerGas": 10**10, "maxPriorityFeePerGas": 10**9,
                                       "chainId": self.chain_id})
            self.nonce += 1
            signed = self.acct.sign_transaction(tx)
            return self.w3.eth.send_raw_transaction(signed.raw_transaction)


def deploy(w3, key, name, *args):
    c = w3.eth.contract(abi=BUILD[name]["abi"], bytecode=BUILD[name]["bin"])
    acct = Account.from_key(key)
    tx = c.constructor(*args).build_transaction({"from": acct.address, "nonce": w3.eth.get_transaction_count(acct.address),
                                                 "gas": 3_000_000, "maxFeePerGas": 10**10, "maxPriorityFeePerGas": 10**9})
    h = w3.eth.send_raw_transaction(acct.sign_transaction(tx).raw_transaction)
    r = w3.eth.wait_for_transaction_receipt(h, timeout=60, poll_latency=0.05)
    return w3.eth.contract(address=r.contractAddress, abi=BUILD[name]["abi"])


def sign_attest(receiver, key, n, dev, seq, h):
    d_inner = receiver.functions.digest(n, dev, seq, h).call()
    # digest() already includes the EIP-191 prefix; sign the raw hash
    return Account.unsafe_sign_hash(d_inner, key).signature


def sign_attest_local(inner_digest_fn, key, n, dev, seq, h):
    return Account.unsafe_sign_hash(inner_digest_fn(n, dev, seq, h), key).signature


@dataclass
class Ev:
    i: int
    t0: float = 0; t1: float = 0; t2: float = 0; t3: float = 0; t4: float = 0; t5: float = 0
    nonce: int = 0; blk: int = 0; dev: bytes = b""; seq: int = 0; h: bytes = b""
    sigs: list = field(default_factory=list)
    tx_b: bytes | None = None
    gas_b: int = 0


def pct(xs, p):
    xs = sorted(xs)
    if not xs:
        return float("nan")
    k = (len(xs) - 1) * p / 100
    f, c = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[f] + (xs[c] - xs[f]) * (k - f)


def summarize(xs):
    return {"n": len(xs), "p50": pct(xs, 50), "p95": pct(xs, 95), "p99": pct(xs, 99),
            "mean": statistics.mean(xs) if xs else float("nan")}
