#!/usr/bin/env python3
"""Load practice-data.csv strictly, check against the spec model, emit truth table + TB vectors.
Missing / non-binary values are REJECTED (reported), never silently replaced."""
import csv, sys, os
FIELDS = ["case_id","reset","enable","input_a","input_b","expected_output"]

def model(r, e, a, b):            # spec: reset dominant, then AND of enable,a,b
    return 0 if r else (e & a & b)

def load(path, need_expected=True):
    ok, rejected = [], []
    with open(path, newline="") as f:
        rd = csv.DictReader(f)
        assert rd.fieldnames == FIELDS, f"header mismatch: {rd.fieldnames}"
        for n, row in enumerate(rd, start=2):
            cid = row["case_id"]                     # kept as text
            bad = [k for k in FIELDS[1:5] if row[k] not in ("0","1")]
            if need_expected and row["expected_output"] not in ("0","1"):
                bad.append("expected_output")
            if bad:
                rejected.append((n, cid, bad, {k: row[k] for k in FIELDS[1:]}))
            else:
                ok.append((cid, *[int(row[k]) for k in FIELDS[1:5]], int(row["expected_output"]) if need_expected else None))
    return ok, rejected

if __name__ == "__main__":
    os.makedirs("spec", exist_ok=True); os.makedirs("logs", exist_ok=True)
    rows, rej = load("input/practice-data.csv")
    print(f"practice-data.csv: {len(rows)} valid rows, {len(rej)} rejected")
    mism = [(c,r,e,a,b,x) for c,r,e,a,b,x in rows if model(r,e,a,b) != x]
    print(f"spec model vs expected_output mismatches: {len(mism)}")
    with open("spec/truth_table.csv","w",newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case_id","reset","enable","input_a","input_b","y_after_next_rising_edge","matches_expected_output"])
        for c,r,e,a,b,x in rows:
            y = model(r,e,a,b); w.writerow([c,r,e,a,b,y,"yes" if y==x else "NO"])
    with open("spec/vectors.mem","w") as f:
        for c,r,e,a,b,x in rows: f.write(f"{r}{e}{a}{b}{x}\n")
    # negative tests on synthetic file
    srows, srej = load("input/synthetic-negative.csv", need_expected=False)
    print(f"synthetic-negative.csv: {len(srows)} accepted, {len(srej)} rejected")
    for n, cid, bad, vals in srej:
        print(f"  REJECTED line {n} {cid}: invalid fields {bad} values {vals}")
    sys.exit(1 if mism or rej or len(srej) != 2 else 0)
