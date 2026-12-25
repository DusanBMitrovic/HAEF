"""E9: random reorganisations with a competing branch (anvil_reorg) and a bound estimated from a separate calibration sample.

While an event waits, every new block triggers a reorganisation with probability P_REORG; its depth is geometric.
The attestors do not know the depth law. The bound b_hat is the smallest b for which the one-sided 95 % Clopper-Pearson
upper limit of P(depth > b), computed on CAL calibration depths, is at most EPS.
"""
import json, os, random, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), "testbed"))
from tb import *; from experiments import make_digest, sorted_sigs, ATT_KEYS
from scipy.stats import beta
P_REORG, HORIZON, CAL, EPS, TRIALS = 0.15, 20, 500, 0.01, 400
def depth(rng, q):
    r = 1
    while rng.random() < q: r += 1
    return min(r, 30)
def cp_up(k, n, a=.05): return 1.0 if k == n else float(beta.ppf(1 - a, k + 1, n - k))
def cp(k, n): return [0.0 if k == 0 else float(beta.ppf(.025, k, n - k + 1)), 1.0 if k == n else float(beta.ppf(.975, k + 1, n - k))]
def main():
    cal_rng = random.Random(7); cal = [depth(cal_rng, .5) for _ in range(CAL)]
    b_hat = next(b for b in range(0, 40) if cp_up(sum(x > b for x in cal), CAL) <= EPS)
    res = {"P_REORG": P_REORG, "HORIZON": HORIZON, "CAL": CAL, "EPS": EPS, "TRIALS": TRIALS, "b_hat": b_hat, "cal_max": max(cal), "exceed": {b: sum(x > b for x in cal) for b in range(12)}, "runs": {}}
    print("b_hat", b_hat, "max", max(cal), flush=True)
    pa, wa = start_anvil(8745, 1001, None, ["--max-persisted-states", "0"]); pb, wb = start_anvil(8746, 1002, None); rq = lambda w, m, p=[]: w.provider.make_request(m, p)
    try:
        src = deploy(wa, MNEMONIC_KEYS[0], "SourceRegistry", Account.from_key(MNEMONIC_KEYS[1]).address); att = ATT_KEYS[:5]
        rcv = deploy(wb, MNEMONIC_KEYS[0], "Receiver", [Account.from_key(x).address for x in att], 3, 1001, src.address); dig = make_digest(1001, src.address, 1002, rcv.address)
        rq(wa, "anvil_mine", ["0x28"]); rq(wa, "evm_setAutomine", [False]); rel = Sender(wb, MNEMONIC_KEYS[2])
        sender = Sender(wa, MNEMONIC_KEYS[1])
        for law, q in (("same", .5), ("shifted", .7)):
            for d in (0, 1, 2, 3, 4, 6, 8, 11):
                rng = random.Random(f"{law}-{d}"); acc = orph = lost = 0; waits = []
                for t in range(TRIALS):
                    rq(wa, "anvil_mine", ["0x1f"])  # separate the trials by more than the maximum reorg depth
                    sender.nonce = wa.eth.get_transaction_count(sender.acct.address)
                    dev, h = Web3.keccak(b"dev"), Web3.keccak(text=f"{law}{d}{t}")
                    tx = sender.send(src.functions.submit(dev, t, h), gas=120_000); rq(wa, "evm_mine"); assert len(wa.eth.get_code(src.address)) > 0; rc = wa.eth.get_transaction_receipt(tx); n = src.events.Recorded().process_receipt(rc)[0].args.nonce; inc = rc.blockNumber
                    signed = False; alive = True
                    for step in range(HORIZON + 1):
                        if alive and not signed and wa.eth.block_number - inc >= d:
                            x = rel.send(rcv.functions.accept(n, dev, t, h, sorted_sigs(dig(n, dev, t, h), att[:3]))); assert wb.eth.wait_for_transaction_receipt(x, poll_latency=.002).status == 1; signed = True
                        if not alive: break
                        rq(wa, "evm_mine")
                        if rng.random() < P_REORG:
                            r = depth(rng, q); e = rq(wa, "anvil_reorg", [r, []]); assert "error" not in e, e
                            logs = src.events.Recorded().get_logs(from_block=inc, to_block="latest"); alive = any(l.args.dataHash == h for l in logs)
                    ok = rcv.functions.consumed(n).call(); acc += ok; orph += ok and not alive; lost += (not ok) and (not alive)
                    if ok and not alive:  # the source counter was rolled back: consume the used number with a filler event
                        sender.nonce = wa.eth.get_transaction_count(sender.acct.address)
                        while src.functions.nonce().call() < n: sender.send(src.functions.submit(dev, 10**6 + t, h), gas=120_000); rq(wa, "evm_mine")
                res["runs"][f"{law}_d{d}"] = dict(law=law, q=q, d=d, trials=TRIALS, accepted=acc, orphan_accepts=orph, removed_before_acceptance=lost, ci95=cp(orph, TRIALS)); print(law, d, acc, orph, lost, [round(v, 4) for v in cp(orph, TRIALS)], flush=True)
                json.dump(res, open(os.path.join(H, "results_reorg.json"), "w"), indent=1)
    finally:
        pa.terminate(); pb.terminate()
main()
