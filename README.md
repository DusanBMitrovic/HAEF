# HAEF - Reference implementation and experimental testbed

Supporting code for the paper "Evaluation of Blockchain-IoT System Interoperability with Network Heterogeneity Awareness".

- `haef/engine.py` - executable HAEF: profiles, rules R0-R10, conditions G0-G6 (three-valued Kleene logic), and baseline approach.
- `tests/test_properties.py` - verification of Propositions 1-3 (pytest + Hypothesis).
- `cases/make_incidents.py`, `run_incidents.py` - retrospective validation on eight incidents (pre/post views).
- `testbed/` - Solidity contracts (SourceRegistry, Receiver, ReceiverNaive), `experiments.py` (E1-E7).
- `run_testbed_cases.py` - HAEF applied to testbed configurations; `make_figures.py` - Figures 5 and 6.

## Reproduction
```
pip install web3==8.0.0 pynacl==1.6.2 pytest hypothesis matplotlib
npm i solc@0.8.28            # in directory X; then: node testbed/compile.js X
# anvil (Foundry 1.5.1-stable) in ~/.foundry/bin
python -m pytest tests
python cases/make_incidents.py && python run_incidents.py
python testbed/experiments.py          # E3 E2 E7 E4 E1 E5 E6 (~10 min)
python run_testbed_cases.py && python make_figures.py
```
Results: `results_incidents.json`, `testbed/results_testbed.json`, `results_testbed_haef.json`.
