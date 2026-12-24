#!/usr/bin/env bash
# Reproduce everything from the project root. Needs python3 and iverilog (Icarus Verilog 12).
set -u
mkdir -p logs output spec
python3 scripts/gen.py | tee logs/gen.log; echo "gen.py exit: ${PIPESTATUS[0]}" | tee -a logs/gen.log
iverilog -g2012 -o logs/sim.vvp rtl/ctrl_and.v tb/tb_ctrl.v && vvp logs/sim.vvp | tee logs/sim.log
python3 scripts/make_validation.py
cp spec/truth_table.csv output/truth_table.csv
