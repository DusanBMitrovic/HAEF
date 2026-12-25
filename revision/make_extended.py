"""Extended retrospective cases: temporal hold-out incidents and a control group.

The rule catalogue v1.0 (haef/engine.py) and the scenario S_bridge are NOT modified.
Hold-out: bridge incidents after Multichain (July 2023) with a reported loss >= USD 10 million that are
listed in the incident catalogue of Ahmadvand et al. (arXiv:2611.12252). Garden Finance (Oct 2025) is
excluded because the public reports place the breach in the solver layer, not in a message-verification route.
Control group: six deployed routes without an entry for the route itself in that catalogue.
Every value that could not be tied to a public source is None (HAEF reads it as "?").
"""
import copy, json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); sys.path.insert(0, os.path.join(os.path.dirname(H), "cases"))
from make_incidents import S_BRIDGE, ETH, op, build
DET = lambda n: {"id": n, "finality": {"type": "deterministic"}}
def M(vtype, k=None, ops=None, tests=None, waits=None, upgrade=None, codec=None, **v):
    ver = {"type": vtype, "threshold": k, "operators": ops, "negative_tests_passed": tests}; ver.update(v)
    return {"route": {"status": "implemented"}, "verification": ver, "finality_policy": {"waits_for_finality": waits, "confirmations": None}, "upgrade": upgrade, "codec": codec}
UP = lambda **k: dict({"verifier_upgradable": True, "admins": None, "threshold": None, "timelock_hours": None}, **k)
AX = "arXiv:2611.12252"
HOLDOUT = [
 dict(id="mixin_2023", name="Mixin Network", date="2023-09-23", loss=200, root="G2", A=DET("mixin"), B=ETH, M=M("mpc"),
  post={"M.verification.threshold": 1, "M.verification.operators": [op("one_operator")]}, base={"declared_decentralized": True},
  cause="Keys of the network were reachable through one cloud database", src=["Halborn 2023", AX],
  pre="Public material described 35 mainnet nodes; custody of the keys was not disclosed"),
 dict(id="heco_2023", name="HECO Bridge", date="2023-11-22", loss=87, root="G2", A=DET("heco"), B=ETH, M=M("multisig", 1, [op("Huobi_operator")]), post={}, base={},
  cause="Withdrawal function callable by one operator account; its key was compromised", src=["CertiK 2023"],
  pre="The single operator role is visible in the bridge contract"),
 dict(id="orbit_2023", name="Orbit Bridge", date="2023-12-31", loss=82, root="G2", A=DET("orbit"), B=ETH, M=M("multisig", 7, [op(None) for _ in range(10)]), post={}, base={"declared_signers": 10},
  cause="Seven of ten signer keys were used by the attacker; how they were obtained is not confirmed", src=["Blockworks 2024", "Halborn 2024"],
  pre="7-of-10 threshold visible; organisations behind the signers not public"),
 dict(id="holograph_2024", name="Holograph", date="2024-06-13", loss=14, root="G6", A=DET("mantle"), B=ETH, M=M("committee", upgrade=UP()), base={"declared_decentralized": True},
  post={"M.upgrade.admins": [op("former_contractor")], "M.upgrade.threshold": 1, "M.upgrade.timelock_hours": 0},
  cause="A former contractor kept admin access and upgraded a contract that could inject bridge jobs", src=["Holograph post-mortem 2024", "Halborn 2024"], pre="Admin topology not documented"),
 dict(id="ronin_2024", name="Ronin Bridge V2", date="2024-08-06", loss=12, root="G2", A=DET("ronin"), B=ETH,
  M=M("multisig", upgrade=UP(verifier_changed_since_last_eval=True)), base={"declared_decentralized": True},
  post={"M.verification.negative_tests_failed": ["forged_signature"], "M.upgrade.post_upgrade_retest": False},
  cause="Upgrade left the minimum vote weight uninitialised (zero)", src=["Verichains 2024", "Halborn 2024"], pre="Upgrade transaction of 6 August 2024 is public"),
 dict(id="kelp_2026", name="KelpDAO rsETH route", date="2026-04-18", loss=292, root="G2", A=DET("unichain"), B=ETH, M=M("committee", 1, [op("LayerZero_Labs_DVN")]), post={}, base={"declared_decentralized": True},
  cause="Route accepted messages attested by one DVN; its infrastructure was compromised", src=["LayerZero statement 2026", "Blockaid 2026", AX], pre="1-of-1 DVN configuration readable on-chain"),
 dict(id="thorchain_2026", name="THORChain", date="2026-05-15", loss=11, root="G2", A=DET("thorchain"), B=ETH, M=M("mpc", deprecated_dependency=True), base={"declared_decentralized": True},
  post={"M.verification.negative_tests_failed": ["invalid_proof"]},
  cause="Threshold-signature library accepted malformed key material, so one node rebuilt the vault key", src=["THORChain report 2026", "QuillAudits 2026"], pre="Weakness class in this signature library published in 2023"),
 dict(id="verus_2026", name="Verus-Ethereum Bridge", date="2026-05-18", loss=12, root="G5", A=DET("verus"), B=ETH, M=M("committee", 8, [op(None) for _ in range(15)], codec={"negative_tests_passed": None}), base={"declared_signers": 15},
  post={"M.codec.known_mismatch": True}, cause="Receiver did not compare source amount and payout amount", src=["Merkle Science 2026", "Blockaid 2026"], pre="8-of-15 notary threshold; no published semantic tests found"),
 dict(id="afx_2026", name="AFX Trade bridge", date="2026-07-22", loss=24, root="G2", A=DET("afx"), B=DET("arbitrum"), M=M("multisig", 5, [op(None) for _ in range(7)]), base={"declared_signers": 7},
  post={"M.verification.operators": [op("AFX_operator", 7)]}, cause="Five of seven validator keys, held by one operator, were compromised", src=["ETH Daily 2026", AX], pre="5-of-7 quorum visible; holders of the keys not public"),
]
def poly_ops():
    top = [421533126, 355128740, 260114767, 225211653, 215228619, 207780686, 191072868, 174108004, 167683386, 156809382]
    tot, n = 3614655022, 104; rest = (tot - sum(top)) // (n - 10)
    return [op(f"entity{i}", s) for i, s in enumerate(top)] + [op(None, rest) for _ in range(n - 10)], tot * 2 // 3 + 1
