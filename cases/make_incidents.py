"""Encoding eight real cross-chain bridge incidents as HAEF cases.

Each case has two views:
  pre  -- only information publicly available BEFORE the incident
          (unknown = null, interpreted by HAEF as "?");
  post -- supplemented with facts established after the incident (post-mortem).
The root_cause_condition field is the authors' mapping of the cause to an HAEF condition
(validity threat: the encoding was performed by one author; see the paper, section 6.x).
"""
import copy, json, os

ETH = {"id": "ethereum", "finality": {"type": "probabilistic", "reorg_bound_blocks": None}}
S_BRIDGE = {
    "id": "S_bridge_irreversible",
    "irreversible_action": True,          # minting/unlocking assets is irreversible
    "min_independent_orgs": 3,            # compromise of fewer than 3 independent orgs must not suffice
    "min_independent_orgs_upgrade": 2,
    "min_timelock_hours": 24,
    "forbidden_fields": [],
}

def op(org, keys=1):
    return {"org": org, "keys": keys}

INCIDENTS = [
 {
  "id": "ronin_2022", "name": "Ronin bridge", "date": "2022-03-23", "loss_usd_m": 624,
  "root_cause": "compromised 5/9 validator keys: 4 Sky Mavis + 1 Axie DAO (unrevoked authorization from Nov. 2021)",
  "root_cause_condition": "G2",
  "sources": ["Ronin postmortem (roninchain.com, 2022)", "Zhang et al. SoK 2023 (arXiv:2312.12573)"],
  "A": {"id": "ronin", "finality": {"type": "deterministic"}}, "B": ETH,
  "M": {"route": {"src": "ronin", "dst": "ethereum", "status": "implemented"},
        "verification": {"type": "multisig", "threshold": 5,
                          "operators": [op("SkyMavis", 4), op("AxieDAO"), op(None), op(None), op(None), op(None)],
                          "negative_tests_passed": None},
        "finality_policy": {"waits_for_finality": True},
        "upgrade": None, "codec": None},
  "post": {"M.verification.operators": [op("SkyMavis", 4), op("AxieDAO"), op("V6"), op("V7"), op("V8"), op("V9")]},
  "pre_known": {"M.verification.operators": "4 Sky Mavis nodes + Axie DAO publicly listed in the validator set"},
  "baseline_view": {"declared_support": True, "declared_signers": 9},
 },
 {
  "id": "harmony_2022", "name": "Harmony Horizon bridge", "date": "2022-06-23", "loss_usd_m": 100,
  "root_cause": "2 of 5 multisig wallet keys compromised (2/5 threshold)",
  "root_cause_condition": "G2",
  "sources": ["The Block, 24.06.2022", "Harmony incident summary (2022)"],
  "A": {"id": "harmony", "finality": {"type": "deterministic"}}, "B": ETH,
  "M": {"route": {"src": "harmony", "dst": "ethereum", "status": "implemented"},
        "verification": {"type": "multisig", "threshold": 2,
                          "operators": [op("Harmony", 5)], "negative_tests_passed": None},
        "finality_policy": {"waits_for_finality": True}, "upgrade": None, "codec": None},
  "post": {},
  "pre_known": {"M.verification.operators": "2/5 threshold visible in the wallet contract; all signers from the same team"},
  "baseline_view": {"declared_support": True, "declared_signers": 5},
 },
 {
  "id": "multichain_2023", "name": "Multichain (MPC)", "date": "2023-07-07", "loss_usd_m": 126,
  "root_cause": "MPC nodes on one person's personal cloud server; control over all keys",
  "root_cause_condition": "G2",
  "sources": ["Blockworks, 14.07.2023", "Zhang et al. SoK 2023"],
  "A": {"id": "various", "finality": {"type": "probabilistic", "reorg_bound_blocks": None}}, "B": ETH,
  "M": {"route": {"src": "various", "dst": "various", "status": "implemented"},
        "verification": {"type": "mpc", "threshold": None, "operators": None, "negative_tests_passed": None},
        "finality_policy": {"confirmations": None}, "upgrade": None, "codec": None},
  "post": {"M.verification.threshold": 1, "M.verification.operators": [op("CEO_cloud", 1)]},
  "pre_known": {},
  "baseline_view": {"declared_support": True, "declared_signers": None, "declared_decentralized": True},
 },
 {
  "id": "wormhole_2022", "name": "Wormhole (Solana)", "date": "2022-02-02", "loss_usd_m": 320,
  "root_cause": "verify_signatures did not check that the supplied account was the real sysvar (deprecated load_instruction_at)",
  "root_cause_condition": "G2",
  "sources": ["Kudelski Security, 06.02.2022", "Lee et al. SoK 2022 (arXiv:2210.16209)"],
  "A": ETH, "B": {"id": "solana", "finality": {"type": "probabilistic", "reorg_bound_blocks": None}},
  "M": {"route": {"src": "ethereum", "dst": "solana", "status": "implemented"},
        "verification": {"type": "committee", "threshold": 13,
                          "operators": [op(f"guardian{i}") for i in range(19)],
                          "negative_tests_passed": None, "deprecated_dependency": True},
        "finality_policy": {"confirmations": None}, "upgrade": None, "codec": None},
  "post": {"M.verification.negative_tests_failed": ["forged_signature"]},
  "pre_known": {"M.verification.deprecated_dependency": "Solana marked load_instruction_at as deprecated (Oct. 2021); patch in a public repository before the attack"},
  "baseline_view": {"declared_support": True, "declared_signers": 19},
 },
 {
  "id": "nomad_2022", "name": "Nomad", "date": "2022-08-01", "loss_usd_m": 190,
  "root_cause": "June 21, 2022 upgrade: initialization with root 0x00 made unproven messages acceptable",
  "root_cause_condition": "G2",
  "sources": ["Nomad root cause analysis (05.08.2022)", "Zhang et al. SoK 2023"],
  "A": ETH, "B": {"id": "moonbeam", "finality": {"type": "deterministic"}},
  "M": {"route": {"src": "moonbeam", "dst": "ethereum", "status": "implemented"},
        "verification": {"type": "optimistic", "negative_tests_passed": None},
        "finality_policy": {"confirmations": None},
        "upgrade": {"verifier_upgradable": True, "admins": None, "threshold": None, "timelock_hours": None,
                     "verifier_changed_since_last_eval": True, "post_upgrade_retest": None},
        "codec": None},
  "post": {"M.verification.negative_tests_failed": ["invalid_proof"], "M.upgrade.post_upgrade_retest": False},
  "pre_known": {"M.upgrade.verifier_changed_since_last_eval": "Replica contract upgrade publicly performed on June 21, 2022"},
  "baseline_view": {"declared_support": True},
 },
 {
  "id": "bnb_tokenhub_2022", "name": "BNB Token Hub (IAVL)", "date": "2022-10-06", "loss_usd_m": 566,
  "root_cause": "IAVL range-proof verification did not reject nodes with a right child -> forged proof",
  "root_cause_condition": "G2",
  "sources": ["Halborn, okt. 2022", "Zhang et al. SoK 2023"],
  "A": {"id": "bnb_beacon", "finality": {"type": "deterministic"}},
  "B": {"id": "bsc", "finality": {"type": "probabilistic", "reorg_bound_blocks": None}},
  "M": {"route": {"src": "bnb_beacon", "dst": "bsc", "status": "implemented"},
        "verification": {"type": "light_client", "client_supports_source_consensus": True,
                          "negative_tests_passed": None},
        "finality_policy": {"waits_for_finality": True}, "upgrade": None, "codec": None},
  "post": {"M.verification.negative_tests_failed": ["invalid_proof"]},
  "pre_known": {},
  "baseline_view": {"declared_support": True},
 },
 {
  "id": "polynetwork_2021", "name": "Poly Network", "date": "2021-08-10", "loss_usd_m": 611,
  "root_cause": "EthCrossChainManager could use an arbitrary message to trigger keeper-key changes",
  "root_cause_condition": "G6",
  "sources": ["Lee et al. SoK 2022", "Zhang et al. SoK 2023"],
  "A": {"id": "ontology", "finality": {"type": "deterministic"}}, "B": ETH,
  "M": {"route": {"src": "ontology", "dst": "ethereum", "status": "implemented"},
        "verification": {"type": "committee", "threshold": None, "operators": None, "negative_tests_passed": None},
        "finality_policy": {"waits_for_finality": True},
        "upgrade": {"verifier_upgradable": True, "admins": None, "threshold": None, "timelock_hours": None,
                     "privileged_reachable_via_message": None},
        "codec": None},
  "post": {"M.upgrade.privileged_reachable_via_message": True},
  "pre_known": {},
  "baseline_view": {"declared_support": True, "declared_decentralized": True},
 },
 {
  "id": "qubit_2022", "name": "Qubit QBridge", "date": "2022-01-27", "loss_usd_m": 80,
  "root_cause": "deposit with a zero token address emitted an event without an actual asset transfer",
  "root_cause_condition": "G5",
  "sources": ["Zhang et al. SoK 2023"],
  "A": ETH, "B": {"id": "bsc", "finality": {"type": "probabilistic", "reorg_bound_blocks": None}},
  "M": {"route": {"src": "ethereum", "dst": "bsc", "status": "implemented"},
        "verification": {"type": "committee", "threshold": None, "operators": None, "negative_tests_passed": None},
        "finality_policy": {"confirmations": None}, "upgrade": None,
        "codec": {"negative_tests_passed": None}},
  "post": {"M.codec.known_mismatch": True},
  "pre_known": {},
  "baseline_view": {"declared_support": True},
 },
]


