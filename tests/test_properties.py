"""HAEF logic properties (Propositions 1-3 in the paper), verified with Hypothesis."""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from hypothesis import given, strategies as st, settings
from haef.engine import overall_status, kleene_and, min_compromise_orgs, T, F, U

vals = st.sampled_from([T, F, U])
conds = st.dictionaries(st.sampled_from(["G0","G1","G2","G3","G4","G5","G6"]), vals, min_size=1)

@given(conds)
def test_p1_nekompenzacija(c):
    # Proposition 1: if any condition is F, the outcome is infeasible regardless of the others.
    if F in c.values():
        assert overall_status(c) == "infeasible"

@given(conds, st.data())
def test_p2_monotonost_u_dokazima(c, data):
    # Proposition 2: replacing "?" with T or F (new evidence) cannot turn infeasible
    # into feasible/undetermined or feasible into anything else (feasible has no "?").
    before = overall_status(c)
    c2 = {k: (data.draw(st.sampled_from([T, F])) if v == U else v) for k, v in c.items()}
    after = overall_status(c2)
    if before == "infeasible":
        assert after == "infeasible"
    if before == "feasible":
        assert after == "feasible"
    assert after != "undetermined"

ops = st.lists(st.tuples(st.one_of(st.none(), st.sampled_from("abcde")), st.integers(1, 4)), min_size=1, max_size=9)

@given(ops, st.integers(1, 12), st.data())
@settings(max_examples=300)
def test_p3_gornja_granica_koalicije(o, k, data):
    # Proposition 3: the value with unknown operators is an upper bound: every
    # real organization assignment produces a coalition <= that value.
    operators = [{"org": org, "keys": n} for org, n in o]
    c_unknown, _ = min_compromise_orgs(operators, k)
    assigned = [{"org": org if org is not None else data.draw(st.sampled_from("abcdefgh")), "keys": n} for org, n in o]
    c_real, exact = min_compromise_orgs(assigned, k)
    assert exact
    if c_unknown is None:
        assert c_real is None
    else:
        assert c_real is not None and c_real <= c_unknown

def test_p3_optimalnost_pohlepnog_izbora():
    # Exhaustive check on small instances: greedy choice == optimum.
    for keys in itertools.product(range(1, 4), repeat=4):
        operators = [{"org": str(i), "keys": n} for i, n in enumerate(keys)]
        for k in range(1, sum(keys) + 1):
            best = min(len(s) for r in range(1, 5) for s in itertools.combinations(keys, r) if sum(s) >= k)
            assert min_compromise_orgs(operators, k)[0] == best

def test_kleene_prazno():
    assert kleene_and([]) == T
