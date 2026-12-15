"""Eksperimenti E1-E6 na lokalnom testbedu. Rezultati -> results_testbed.json."""
from __future__ import annotations

import json, os, sys, threading, time, hashlib, platform
from eth_abi import encode
from eth_account import Account
from web3 import Web3
import nacl.signing

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tb import *  # noqa

DOMAIN = Web3.keccak(text="HAEF-TESTBED-v1")
OUT = os.path.join(HERE, "results_testbed.json")
RESULTS = json.load(open(OUT)) if os.path.exists(OUT) else {}
ATT_KEYS = ["0x" + hashlib.sha256(f"attestor-{i}".encode()).hexdigest() for i in range(12)]


def save():
    RESULTS["_env"] = {"python": platform.python_version(), "cpu": platform.processor() or platform.machine(),
                       "nproc": os.cpu_count(), "anvil": subprocess.run([ANVIL, "--version"], capture_output=True, text=True).stdout.split("\n")[0]}
    json.dump(RESULTS, open(OUT, "w"), indent=1)


def make_digest(src_chain, src_emitter, dst_chain, receiver_addr):
    def f(n, dev, seq, h):
        inner = Web3.keccak(encode(["bytes32", "uint256", "address", "uint256", "address", "uint256", "bytes32", "uint64", "bytes32"],
                                   [DOMAIN, src_chain, src_emitter, dst_chain, receiver_addr, n, dev, seq, h]))
        return Web3.keccak(b"\x19Ethereum Signed Message:\n32" + inner)
    return f


def sorted_sigs(digest, keys):
    pairs = []
    for k in keys:
        a = Account.from_key(k)
        pairs.append((int(a.address, 16), Account.unsafe_sign_hash(digest, k).signature))
    pairs.sort()
    return [s for _, s in pairs]


