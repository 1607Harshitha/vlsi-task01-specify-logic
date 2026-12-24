#!/usr/bin/env python3
"""Fill validation.csv ONLY from observed logs (sim.log + gen.log)."""
import csv, re
sim = open("logs/sim.log").read(); gen = open("logs/gen.log").read()
res = {a: (a,b,c,d) for a,b,c,d in re.findall(r"RESULT (\S+) expected=(\S) observed=(\S) (PASS|FAIL)", sim)}
def pf(*names): return "PASS" if all(res[n][3]=="PASS" for n in names) else "FAIL"
rej_ok = len(re.findall(r"REJECTED line", gen)) == 2
n_ok = sum(1 for k,v in res.items() if re.fullmatch(r'T\d\d',k) and v[3]=='PASS')
rows = [
 ["T01","Normal input (T08: reset=0,enable=1,a=1,b=1)","y=1 after next rising edge",f"y={res['T08'][2]}",pf("T08"),"logs/sim.log line 'RESULT T08'; waveform logs/wave.vcd"],
 ["T01b","Normal input, reset dominance (T16: reset=1, all others 1)","y=0",f"y={res['T16'][2]}",pf("T16"),"logs/sim.log line 'RESULT T16'"],
 ["T01c","All 16 practice rows vs expected_output","16/16 match",f"{n_ok}/16 match",
   "PASS" if n_ok==16 and 'mismatches: 0' in gen else "FAIL","logs/sim.log, logs/gen.log, spec/truth_table.csv"],
 ["T02","Missing or empty input: synthetic S01 (input_b empty) in loader","Row rejected, not defaulted",
   "Rejected (see gen.log)" if "S01_SYNTHETIC_MISSING" in gen else "NOT rejected","PASS" if "S01_SYNTHETIC_MISSING" in gen else "FAIL","logs/gen.log; input/synthetic-negative.csv"],
 ["T02b","Missing input in RTL: enable=1,a=1,b=X","y=X (not silently 0/1)",f"y={res['MISS1_enable1_b_missing_y_is_X'][2]}",pf("MISS1_enable1_b_missing_y_is_X"),"logs/sim.log 'RESULT MISS1'"],
 ["T03","Constraint violation: synthetic S02 (input_a=2, non-binary)","Row rejected",
   "Rejected (see gen.log)" if "S02_SYNTHETIC_NONBINARY" in gen else "NOT rejected","PASS" if "S02_SYNTHETIC_NONBINARY" in gen else "FAIL","logs/gen.log; input/synthetic-negative.csv"],
 ["T03b","Constraint violation: reset asserted mid-cycle (synchronous-reset assumption)","y stays 1 until next rising edge, then 0",
   f"before edge y={res['RST2_sync_no_change_before_edge_y_1'][2]}, after edge y={res['RST3_y_0_after_edge_with_reset'][2]}",
   pf("RST2_sync_no_change_before_edge_y_1","RST3_y_0_after_edge_with_reset"),"logs/sim.log 'RESULT RST2/RST3'; logs/wave.vcd"],
 ["T04","Power-up: output before first clock edge","y=X (no reset-less initial value assumed)",f"y={res['CLK1_power_up_y_is_X'][2]}",pf("CLK1_power_up_y_is_X"),"logs/sim.log 'RESULT CLK1'"],
 ["T05","Reset release with enable/a/b=1","y=1 at next edge",f"y={res['RST4_release_y_1'][2]}",pf("RST4_release_y_1"),"logs/sim.log 'RESULT RST4'"],
]
with open("output/validation.csv","w",newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"]); w.writerows(rows)
for r in rows: print(r[0], r[4], r[3])
