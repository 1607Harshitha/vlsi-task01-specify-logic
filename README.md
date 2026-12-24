# VLSI Task 01: Specify Logic

![Verilog](https://img.shields.io/badge/HDL-Verilog-blue) ![Simulator](https://img.shields.io/badge/sim-Icarus%20Verilog-green) ![Data](https://img.shields.io/badge/data-synthetic-lightgrey) ![Validation](https://img.shields.io/badge/validation-9%2F9%20pass-brightgreen)

Truth table, clock/reset assumptions, RTL, testbench and validation evidence for a small simulated digital controller (`y = ~reset & enable & a & b`). Practice exercise from a VLSI design internship; all data is synthetic.

**Quick start**
```
./run_all.sh     # needs python3 and iverilog
```
Outputs: `output/truth_table.csv`, `output/validation.csv`, logs in `logs/`.

**Repo map**: `input/` practice and synthetic data | `spec/` generated truth table | `rtl/` design | `tb/` testbench | `scripts/` loader and validation | `output/` deliverables

> Note: files in `input/` were supplied by the internship program (synthetic practice data).

---

# Task 01 – Specify logic: truth table and clock/reset assumptions
All data is **synthetic / fictional practice data** (`input/practice-data.csv`, supplied). No personal data or credentials.

## 1. Specification (derived from practice-data.csv)
Of the 16 supplied rows, `expected_output = 1` only for T08 (reset=0, enable=1, a=1, b=1); every reset=1 row is 0.
The only function consistent with all 16 rows is:

    y_next = (reset == 0) AND enable AND input_a AND input_b        (reset dominant)

> Inference note: the data dictionary does not state reset polarity or timing. Active-high, dominant reset is inferred from the data; "synchronous" and "registered output" are my stated assumptions (section 3).

## 2. Truth table (`output/truth_table.csv`)
`y` = value of the output after the next rising clock edge. It does not depend on the previous `y`, so no state column is needed.

| reset | enable | input_a | input_b | y | case_id |
|---|---|---|---|---|---|
| 0|0|0|0|0|T01 |
| 0|0|0|1|0|T02 |
| 0|0|1|0|0|T03 |
| 0|0|1|1|0|T04 |
| 0|1|0|0|0|T05 |
| 0|1|0|1|0|T06 |
| 0|1|1|0|0|T07 |
| 0|1|1|1|**1**|T08 |
| 1|x|x|x|0|T09–T16 (all 8 combinations, each verified individually) |

## 3. Clock / reset assumptions
- Single clock `clk`, all logic on the **rising edge**; period 10 ns in simulation (value is arbitrary for this logic-level spec).
- Inputs (`enable`, `input_a`, `input_b`, `reset`) are synchronous to `clk`, already glitch-free and stable around the edge (setup/hold not modelled).
- `reset` is **active-high, synchronous**, and has priority over `enable`/inputs. Asserting it mid-cycle changes nothing until the next rising edge (verified, T03b).
- Output `y` is **registered**. Before the first clock edge it is unknown (X); the design is not reset-less initialised. A reset (or any defined clock edge) is needed to reach a known value.
- Inputs are strictly binary `0/1`. **Missing/empty or non-binary values are rejected, never defaulted** (loader) or propagate as X (RTL), unless masked by a 0 on an AND-term.
- Units: none; all fields are dimensionless logic levels. `case_id` is kept as text.

## 4. Original-to-output workflow
`input/practice-data.csv` (original, unmodified) → `scripts/gen.py` (strict load, check vs spec model, 0 mismatches) → `spec/truth_table.csv` + `spec/vectors.mem` → `rtl/ctrl_and.v` + `tb/tb_ctrl.v` (Icarus Verilog) → `logs/sim.log` → `scripts/make_validation.py` → `output/validation.csv` (+ `output/truth_table.csv`).
Changes to the input: none. `input/synthetic-negative.csv` is a separate **synthetic** file with 2 deliberately bad rows. `validation-template.csv` was extended with extra rows (T01b, T01c, T02b, T03b, T04, T05) beyond the 3 required.

## 5. Validation summary (`output/validation.csv`, observed from logs; full results in `logs/`)
| ID | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal (T08) | y=1 | y=1 | PASS |
| T01c | All 16 practice rows | 16/16 match | 16/16 | PASS |
| T02 | Missing input (empty `input_b`, synthetic) | rejected | rejected | PASS |
| T02b | RTL: enable=1,a=1,b=X | y=X | y=X | PASS |
| T03 | Constraint violation (`input_a=2`, synthetic) | rejected | rejected | PASS |
| T03b | Reset asserted mid-cycle | y holds, then 0 at edge | 1 → 0 | PASS |
| T04/T05 | Power-up X; reset release | X; y=1 | X; 1 | PASS |

## 6. Reproduce
Requires Python 3 and Icarus Verilog (`iverilog`, `vvp`). From this folder: `./run_all.sh`. It regenerates every file in `spec/`, `logs/`, `output/`.

## 7. Limitations
- Zero-delay RTL simulation only: no timing, metastability, or asynchronous-reset behaviour.
- Spec is inferred from a 16-row dataset; if the real reset were asynchronous, or `y` combinational, results for T03b would differ.
- Missing-input policy (reject/X) is my documented choice, not given by the brief.