class Testbed:
    def __init__(self, n_att=5, k=3, block_time_a=1, block_time_b=1.3, port=8545):
        self.pa, self.wa = start_anvil(port, 1001, block_time_a)
        self.pb, self.wb = start_anvil(port + 1, 1002, block_time_b)
        gw_key, rel_key = MNEMONIC_KEYS[1], MNEMONIC_KEYS[2]
        self.src = deploy(self.wa, MNEMONIC_KEYS[0], "SourceRegistry", Account.from_key(gw_key).address)
        self.att_keys = ATT_KEYS[:n_att]
        atts = [Account.from_key(x).address for x in self.att_keys]
        self.rcv = deploy(self.wb, MNEMONIC_KEYS[0], "Receiver", atts, k, 1001, self.src.address)
        self.k = k
        self.gw = Sender(self.wa, gw_key)
        self.rel = Sender(self.wb, rel_key)
        self.digest = make_digest(1001, self.src.address, 1002, self.rcv.address)
        self.device = nacl.signing.SigningKey(hashlib.sha256(b"device-1").digest())
        self.device_vk = self.device.verify_key  # gateway device identity registry

    def close(self):
        self.pa.terminate(); self.pb.terminate(); self.pa.wait(); self.pb.wait()

    def run_pipeline(self, n_events, rate, d, online=None, timeout=60):
        """Generates n_events at rate [events/s] with d-confirmation policy; returns a list of Ev."""
        online = self.att_keys if online is None else online
        evs = [Ev(i) for i in range(n_events)]
        by_tx = {}
        pending, lock = {}, threading.Lock()
        stop = threading.Event()
        topic = self.src.events.Recorded().abi
        start_blk = self.wa.eth.block_number

        def gateway():
            for e in evs:
                reading = json.dumps({"dev": "device-1", "seq": e.i, "temp_c": 21.5 + e.i % 7}).encode()
                e.t0 = time.perf_counter()
                signed = self.device.sign(reading)
                self.device_vk.verify(signed)  # gateway: verify the device signature (G0)
                e.dev = Web3.keccak(b"device-1"); e.seq = e.i; e.h = Web3.keccak(reading)
                h = self.gw.send(self.src.functions.submit(e.dev, e.seq, e.h), gas=120_000)
                by_tx[h] = e
                time.sleep(max(0.0, 1.0 / rate - (time.perf_counter() - e.t0)))

        def watcher_a():
            last = start_blk
            while not stop.is_set():
                head = self.wa.eth.block_number
                now = time.perf_counter()
                if head > last:
                    for b in range(last + 1, head + 1):
                        blk = self.wa.eth.get_block(b)
                        for txh in blk.transactions:
                            e = by_tx.get(txh)
                            if e and not e.t1:
                                rcpt = self.wa.eth.get_transaction_receipt(txh)
                                log = self.src.events.Recorded().process_receipt(rcpt)[0]
                                e.t1, e.blk, e.nonce = now, b, log.args.nonce
                                with lock:
                                    pending[e.i] = e
                    last = head
                with lock:
                    ready = [e for e in pending.values() if head - e.blk >= d]
                    for e in ready:
                        del pending[e.i]
                for e in ready:
                    e.t2 = time.perf_counter()
                    dg = self.digest(e.nonce, e.dev, e.seq, e.h)
                    if len(online) >= self.k:
                        e.sigs = sorted_sigs(dg, online[: self.k])
                        e.t3 = time.perf_counter()
                        e.tx_b = self.rel.send(self.rcv.functions.accept(e.nonce, e.dev, e.seq, e.h, e.sigs), gas=300_000)
                        e.t4 = time.perf_counter()
                time.sleep(0.02)

        def watcher_b():
            while not stop.is_set():
                for e in evs:
                    if e.tx_b and not e.t5:
                        try:
                            r = self.wb.eth.get_transaction_receipt(e.tx_b)
                        except Exception:
                            continue
                        if r and r.status == 1:
                            e.t5, e.gas_b = time.perf_counter(), r.gasUsed
                time.sleep(0.02)

        ths = [threading.Thread(target=f, daemon=True) for f in (watcher_a, watcher_b)]
        for t in ths: t.start()
        g = threading.Thread(target=gateway); g.start(); g.join()
        t_end = time.perf_counter() + timeout
        while time.perf_counter() < t_end and not all(e.t5 for e in evs if e.tx_b or len(online) >= self.k):
            if len(online) < self.k and all(e.t1 for e in evs) and time.perf_counter() > evs[-1].t1 + d + 5:
                break
            time.sleep(0.1)
        stop.set()
        for t in ths: t.join()
        return evs


def decompose(evs):
    ok = [e for e in evs if e.t5]
    return {
        "delivered": len(ok), "offered": len(evs),
        "L_safe": summarize([e.t5 - e.t0 for e in ok]),
        "src_inclusion_t1_t0": summarize([e.t1 - e.t0 for e in ok]),
        "finality_wait_t2_t1": summarize([e.t2 - e.t1 for e in ok]),
        "attest_t3_t2": summarize([e.t3 - e.t2 for e in ok]),
        "dst_t5_t3": summarize([e.t5 - e.t3 for e in ok]),
        "gas_b_mean": statistics.mean([e.gas_b for e in ok]) if ok else None,
    }


def e1_latency(n=60, rate=2.0):
    """E1: safe latency and its decomposition as a function of the d-confirmation policy."""
    out = {}
    for d in (0, 1, 3, 6):
        tb = Testbed()
        try:
            out[str(d)] = decompose(tb.run_pipeline(n, rate, d))
        finally:
            tb.close()
        print("E1 d=", d, round(out[str(d)]["L_safe"]["p50"], 3), round(out[str(d)]["L_safe"]["p95"], 3), out[str(d)]["delivered"])
    RESULTS["E1_latency_vs_confirmations"] = {"n_per_config": n, "rate_ev_s": rate, "block_time_a_s": 1, "block_time_b_s": 1.3, "k": 3, "n_att": 5, "by_d": out}
    save()


