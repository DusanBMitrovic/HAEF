"""HAEF: Heterogeneity-Aware Evaluation Framework -- referentna implementacija.

An evaluation case X = (A, B, M, S, E, t) is loaded from JSON, and the output is
Y(X) = (F, Q, U, T): three-valued feasibility, criterion records,
unknowns, and a traceability trail (which rules and evidence produced the outcome).

Three-valued logic: T (satisfied), F (violated), U (undetermined, "?").
F(X) is infeasible if at least one condition is F; feasible if all are T;
otherwise undetermined (Kleene conjunction).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable

T, F, U = "T", "F", "?"
_ORDER = {F: 0, U: 1, T: 2}


def kleene_and(values):
    """Kleene konjunkcija: F dominira, zatim ?, inace T."""
    vals = list(values)
    if not vals:
        return T
    return min(vals, key=lambda v: _ORDER[v])


def overall_status(conds: dict[str, str]) -> str:
    v = kleene_and(conds.values())
    return {T: "feasible", F: "infeasible", U: "undetermined"}[v]


def get(d: dict, path: str, default=None):
    cur: Any = d
    for p in path.split("."):
        if not isinstance(cur, dict) or p not in cur or cur[p] is None:
            return default
        cur = cur[p]
    return cur


def min_compromise_orgs(operators: list[dict], threshold: int) -> tuple[int | None, bool]:
    """Minimum number of organizations whose compromise yields >= threshold keys.

    operators: [{"org": str|None, "keys": int}]. An operator with an unknown
    organization (None) is treated as a separate organization, which is the
    system-favourable assumption; the resulting value is therefore an upper
    bound on the actual minimum coalition. Returns (c, exact): exact=True if
    all organizations are known. Greedy selection of organizations with the
    most keys is optimal because the threshold is defined over the key count.
    """
    if not operators or threshold is None:
        return None, False
    per_org: dict[str, int] = {}
    exact = True
    for i, op in enumerate(operators):
        org = op.get("org")
        if org is None:
            exact = False
            org = f"__unknown_{i}"
        per_org[org] = per_org.get(org, 0) + int(op.get("keys", 1))
    total = 0
    for i, k in enumerate(sorted(per_org.values(), reverse=True), start=1):
        total += k
        if total >= threshold:
            return i, exact
    return None, exact


@dataclass
class Finding:
    cond: str
    value: str
    reason: str
    rule: str | None = None
    obligation: str | None = None


@dataclass
class Result:
    case_id: str
    status: str
    conditions: dict[str, str]
    findings: list[Finding] = field(default_factory=list)
    activated_rules: list[str] = field(default_factory=list)
    unknowns: list[str] = field(default_factory=list)
    criteria: dict[str, Any] = field(default_factory=dict)

    def to_dict(self):
        return {
            "case_id": self.case_id,
            "F": self.status,
            "conditions": self.conditions,
            "activated_rules": self.activated_rules,
            "U": self.unknowns,
            "Q": self.criteria,
            "T": [f.__dict__ for f in self.findings],
        }


# --------------------------------------------------------------------------
# Dependency rules R: precondition(A, B, M, S) -> evaluation obligation.
# Each rule returns a list of (condition, value, reason, obligation) or [].
# --------------------------------------------------------------------------
Rule = Callable[[dict, dict, dict, dict], list[tuple[str, str, str, str]]]
RULES: dict[str, tuple[str, Rule]] = {}


def rule(rid: str, title: str):
    def deco(fn):
        RULES[rid] = (title, fn)
        return fn
    return deco


@rule("R0", "IoT provenance: scenario requires device provenance")
def r0(A, B, M, S):
    if not get(S, "requires_device_provenance", False):
        return []
    gw = get(M, "gateway", {})
    dev_sig = gw.get("verifies_device_signatures")
    registry = gw.get("device_registry_evidence")
    if dev_sig is False:
        return [("G0", F, "gateway forwards unsigned readings", "device signatures + identity registry")]
    if dev_sig and registry:
        return [("G0", T, "gateway verifies device signatures against the registry", "")]
    return [("G0", U, "no evidence of device attestation at the gateway", "device signatures + identity registry")]


@rule("R1", "H1: forbidden fields in published content")
def r1(A, B, M, S):
    forbidden = set(get(S, "forbidden_fields", []) or [])
    published = get(M, "privacy.published_fields")
    if not forbidden:
        return [("G3", T, "scenario has no forbidden fields", "")]
    if published is None:
        return [("G3", U, "published-fields map is not provided", "field-level disclosure map")]
    leak = forbidden & set(published)
    if leak:
        return [("G3", F, f"forbidden fields are published: {sorted(leak)}", "redaction or adapter attestation (M')")]
    return [("G3", T, "no forbidden fields appear in content", "")]


@rule("R2", "H2/H5: source-state verifier in B")
def r2(A, B, M, S):
    vtype = get(M, "verification.type")
    if vtype is None:
        return [("G2", U, "verification type is not established", "verifier specification and implementation")]
    if vtype == "none":
        return [("G2", F, "destination has no source-event verifier", "")]
    if vtype == "light_client":
        supported = get(M, "verification.client_supports_source_consensus")
        if supported is False:
            return [("G2", F, "client does not support source consensus", "")]
        if supported is None:
            return [("G2", U, "source-consensus compatibility of the client is not proven", "implemented client for pair A->B")]
    return []


@rule("R2b", "H5: minimum coalition for verifier compromise")
def r2b(A, B, M, S):
    vtype = get(M, "verification.type")
    if vtype not in {"multisig", "mpc", "committee", "gateway_attestation"}:
        return []
    need = get(S, "min_independent_orgs", 1)
    ops = get(M, "verification.operators")
    k = get(M, "verification.threshold")
    c, exact = min_compromise_orgs(ops, k) if ops else (None, False)
    if c is None:
        return [("G2", U, "verification operator identities/organizations are not established",
                 "list of operators, keys, and organizations (C2)")]
    if c < need:  # c is an upper bound, so F is reliable even with unknown operators
        return [("G2", F, f"compromising {c} organization(s) is sufficient for threshold {k}; scenario requires >= {need}",
                 "increase threshold or operator independence (M')")]
    if not exact:
        return [("G2", U, f"coalition upper bound = {c}, but some operators are unidentified",
                 "identity evidence for remaining operators (C2)")]
    return [("G2", T, f"minimum coalition = {c} organizations (>= {need})", "")]


@rule("R2c", "C1: verifier negative tests (invalid proofs are rejected)")
def r2c(A, B, M, S):
    required = set(get(S, "required_negative_tests", ["invalid_proof", "forged_signature", "wrong_domain", "replay"]))
    done = set(get(M, "verification.negative_tests_passed", []) or [])
    failed = set(get(M, "verification.negative_tests_failed", []) or [])
    out = []
    if failed:
        return [("G2", F, f"negative test(s) fail: {sorted(failed)} -> invalid proof is accepted", "")]
    if get(M, "verification.deprecated_dependency", False):
        out.append(("G2", U, "verifier depends on an outdated/unsafe API without a verified replacement",
                    "patch application evidence and repeated negative tests"))
    missing = required - done
    if missing:
        out.append(("G2", U, f"missing negative tests: {sorted(missing)}", "run verifier negative tests"))
    else:
        out.append(("G2", T, "all required negative tests pass", ""))
    return out


@rule("R3", "H3: probabilistic source + irreversible destination action")
def r3(A, B, M, S):
    if not get(S, "irreversible_action", False):
        return [("G4", T, "destination action is reversible; stricter requirements shift to C3/C7", "")]
    ftype = get(A, "finality.type")
    if ftype == "deterministic":
        if get(M, "finality_policy.waits_for_finality") is True:
            return [("G4", T, "source has deterministic finality and the route waits for finality", "")]
    bound = get(A, "finality.reorg_bound_blocks")
    conf = get(M, "finality_policy.confirmations")
    if conf is None or (bound is None and ftype != "deterministic"):
        return [("G4", U, "confirmation policy or reorganization bound is not established",
                 "defined finality policy and reorganization model")]
    if ftype == "deterministic" and bound is None:
        bound = 0
    if conf <= bound:
        return [("G4", F, f"route accepts after {conf} confirmations, but reorganizations of up to {bound} blocks are possible",
                 "increase confirmation count or use a finality marker (M')")]
    return [("G4", T, f"{conf} confirmations > reorganization bound {bound}", "")]


@rule("R4", "H4: privileged verifier upgrade")
def r4(A, B, M, S):
    up = get(M, "upgrade")
    if up is None:
        return [("G6", U, "upgrade authority is not documented", "admin-key topology and timelock")]
    if up.get("verifier_upgradable") is False:
        return [("G6", T, "verifier logic is not upgradeable", "")]
    ops, k = up.get("admins"), up.get("threshold")
    c, exact = min_compromise_orgs(ops, k) if ops else (None, False)
    need = get(S, "min_independent_orgs_upgrade", get(S, "min_independent_orgs", 1))
    tl = up.get("timelock_hours")
    min_tl = get(S, "min_timelock_hours", 0)
    if c is None or tl is None or (not exact and c >= need):
        return [("G6", U, "admin coalition or timelock is not established", "key/role policy")]
    if c < need and tl < min_tl:
        return [("G6", F, f"{c} organizations can change the verifier without a delay of >= {min_tl} h",
                 "timelock, higher threshold, or independent admins")]
    return [("G6", T, f"admin coalition {c}, timelock {tl} h", "")]


@rule("R4b", "H4/H5: critical functions reachable through a cross-chain message")
def r4b(A, B, M, S):
    v = get(M, "upgrade.privileged_reachable_via_message")
    if v is True:
        return [("G6", F, "changing the verifier set is reachable through an arbitrary cross-chain message", "separate privileges")]
    if v is None and get(M, "upgrade") is not None:
        return [("G6", U, "it is not analysed whether privileged functions are reachable through messages",
                 "access-control analysis across all entry points")]
    return []


@rule("R6", "H6: event semantics and codec")
def r6(A, B, M, S):
    c = get(M, "codec")
    if c is None:
        return [("G5", U, "codec/schema is not specified", "versioned schema and tests")]
    if c.get("known_mismatch"):
        return [("G5", F, "confirmed schema incompatibility", "")]
    req = set(get(S, "required_semantic_tests", ["replay", "event_without_transfer", "schema_version"]))
    done = set(c.get("negative_tests_passed", []) or [])
    missing = req - done
    if missing:
        return [("G5", U, f"missing semantic tests: {sorted(missing)}", "receiver negative tests")]
    return [("G5", T, "codec validated and tests pass", "")]


@rule("R7", "H5/H6: directed-route support")
def r7(A, B, M, S):
    st = get(M, "route.status")
    if st == "implemented":
        return [("G1", T, f"implemented route {get(M,'route.src')}->{get(M,'route.dst')}", "")]
    if st == "unsupported":
        return [("G1", F, "route is unsupported", "")]
    return [("G1", U, "route support is not confirmed", "both endpoints and transport configuration")]


@rule("R10", "H4: verification logic changed after the last evaluation")
def r10(A, B, M, S):
    if get(M, "upgrade.verifier_changed_since_last_eval") is True and not get(M, "upgrade.post_upgrade_retest"):
        return [("G2", U, "verification logic changed without repeated negative tests (M -> M')",
                 "new evaluation of configuration M'")]
    return []


CONDITIONS = ["G0", "G1", "G2", "G3", "G4", "G5", "G6"]


def evaluate(case: dict) -> Result:
    A, B, M, S = case["A"], case["B"], case["M"], case["S"]
    per: dict[str, list[str]] = {}
    res = Result(case_id=case["id"], status="", conditions={})
    for rid, (title, fn) in RULES.items():
        outs = fn(A, B, M, S)
        if outs:
            res.activated_rules.append(rid)
        for cond, val, reason, oblig in outs:
            per.setdefault(cond, []).append(val)
            res.findings.append(Finding(cond, val, reason, rid, oblig or None))
            if val == U:
                res.unknowns.append(f"{cond}: {reason}")
    for c in CONDITIONS:
        if c == "G0" and not get(S, "requires_device_provenance", False):
            continue
        res.conditions[c] = kleene_and(per.get(c, [U]))
        if c not in per:
            res.unknowns.append(f"{c}: no rule produced evidence")
    res.status = overall_status(res.conditions)
    # Criteria are populated only for feasible cases (non-compensation).
    if res.status == "feasible":
        res.criteria = case.get("measurements", {})
    return res


def baseline(case: dict) -> dict:
    """Baseline fixed-criteria approach (without heterogeneity rules).

    Accepts a candidate if: (b1) the family declares support for both chains and
    (b2) verification is a light client/optimistic/shared-security mechanism OR
    it has >= 5 declared signers OR a declared decentralized validator network.
    This corresponds to solution-family checks, without a network-pair profile,
    evidence obligations, or a three-valued outcome.
    """
    B0 = case.get("baseline_view", {})
    b1 = bool(B0.get("declared_support", True))
    vtype = get(case["M"], "verification.type")
    n = B0.get("declared_signers")
    b2 = (vtype in {"light_client", "optimistic", "shared_security"}
          or (n is not None and n >= 5) or bool(B0.get("declared_decentralized", False)))
    return {"accept": b1 and b2, "b1": b1, "b2": b2}


def load(path):
    with open(path) as f:
        return json.load(f)
