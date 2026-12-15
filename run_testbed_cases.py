"""HAEF applied to testbed configurations (S2a irreversible action, S2b reversible)."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from haef.engine import evaluate
R = json.load(open(os.path.join(os.path.dirname(__file__), "testbed", "results_testbed.json")))
neg = R["E3_negative_tests"]
def passed(contract):
    m = {"forged_signature": "forged_signature", "wrong_domain": "wrong_domain", "replay": "replay",
         "invalid_proof_mutated_payload": "invalid_proof", "duplicate_signer": "duplicate_signer", "below_threshold": "below_threshold"}
    ok = [m[k] for k, v in neg[contract].items() if k in m and v["pass"]]
    bad = [m[k] for k, v in neg[contract].items() if k in m and not v["pass"]]
    return ok, bad
A = {"id": "A_private_evm", "finality": {"type": "probabilistic", "reorg_bound_blocks": 2}}
B = {"id": "B_public_evm", "finality": {"type": "probabilistic", "reorg_bound_blocks": None}}
S2a = {"id": "S2a", "irreversible_action": True, "requires_device_provenance": True, "min_independent_orgs": 3,
       "forbidden_fields": ["device_id", "raw_reading", "location"],
       "required_negative_tests": ["invalid_proof", "forged_signature", "wrong_domain", "replay", "duplicate_signer", "below_threshold"],
       "required_semantic_tests": ["replay", "payload_binding"]}
S2b = dict(S2a, id="S2b", irreversible_action=False)
def M(d, receiver="Receiver", orgs=("O1", "O2", "O3", "O4", "O5")):
    ok, bad = passed(receiver)
    return {"route": {"src": "A", "dst": "B", "status": "implemented"},
            "verification": {"type": "committee", "threshold": 3, "operators": [{"org": o, "keys": 1} for o in orgs],
                              "negative_tests_passed": ok, "negative_tests_failed": bad},
            "finality_policy": {"confirmations": d},
            "upgrade": {"verifier_upgradable": False, "privileged_reachable_via_message": False},
            "codec": {"negative_tests_passed": ["replay", "payload_binding"] if not bad else ["replay"]},
            "gateway": {"verifies_device_signatures": True, "device_registry_evidence": "Ed25519 device key in the gateway device registry"},
            "privacy": {"published_fields": ["device_id_hash", "seq", "data_hash"]}}
e1 = R["E1_latency_vs_confirmations"]["by_d"]
rows = []
variants = [(f"M_d{d}", M(d)) for d in (0, 1, 2, 3, 6)] + [("M_d3_one_org", M(3, orgs=("O1",) * 5)), ("M_d3_naive_receiver", M(3, receiver="ReceiverNaive"))]
for S in (S2a, S2b):
    for name, m in variants:
        case = {"id": f"{S['id']}:{name}", "A": A, "B": B, "M": m, "S": S}
        d = m["finality_policy"]["confirmations"]
        if str(d) in e1:
            case["measurements"] = {"C5_L_safe_p50_s": e1[str(d)]["L_safe"]["p50"], "C5_L_safe_p95_s": e1[str(d)]["L_safe"]["p95"],
                                    "C10_gas_accept": e1[str(d)]["gas_b_mean"]}
        res = evaluate(case)
        rows.append({"case": case["id"], "F": res.status, "conds": res.conditions, "Q": res.criteria,
                     "why": [f.reason for f in res.findings if f.value != "T"]})
        print(f"{case['id']:28s} {res.status:13s} {res.conditions} {res.criteria}")
json.dump(rows, open(os.path.join(os.path.dirname(__file__), "results_testbed_haef.json"), "w"), indent=1, ensure_ascii=False)