def e2_gas():
    """E2: gas funkcije accept() na B u zavisnosti od praga k (deterministicko merenje)."""
    out = {}
    for k in (1, 2, 3, 5, 7, 10):
        tb = Testbed(n_att=k + 2, k=k, block_time_a=None, block_time_b=None)
        try:
            gases = []
            for i in range(5):
                n, dev, seq, h = i + 1, Web3.keccak(b"d"), i, Web3.keccak(text=str(i))
                sigs = sorted_sigs(tb.digest(n, dev, seq, h), tb.att_keys[:k])
                txh = tb.rel.send(tb.rcv.functions.accept(n, dev, seq, h, sigs), gas=2_000_000)
                gases.append(tb.wb.eth.wait_for_transaction_receipt(txh, poll_latency=0.02).gasUsed)
            out[str(k)] = {"gas_mean": statistics.mean(gases), "gas_min": min(gases), "gas_max": max(gases), "calldata_sig_bytes": 65 * k}
        finally:
            tb.close()
        print("E2 k=", k, out[str(k)])
    g = tb.wa  # noqa
    RESULTS["E2_gas_vs_threshold"] = out
    save()


def expect_revert(fn, sender_addr):
    try:
        fn.call({"from": sender_addr})
        return False, "accepted"
    except Exception as ex:
        return True, str(ex).split("revert")[-1].strip(": '\"")[:60]


def e3_negative():
    """E3: verifier negative tests (R2c/R6 obligations) on Receiver and ReceiverNaive."""
    tb = Testbed(n_att=5, k=3, block_time_a=None, block_time_b=None)
    try:
        naive = deploy(tb.wb, MNEMONIC_KEYS[0], "ReceiverNaive", [Account.from_key(x).address for x in tb.att_keys], 3)
        rel = Account.from_key(MNEMONIC_KEYS[2]).address
        n, dev, seq, h = 1, Web3.keccak(b"dev"), 7, Web3.keccak(b"reading")
        good = sorted_sigs(tb.digest(n, dev, seq, h), tb.att_keys[:3])
        # signatures from the same attestors, but for another destination network/contract (wrong domain)
        other = make_digest(1001, tb.src.address, 9999, tb.rcv.address)
        wrong_dom = sorted_sigs(other(n, dev, seq, h), tb.att_keys[:3])
        outsider = ["0x" + hashlib.sha256(f"x{i}".encode()).hexdigest() for i in range(3)]
        forged = sorted_sigs(tb.digest(n, dev, seq, h), outsider)
        dup = [good[0]] * 3
        naive_good = sorted_sigs(naive.functions.digest(n, dev, seq, h).call(), tb.att_keys[:3])
        naive_wrongdom = naive_good  # naive digest is domain-independent, so the same signature works for every instance
        res = {"Receiver": {}, "ReceiverNaive": {}}
        cases = {
            "valid_k_of_n": (good, h, False),
            "below_threshold": (good[:2], h, True),
            "forged_signature": (forged, h, True),
            "duplicate_signer": (dup, h, True),
            "wrong_domain": (wrong_dom, h, True),
            "invalid_proof_mutated_payload": (good, Web3.keccak(b"tampered"), True),
        }
        for name, (sigs, hh, should_revert) in cases.items():
            rev, why = expect_revert(tb.rcv.functions.accept(n, dev, seq, hh, sigs), rel)
            res["Receiver"][name] = {"reverted": rev, "expected_revert": should_revert, "pass": rev == should_revert, "reason": why}
        ncases = {
            "valid_k_of_n": (naive_good, h, False),
            "below_threshold": (naive_good[:2], h, True),
            "forged_signature": (sorted_sigs(naive.functions.digest(n, dev, seq, h).call(), outsider), h, True),
            "duplicate_signer": ([naive_good[0]] * 3, h, True),
            "invalid_proof_mutated_payload": (naive_good, Web3.keccak(b"tampered"), True),
        }
        for name, (sigs, hh, should_revert) in ncases.items():
            rev, why = expect_revert(naive.functions.accept(n, dev, seq, hh, sigs), rel)
            res["ReceiverNaive"][name] = {"reverted": rev, "expected_revert": should_revert, "pass": rev == should_revert, "reason": why}
        # wrong_domain for naive: the same signatures are accepted on another instance (different chain/contract)
        naive2 = deploy(tb.wb, MNEMONIC_KEYS[0], "ReceiverNaive", [Account.from_key(x).address for x in tb.att_keys], 3)
        rev, why = expect_revert(naive2.functions.accept(n, dev, seq, h, naive_wrongdom), rel)
        res["ReceiverNaive"]["wrong_domain"] = {"reverted": rev, "expected_revert": True, "pass": rev, "reason": why}
        # replay: izvrsiti ispravnu poruku pa ponoviti
        txh = tb.rel.send(tb.rcv.functions.accept(n, dev, seq, h, good)); tb.wb.eth.wait_for_transaction_receipt(txh)
        rev, why = expect_revert(tb.rcv.functions.accept(n, dev, seq, h, good), rel)
        res["Receiver"]["replay"] = {"reverted": rev, "expected_revert": True, "pass": rev, "reason": why}
        txh = tb.rel.send(naive.functions.accept(n, dev, seq, h, naive_good)); tb.wb.eth.wait_for_transaction_receipt(txh)
        rev, why = expect_revert(naive.functions.accept(n, dev, seq, h, naive_good), rel)
        res["ReceiverNaive"]["replay"] = {"reverted": rev, "expected_revert": True, "pass": rev, "reason": why}
    finally:
        tb.close()
    for c, r in res.items():
        print("E3", c, {k: v["pass"] for k, v in r.items()})
    RESULTS["E3_negative_tests"] = res
    save()


