# Theory-Agnostic Approaches to Theory-Lemma Enumeration in SMT

`tlemma-enum` exposes theory-agnostic algorithms to enumerate a complete set of
theory-lemmas that rule out all the theory-inconsistent truth assignments that
propositionally satisfy a given SMT formula.

## Installation

Use Python 3.11 or later, [uv](https://docs.astral.sh/uv/) and Git. The
commands below use Python 3.12 on Linux. Building the MathSAT bindings
requires a C/C++ toolchain, Python headers and the GMP development libraries.

### Install directly from the ZIP

Run these commands in the directory containing the downloaded archive.

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install ./tlemma-enum-1.0.0.zip
```

### Install MathSAT

The enumeration relies on the MathSAT SMT solver, which is distributed separately.

```bash
pysmt-install --msat
pysmt-install --check
```

## Count assignments and inspect lemmas

```python
from pysmt.shortcuts import REAL, Symbol
from tlemma_enum.solvers import MathSATTotalEnumerator

x = Symbol("x", REAL)
phi = (x <= 0) | (x >= 1)
enumerator = MathSATTotalEnumerator()
enumerator.check_all_sat(phi)
lemmas = enumerator.get_theory_lemmas()
print("Theory lemmas:", len(lemmas))
for lemma in lemmas:
    print(lemma)
```

The returned lemma rules out the assignment making both atoms true.

## Enumerators and wrappers

- `MathSATTotalEnumerator` enumerates theory lemmas as a byproduct of a
  total All-SMT enumeration call.
- `MathSATDivideAndConquerEnumerator` first enumerates partial assignments using
  partial All-SMT or projected enumeration. It extends them to total
  assignments sequentially or in parallel using `parallel_procs`. All the
  lemmas learned during this process are collected and returned.
- `WithProjectionWrapper` restricts enumeration to theory atoms.
- `WithPartitioningWrapper` already projects onto theory atoms. It groups
  atoms connected by shared variables and enumerates each group separately.

See `examples/` for usage.

## Tests

```bash
python -m pytest -q
```
