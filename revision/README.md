# Additional validation for the revised paper

The rule catalogue v1.0 (`haef/engine.py`, commit 18524d9) is unchanged.

| Section | Script | Result file |
|---|---|---|
| 7.3 Hold-out incidents, control group | `make_extended.py`, `run_extended.py` | `extended_cases.json`, `results_extended.json` |
| 7.4 Sensitivity, ablation, Proposition 3 with missing data | `run_extended.py` | `results_extended.json` |
| 8.8 E8 distributed attestors | `exp_distributed.py`, `attestor_proc.py` | `results_distributed.json` |
| 8.9 E9 random reorganisations | `exp_reorg.py` | `results_reorg.json` |
| Figures 1-8 | `make_figures_rev.py` | `figures/` (PDF and 900 dpi PNG) |

```
pip install web3==8.0.0 pynacl==1.6.2 scipy matplotlib     # anvil 1.5.1 in ~/.foundry/bin
cd revision
python make_extended.py && python run_extended.py           # seconds
python exp_distributed.py                                    # about 25 min
python exp_reorg.py                                          # about 10 min
python make_figures_rev.py
```
Environment of the reported runs: Python 3.13, anvil 1.5.1, 2 x86-64 cores. E8 is timing-dependent; E9 and Sections 7.3-7.4 use fixed seeds.
`exp_reorg.py` starts anvil with `--max-persisted-states 0`, because long runs with many `anvil_reorg` calls otherwise lost contract state.
The hold-out and control cases were coded with AI assistance from the sources named in `make_extended.py`; check them before reuse.
