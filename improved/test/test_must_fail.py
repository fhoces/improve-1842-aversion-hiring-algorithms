"""Tests that must fail (log/frozen.txt, point 7). Usage: python3 test/test_must_fail.py <inputs folder>"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
import run_all as R

inp = sys.argv[1]
raw, w, *_ = R.load_workers(inp)


def match(a, b):
    return round(a, 1) == 59.1 and round(b, 1) == 46.7


def share(df, t, col="hirealgo"):
    return 100 * df.loc[df["tr"] == t, col].mean()


res = []
ok = match(share(w, 1), share(w, 0))
res.append(("unchanged data matches", ok, True))
w2 = w.copy(); w2["hirealgo"] = 2 - w2["choice"]
res.append(("choice codes swapped", match(share(w2, 1), share(w2, 0)), False))
res.append(("TranspW (tr 3) in place of NoGenderW (tr 1)", match(share(w, 3), share(w, 0)), False))
w3 = w.copy(); i = w3.index[(w3["tr"] == 1) & (w3["hirealgo"] == 1)][0]; w3.loc[i, "hirealgo"] = 0
res.append(("one NoGenderW answer changed (share off 59.13)", round(share(w3, 1), 2) == 59.13, False))
bad = 0
for name, got, want in res:
    flag = "as expected" if got == want else "WRONG"
    bad += got != want
    print(f"{flag:12s} {name}: match={got}")
sys.exit(1 if bad else 0)