PO, PK = poly_ops()
L2B = "L2BEAT discovery data, commit 9edc2b0"
CONTROL = [
 dict(id="ibc", name="IBC Cosmos Hub-Osmosis", A=DET("cosmoshub"), B=DET("osmosis"), base={},
  M=M("light_client", tests=["invalid_proof", "wrong_domain", "replay"], waits=True, upgrade=UP(), codec={"negative_tests_passed": ["replay"]}, client_supports_source_consensus=True), src=["ibc-go f4282c1 test suite"]),
 dict(id="ccip", name="CCIP 2.0 (Ethereum)", A=ETH, B=ETH, base={"declared_decentralized": True},
  M=M("committee", 9, [op(None) for _ in range(16)], tests=["invalid_proof", "forged_signature", "wrong_domain", "replay"], upgrade=UP(admins=[op(None) for _ in range(39)], threshold=4, timelock_hours=3), codec={"negative_tests_passed": ["replay", "schema_version"]}), src=[L2B, "chainlink-ccip 1373a14 test suite"]),
 dict(id="axelar", name="Axelar gateway (Ethereum)", A=DET("axelar"), B=ETH, base={"declared_decentralized": True},
  M=M("committee", tests=["invalid_proof", "forged_signature", "wrong_domain", "replay"], upgrade=UP(timelock_hours=72), codec={"negative_tests_passed": ["replay"]}), src=[L2B, "axelar-cgp-solidity a4367a0 test suite"]),
 dict(id="gnosis", name="Gnosis AMB", A=DET("gnosis"), B=ETH, base={"declared_signers": 7},
  M=M("multisig", 4, [op(None) for _ in range(7)], tests=["wrong_domain", "replay"], upgrade=UP(admins=[op(None) for _ in range(15)], threshold=8, timelock_hours=0), codec={"negative_tests_passed": ["replay", "schema_version"]}), src=[L2B, "tokenbridge-contracts 908a481 test suite"]),
 dict(id="polygon", name="Polygon PoS bridge", A=DET("polygon"), B=ETH, base={"declared_signers": 104},
  M=M("committee", PK, PO, upgrade=UP(admins=[op(None) for _ in range(9)], threshold=5, timelock_hours=0)), src=[L2B]),
 dict(id="arbitrum", name="Arbitrum One canonical bridge", A=DET("arbitrum"), B=ETH, base={},
  M=M("optimistic", waits=True, upgrade=UP(admins=[op(f"org{i}", 3) for i in range(4)], threshold=9, timelock_hours=0)), src=[L2B, "Arbitrum DAO Constitution, at most 3 council members per organisation"]),
]
def case(x, view):
    if view == "post":
        inc = {**x, "baseline_view": x["base"]}; return build(inc, "post")
    return {"id": f"{x['id']}:{view}", "A": copy.deepcopy(x["A"]), "B": copy.deepcopy(x["B"]), "M": copy.deepcopy(x["M"]), "S": copy.deepcopy(S_BRIDGE), "baseline_view": dict({"declared_support": True}, **x["base"])}
if __name__ == "__main__":
    json.dump({"holdout": HOLDOUT, "control": CONTROL}, open(os.path.join(H, "extended_cases.json"), "w"), indent=1); print(len(HOLDOUT), len(CONTROL))