def set_path(d, path, value):
    keys = path.split(".")
    cur = d
    for k in keys[:-1]:
        if not isinstance(cur.get(k), dict):
            cur[k] = {}
        cur = cur[k]
    cur[keys[-1]] = value


def build(inc, view):
    case = {k: copy.deepcopy(inc[k]) for k in ("id", "A", "B", "M", "baseline_view")}
    case["S"] = copy.deepcopy(S_BRIDGE)
    case["id"] = f"{inc['id']}:{view}"
    if view == "post":
        top = {"A": case["A"], "B": case["B"], "M": case["M"]}
        for path, val in inc["post"].items():
            head, rest = path.split(".", 1)
            set_path(top[head], rest, val)
    return case


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "incidents")
    os.makedirs(out, exist_ok=True)
    meta = []
    for inc in INCIDENTS:
        for view in ("pre", "post"):
            json.dump(build(inc, view), open(os.path.join(out, f"{inc['id']}_{view}.json"), "w"), indent=1, ensure_ascii=False)
        meta.append({k: inc[k] for k in ("id", "name", "date", "loss_usd_m", "root_cause", "root_cause_condition", "sources", "pre_known")})
    json.dump(meta, open(os.path.join(out, "_meta.json"), "w"), indent=1, ensure_ascii=False)
    print("ok", len(INCIDENTS))
