"""E8: safe latency with attestors as separate OS processes, Poisson arrivals and injected network delay; process kills."""
import hashlib, http.server, json, os, random, subprocess, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(H), "testbed"))
from tb import *; import nacl.signing
OUT = os.path.join(H, "results_distributed.json"); RES = json.load(open(OUT)) if os.path.exists(OUT) else {}
WAN = [20, 60, 100, 150, 220]  # median RTT per attestor in ms
def run(name, d, rtts, n, rate, seed, kill=(), port=9545):
    pa, wa = start_anvil(port, 1001, 1); pb, wb = start_anvil(port + 1, 1002, 1.3)
    keys = ["0x" + hashlib.sha256(f"attestor-{i}".encode()).hexdigest() for i in range(5)]; addr = [Account.from_key(k).address for k in keys]
    src = deploy(wa, MNEMONIC_KEYS[0], "SourceRegistry", Account.from_key(MNEMONIC_KEYS[1]).address)
    rcv = deploy(wb, MNEMONIC_KEYS[0], "Receiver", addr, 3, 1001, src.address)
    gw, rel = Sender(wa, MNEMONIC_KEYS[1]), Sender(wb, MNEMONIC_KEYS[2]); t0 = {}; t2 = {}; t3 = {}; t5 = {}; sigs = {}; lock = threading.Lock(); sent = {}
    import queue; q = queue.Queue()
    class RH(http.server.BaseHTTPRequestHandler):
        def do_POST(s):
            m = json.loads(s.rfile.read(int(s.headers["Content-Length"]))); s.send_response(200); s.end_headers()
            with lock:
                for nonce, dev, seq, h, sig, _ in m["b"]:
                    if nonce in sent: continue
                    L = sigs.setdefault(nonce, {}); L[m["i"]] = bytes.fromhex(sig[2:]); t2.setdefault(nonce, m["seen"])
                    if len(L) >= 3: sent[nonce] = 1; t3[nonce] = time.time(); q.put((nonce, bytes.fromhex(dev[2:]), seq, bytes.fromhex(h[2:]), dict(L)))
        def log_message(s, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port + 2), RH); threading.Thread(target=srv.serve_forever, daemon=True).start()
    stop = threading.Event()
    def relayer():
        while not stop.is_set():
            try: nonce, dev, seq, h, L = q.get(timeout=.2)
            except queue.Empty: continue
            ss = [s for _, s in sorted((int(addr[i], 16), s) for i, s in L.items())]
            rel.send(rcv.functions.accept(nonce, dev, seq, h, ss), gas=300_000)
    def watch():
        last = 0
        while not stop.is_set():
            hd = wb.eth.block_number
            if hd > last:
                now = time.time()
                for l in rcv.events.Accepted().get_logs(from_block=last + 1, to_block=hd): t5[l.args.nonce] = now
                last = hd
            time.sleep(.02)
    for f in (relayer, watch): threading.Thread(target=f, daemon=True).start()
    procs = [subprocess.Popen([sys.executable, os.path.join(H, "attestor_proc.py"), str(i), str(d), str(rtts[i]), str(seed), src.address, rcv.address, str(port), str(port + 2)]) for i in range(5)]
    time.sleep(2.5); rng = random.Random(seed); sk = nacl.signing.SigningKey(hashlib.sha256(b"device-1").digest()); start = nxt = time.time(); killed_at = None
    for i in range(n):
        nxt += rng.expovariate(rate); time.sleep(max(0, nxt - time.time()))
        rd = json.dumps({"dev": "device-1", "seq": i, "temp_c": 21.5}).encode(); t0[i + 1] = time.time(); sk.verify_key.verify(sk.sign(rd))
        gw.send(src.functions.submit(Web3.keccak(b"device-1"), i, Web3.keccak(rd)), gas=120_000)
        if kill and i == n // 2:
            for j in kill: procs[j].kill()
            killed_at = i + 1
    end = time.time() + d + 15
    while time.time() < end and len(t5) < n: time.sleep(.1)
    head = wa.eth.block_number; t1 = {}
    stop.set(); time.sleep(.3)
    for p in procs: p.kill()
    srv.shutdown()
    for p in (pa, pb): p.terminate(); p.wait()
    ok = [k for k in t0 if k in t5]
    r = dict(d=d, rtt_ms=rtts, n=n, rate=rate, seed=seed, delivered=len(ok), killed=list(kill), killed_at=killed_at, L_safe=summarize([t5[k] - t0[k] for k in ok]), quorum_t3_t2=summarize([t3[k] - t2[k] for k in ok]), dst_t5_t3=summarize([t5[k] - t3[k] for k in ok]))
    if kill: r["delivered_before_kill"] = sum(k <= killed_at for k in ok); r["delivered_after_kill"] = sum(k > killed_at for k in ok)
    rr = random.Random(1); xs = [t5[k] - t0[k] for k in ok]
    if len(xs) > 50:
        for p in (50, 95, 99):
            bs = sorted(pct([xs[rr.randrange(len(xs))] for _ in xs], p) for _ in range(500)); r[f"ci95_p{p}"] = [bs[12], bs[487]]
    RES[name] = r; json.dump(RES, open(OUT, "w"), indent=1)
    print(name, r["delivered"], "/", n, {k: round(r["L_safe"][k], 3) for k in ("p50", "p95", "p99")}, "quorum", round(r["quorum_t3_t2"]["p50"], 3), r.get("ci95_p50"), r.get("ci95_p99"), {k: r[k] for k in r if "kill" in k}, flush=True)
if __name__ == "__main__":
    if sys.argv[1:] == ["quick"]: run("quick", 1, WAN, 60, 8, 1); RES.pop("quick"); json.dump(RES, open(OUT, "w")); sys.exit()
    for d in (0, 1, 3, 6):
        run(f"local_d{d}", d, [0] * 5, 1000, 8, 10 + d); run(f"wan_d{d}", d, WAN, 1000, 8, 20 + d)
    run("kill2_d3", 3, WAN, 400, 8, 31, kill=(0, 1)); run("kill3_d3", 3, WAN, 400, 8, 32, kill=(0, 1, 2))