def e4_reorg(trials=10, r=3):
    """E4: source reorganization of depth r; does B accept an orphaned event under policy d?"""
    out = {}
    for d in (0, 1, 2, 3, 4, 6):
        pa, wa = start_anvil(8645, 1001, None, ["--no-mining"])
        pb, wb = start_anvil(8646, 1002, None)
        try:
            wa.provider.make_request("evm_setAutomine", [True])
            gw_key = MNEMONIC_KEYS[1]
            src = deploy(wa, MNEMONIC_KEYS[0], "SourceRegistry", Account.from_key(gw_key).address)
            att = ATT_KEYS[:5]
            rcv = deploy(wb, MNEMONIC_KEYS[0], "Receiver", [Account.from_key(x).address for x in att], 3, 1001, src.address)
            dig = make_digest(1001, src.address, 1002, rcv.address)
            wa.provider.make_request("evm_setAutomine", [False])
            rel = Sender(wb, MNEMONIC_KEYS[2])
            orphans = 0
            for t in range(trials):
                snap = wa.provider.make_request("evm_snapshot", [])["result"]
                gw = Sender(wa, gw_key)
                dev, h = Web3.keccak(b"dev"), Web3.keccak(text=f"{d}-{t}")
                txh = gw.send(src.functions.submit(dev, t, h), gas=120_000)
                wa.provider.make_request("evm_mine", [])
                rc = wa.eth.get_transaction_receipt(txh)
                nonce = src.events.Recorded().process_receipt(rc)[0].args.nonce
                incl = rc.blockNumber
                signed = False
                for conf in range(0, r):  # attestors observe the chain head with 0..r-1 confirmations
                    if wa.eth.block_number - incl >= d and not signed:
                        sigs = sorted_sigs(dig(nonce, dev, t, h), att[:3])
                        x = rel.send(rcv.functions.accept(nonce, dev, t, h, sigs)); wb.eth.wait_for_transaction_receipt(x)
                        signed = True
                    wa.provider.make_request("evm_mine", [])
                # reorganization: revert to the state before the event (the event disappears from A)
                wa.provider.make_request("evm_revert", [snap])
                still = src.events.Recorded().get_logs(from_block=0, argument_filters={"nonce": nonce})
                still = [l for l in still if l.args.dataHash == h]
                accepted_b = rcv.functions.consumed(nonce).call() and signed
                if accepted_b and not still:
                    orphans += 1
                # the next attempt must use a new nonce on B -> advance the source
                if signed:
                    wa.provider.make_request("evm_setAutomine", [True])
                    txx = Sender(wa, gw_key).send(src.functions.submit(dev, 10_000 + t, h), gas=120_000)
                    wa.eth.wait_for_transaction_receipt(txx, poll_latency=0.02)
                    wa.provider.make_request("evm_setAutomine", [False])
            out[str(d)] = {"trials": trials, "orphan_accepts": orphans, "reorg_depth": r}
            print("E4 d=", d, out[str(d)])
        finally:
            pa.terminate(); pb.terminate(); pa.wait(); pb.wait()
    RESULTS["E4_reorg"] = out
    save()


def e5_liveness(n=30, rate=2.0, d=1):
    """E5: n=5, k=3; 0..3 attestors offline -> delivery and latency (C7)."""
    out = {}
    for off in (0, 1, 2, 3):
        tb = Testbed()
        try:
            online = tb.att_keys[off:]
            evs = tb.run_pipeline(n, rate, d, online=online, timeout=20)
            r = decompose(evs)
            out[str(off)] = {"offline": off, "delivered": r["delivered"], "offered": r["offered"], "L_safe": r["L_safe"]}
        finally:
            tb.close()
        print("E5 offline=", off, out[str(off)]["delivered"], "/", n)
    RESULTS["E5_liveness"] = out
    save()


def e6_load(d=2, dur=20):
    """E6: offered load -> accepted events/s and p95 safe latency."""
    out = {}
    for rate in (2, 5, 10, 20):
        tb = Testbed()
        try:
            n = int(rate * dur)
            t0 = time.perf_counter()
            evs = tb.run_pipeline(n, rate, d, timeout=60)
            r = decompose(evs)
            ok = [e for e in evs if e.t5]
            span = (max(e.t5 for e in ok) - min(e.t0 for e in evs)) if ok else float("nan")
            out[str(rate)] = {"offered_ev_s": rate, "n": n, "delivered": len(ok), "accepted_ev_s": len(ok) / span, "L_safe": r["L_safe"]}
        finally:
            tb.close()
        print("E6 rate=", rate, round(out[str(rate)]["accepted_ev_s"], 2), round(out[str(rate)]["L_safe"]["p95"], 3))
    RESULTS["E6_load"] = out
    save()


def e7_gateway(reps=3000):
    """E7: cryptography cost at the gateway (Ed25519 verification) and attestor (secp256k1 signing)."""
    sk = nacl.signing.SigningKey(hashlib.sha256(b"dev").digest()); vk = sk.verify_key
    msgs = [sk.sign(json.dumps({"seq": i, "t": 21.5}).encode()) for i in range(reps)]
    t = time.perf_counter()
    for m in msgs: vk.verify(m)
    ver = (time.perf_counter() - t) / reps
    key = ATT_KEYS[0]; dg = Web3.keccak(b"x")
    t = time.perf_counter()
    for i in range(reps // 3): Account.unsafe_sign_hash(dg, key)
    sig = (time.perf_counter() - t) / (reps // 3)
    RESULTS["E7_crypto_cost"] = {"ed25519_verify_us": ver * 1e6, "secp256k1_sign_us": sig * 1e6, "reps": reps,
                                 "note": "one container core (x86-64), not a resource-constrained device"}
    print("E7", RESULTS["E7_crypto_cost"])
    save()


if __name__ == "__main__":
    which = sys.argv[1:] or ["e3", "e2", "e7", "e4", "e1", "e5", "e6"]
    for w in which:
        globals()[{"e1": "e1_latency", "e2": "e2_gas", "e3": "e3_negative", "e4": "e4_reorg", "e5": "e5_liveness", "e6": "e6_load", "e7": "e7_gateway"}[w]]()
