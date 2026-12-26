"""Study 1842: Dargnies, Hakimov and Kubler, "Aversion to Hiring Algorithms" (Management Science, 2024).

Rebuilds the main output (Figure 1: share of workers who choose the algorithm, NoGenderW against BaselineW)
from the stacked Qualtrics answers of the workers, in Python, following the authors' Stata files
generatedatafromraw.do (workers part) and replication.do (text describing Figure 1, Table 4).

Usage: python3 code/run_all.py <inputs folder> [<output folder>]
The inputs folder holds the authors' files under package/ (see inputs/SOURCES.tsv). They are not part of
this repository: the journal's terms limit their use to verification.
"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import ndtr
import statsmodels.api as sm

RAW = "package/Rawfileswithoutofstataanalysis/workertsrawplusformulascorr.xlsx"
QSF = {0: "package/QualtricsSurveys/BaselineW.qsf",
       1: "package/QualtricsSurveys/NoGenderW.qsf",
       3: "package/QualtricsSurveys/TransperW.qsf"}
DTA = "package/workersdata.dta"
RTF = "package/resultstruthfulrep.rtf"
LABEL = {0: "BaselineW", 1: "NoGenderW", 3: "TranspW"}

# Printed numbers of the paper (accepted manuscript), used only as targets of the checks.
PRINTED = {
    "share_nogender": 59.13, "share_baseline": 46.67, "share_transp": 50.63,
    "mw_transp_vs_base": 0.38, "mw_transp_vs_nogender": 0.06,
    "N": 744,
    "t4c1_nogender": (0.125, 0.044), "t4c1_transp": (0.040, 0.045),
    "t4c5_nogender": (0.141, 0.043), "t4c5_transp": (0.054, 0.044), "t4c5_N": 743,
}


def need(path):
    if not os.path.exists(path):
        sys.exit(f"STOP: input missing: {path}")
    return path


def stata_lower(name):
    """Stata 'import excel, firstrow case(lower)': lower case, characters not allowed in a name removed."""
    return re.sub(r"[^a-z0-9_]", "", name.lower())


def col_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def answer_key(xlsx, keep_rows):
    """Answer key of the three tasks, read from the authors' Excel formulas (=IF(Z2=8,1,0)) in row 2,
    and checked to be the same formula pattern in every data row."""
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, data_only=False, read_only=True)
    ws = wb["Sheet1"]
    rows = ws.iter_rows(values_only=True)
    header = next(rows)
    key, first = {}, None
    pat = re.compile(r"^=IF\(([A-Z]+)(\d+)=(\d+),1,0\)$")
    bad = 0
    for r_i, row in enumerate(rows, start=2):
        if r_i not in keep_rows:
            continue
        cur = {}
        for j, h in enumerate(header):
            if h and str(h).startswith("corrq"):
                m = pat.match(str(row[j]))
                if not m or int(m.group(2)) != r_i:
                    bad += 1
                    continue
                cur[h] = (header[col_index(m.group(1))], int(m.group(3)))
        if first is None:
            first = cur
        elif cur != first:
            bad += 1
    return first, bad


def load_workers(inp):
    raw = pd.read_excel(need(os.path.join(inp, RAW)), sheet_name="Sheet1")
    n_raw = int(raw.notna().any(axis=1).sum())
    df = raw.rename(columns={c: stata_lower(c) for c in raw.columns})
    # generatedatafromraw.do: drop incomplete observations, in this order
    d1 = int(df["genderperformance_1"].isna().sum())
    df = df[df["genderperformance_1"].notna()]
    d2 = int(df["choice"].isna().sum())
    df = df[df["choice"].notna()].copy()
    df["hirealgo"] = df["choice"] - 1
    df = df.rename(columns={"confidence_1": "confid", "beliefalgorithm_1": "beliefalgo",
                            "beliefmanager_1": "beliefman", "gender": "male"})
    df["diffalgomanbelief"] = df["beliefalgo"] - df["beliefman"]
    df["diffalgomanbeliefmale"] = df["diffalgomanbelief"] * df["male"]
    return raw, df, n_raw, d1, d2


def probit_ame_tr(df, controls):
    """probit hirealgo i.tr <controls>; margins, dydx(*): average discrete change of each treatment against tr=0,
    with delta-method standard errors (Stata's default for margins after probit)."""
    d = df.dropna(subset=["hirealgo", "tr"] + controls)
    X = pd.DataFrame({"tr1": (d["tr"] == 1).astype(float), "tr3": (d["tr"] == 3).astype(float)}, index=d.index)
    for c in controls:
        X[c] = d[c].astype(float)
    X["const"] = 1.0
    res = sm.Probit(d["hirealgo"].astype(float), X).fit(disp=0)
    b, V = res.params.values, res.cov_params().values
    cols = list(X.columns)

    def ame(beta, which):
        X1, X0 = X.copy(), X.copy()
        X1["tr1"], X1["tr3"], X0["tr1"], X0["tr3"] = 0.0, 0.0, 0.0, 0.0
        X1[which] = 1.0
        return float(np.mean(ndtr(X1.values @ beta) - ndtr(X0.values @ beta)))

    out = {}
    for w, name in (("tr1", "nogender"), ("tr3", "transp")):
        e = ame(b, w)
        g = np.zeros(len(b))
        h = 1e-6
        for k in range(len(b)):
            bp, bm = b.copy(), b.copy()
            bp[k] += h
            bm[k] -= h
            g[k] = (ame(bp, w) - ame(bm, w)) / (2 * h)
        out[name] = (e, float(np.sqrt(g @ V @ g)))
    out["N"] = int(len(d))
    return out


def rtf_targets(path):
    """Numbers of the authors' Stata output (Table 4, column 5), read from their rtf file."""
    txt = open(need(path), encoding="latin-1").read()
    txt = re.sub(r"\\[a-z]+-?\d* ?", " ", txt)
    txt = re.sub(r"[{}]", " ", txt)
    txt = " ".join(txt.split())
    vals = {}
    for lab in ("tr=1", "tr=3"):
        m = re.search(re.escape(lab) + r" (-?[0-9.]+)[ *]*\(([0-9.]+)\)", txt)
        if m:
            vals[lab] = (float(m.group(1)), float(m.group(2)))
    m = re.search(r"Observations (\d+)", txt)
    vals["N"] = int(m.group(1)) if m else None
    return vals


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<output folder>]")
    inp = sys.argv[1]
    outd = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
    os.makedirs(outd, exist_ok=True)
    checks = []

    def chk(name, ours, target, ok):
        checks.append((name, ours, target, "passed" if ok else "FAILED"))

    raw, w, n_raw, d1, d2 = load_workers(inp)
    N = len(w)
    chk("N workers after the do-file drops (raw rows; dropped: no gender belief, then no choice)",
        f"{N} (raw {n_raw}; dropped {d1}, then {d2})", PRINTED["N"], N == PRINTED["N"])

    # Main number
    sh = {t: 100 * w.loc[w["tr"] == t, "hirealgo"].mean() for t in (0, 1, 3)}
    cnt = {t: (int(w.loc[w["tr"] == t, "hirealgo"].sum()), int((w["tr"] == t).sum())) for t in (0, 1, 3)}
    m1 = round(sh[1], 1) == round(PRINTED["share_nogender"], 1) and round(sh[0], 1) == round(PRINTED["share_baseline"], 1)
    m2 = round(sh[1], 2) == PRINTED["share_nogender"] and round(sh[0], 2) == PRINTED["share_baseline"]
    chk("MAIN: share choosing the algorithm, NoGenderW (one decimal)", f"{sh[1]:.4f} ({cnt[1][0]} of {cnt[1][1]})", "59.1", round(sh[1], 1) == 59.1)
    chk("MAIN: share choosing the algorithm, BaselineW (one decimal)", f"{sh[0]:.4f} ({cnt[0][0]} of {cnt[0][1]})", "46.7", round(sh[0], 1) == 46.7)
    chk("MAIN at two decimals (59.13 and 46.67)", f"{sh[1]:.2f} and {sh[0]:.2f}", "59.13 and 46.67", m2)
    chk("Share choosing the algorithm, TranspW (two decimals)", f"{sh[3]:.4f} ({cnt[3][0]} of {cnt[3][1]})", PRINTED["share_transp"], round(sh[3], 2) == PRINTED["share_transp"])

    def grp(t):
        return w.loc[w["tr"] == t, "hirealgo"].values

    mw = stats.mannwhitneyu(grp(1), grp(0), alternative="two-sided", use_continuity=False, method="asymptotic").pvalue

    def fisher(a, b):
        tab = [[int((grp(a) == 1).sum()), int((grp(a) == 0).sum())], [int((grp(b) == 1).sum()), int((grp(b) == 0).sum())]]
        return stats.fisher_exact(tab, alternative="two-sided").pvalue

    f10 = fisher(1, 0)
    chk("Test, NoGenderW against BaselineW, two-sided Mann-Whitney", f"p={mw:.5f}", "p<0.01", mw < 0.01)
    chk("Test, NoGenderW against BaselineW, two-sided Fisher exact (the do-file's test)", f"p={f10:.5f}", "p<0.01", f10 < 0.01)
    def mwp(a, b):
        return stats.mannwhitneyu(grp(a), grp(b), alternative="two-sided", use_continuity=False, method="asymptotic").pvalue

    m30, m31 = mwp(3, 0), mwp(3, 1)
    chk("Mann-Whitney, TranspW against BaselineW (printed in the text)", f"p={m30:.4f}", "p=0.38", round(m30, 2) == PRINTED["mw_transp_vs_base"])
    chk("Mann-Whitney, TranspW against NoGenderW (printed in the text)", f"p={m31:.4f}", "p=0.06", round(m31, 2) == PRINTED["mw_transp_vs_nogender"])
    f30, f31 = fisher(3, 0), fisher(3, 1)
    checks.append(("Diagnostic: Fisher exact, TranspW against BaselineW and against NoGenderW (the do-file's test; not printed)",
                   f"p={f30:.4f} and p={f31:.4f}", "not a target", "diagnostic"))

    # Choice coding in the three survey programs
    for t, f in QSF.items():
        q = json.load(open(need(os.path.join(inp, f)), encoding="utf-8"))
        disp = None
        for el in q["SurveyElements"]:
            p = el.get("Payload")
            if isinstance(p, dict) and p.get("DataExportTag") == "Choice" and p.get("Choices"):
                rec = p.get("RecodeValues") or {}
                for k, v in p["Choices"].items():
                    if str(rec.get(k, k)) == "2":
                        disp = re.sub(r"<[^>]+>", " ", v["Display"])
        chk(f"Survey program {LABEL[t]}: answer recorded as 2 is the artificial intelligence",
            " ".join((disp or "not found").split())[:70], "artificial intelligence", bool(disp) and "artificial intelligence" in disp)

    # Treatment code typed in Excel against session dates and survey activation dates
    act = {}
    for t, f in QSF.items():
        q = json.load(open(os.path.join(inp, f), encoding="utf-8"))
        act[t] = pd.Timestamp(q["SurveyEntry"]["LastActivated"])
    start = pd.to_datetime(raw["StartDate"], unit="D", origin="1899-12-30")
    r = raw.loc[w.index].copy()  # the 744 kept rows (row 755 of the sheet holds a code but no answers)
    r["start"] = start[r.index]
    order = sorted(act, key=lambda t: act[t])

    def implied(ts):
        cand = [t for t in order if act[t] <= ts]
        return cand[-1] if cand else None

    r["implied"] = r["start"].apply(implied)
    agree = int((r["implied"] == r["tr"]).sum())
    one_date = all(r.groupby(r["start"].dt.date)["tr"].nunique() == 1)
    chk("Typed treatment code equals the survey activated last before each session (kept rows agreeing)",
        f"{agree} of {len(r)}; one code per session date: {one_date}", f"{len(r)} of {len(r)}", agree == len(r) and one_date)
    # What the dates alone prove: a row that starts before a survey was created cannot come from it.
    created = {t: pd.Timestamp(json.load(open(os.path.join(inp, f), encoding="utf-8"))["SurveyEntry"]["SurveyCreationDate"])
               for t, f in QSF.items()}
    n_exist = r["start"].apply(lambda ts: sum(created[t] <= ts for t in created))
    fixed = int((n_exist == 1).sum())
    impossible = int(sum((r["tr"] == t) & (r["start"] < created[t]) for t in created).sum())
    checks.append(("Diagnostic: rows whose arm the dates alone fix (only one worker survey existed); rows coded with a survey created after their start",
                   f"{fixed} fixed (all coded {sorted(r.loc[n_exist == 1, 'tr'].unique().tolist())}); "
                   f"{int((n_exist == 2).sum())} could be BaselineW or NoGenderW; {int((n_exist == 3).sum())} any of the three; impossible codes {impossible}",
                   "not a target", "diagnostic"))

    # Diagnostic of the exclusion rule of footnote 5 (not part of the main number)
    fast = w["durationinseconds"] < 60
    shf = {t: 100 * w.loc[(w["tr"] == t) & ~fast, "hirealgo"].mean() for t in (0, 1)}
    checks.append(("Diagnostic: shares also dropping durations under 60 seconds (footnote 5), NoGenderW and BaselineW",
                   f"{shf[1]:.2f} and {shf[0]:.2f} (drops {int(fast.sum())})", "not a target", "diagnostic"))

    # Tasks recomputed from the answers with the key in the authors' formulas
    key, bad = answer_key(os.path.join(inp, RAW), set(int(i) + 2 for i in w.index))
    for task in (1, 2):
        cs = [c for c in key if c.startswith(f"corrq{task}")]
        rec = sum((raw[key[c][0]] == key[c][1]).astype(int) for c in cs)
        cached = raw[f"task{task}"]
        eq = (rec[w.index] == cached[w.index])
        ok = bool(eq.all()) and bad == 0
        chk(f"task{task} recomputed from the answers (key from the authors' formulas) equals the cached Excel value, kept rows",
            f"{int(eq.sum())} of {len(w)} rows; kept rows whose correct-answer cells are not the key formula: {bad}",
            f"{len(w)} of {len(w)}; 0", ok)
        w[f"task{task}"] = rec[w.index]

    # Table 4, columns 1 and 5
    c1 = probit_ame_tr(w, [])
    tgt = PRINTED
    for nm in ("nogender", "transp"):
        e, s = c1[nm]
        te, ts = tgt[f"t4c1_{nm}"]
        chk(f"Table 4 col. 1, {nm} marginal effect (se)", f"{e:.4f} ({s:.4f}), N {c1['N']}", f"{te} ({ts}), N 744",
            round(e, 3) == te and round(s, 3) == ts and c1["N"] == 744)
    c5 = probit_ame_tr(w, ["age", "male", "task1", "task2", "confid", "diffalgomanbelief", "diffalgomanbeliefmale"])
    rt = rtf_targets(os.path.join(inp, RTF))
    for nm, lab in (("nogender", "tr=1"), ("transp", "tr=3")):
        e, s = c5[nm]
        te, ts = tgt[f"t4c5_{nm}"]
        chk(f"Table 4 col. 5, {nm} marginal effect (se); authors' rtf {rt.get(lab)}", f"{e:.4f} ({s:.4f}), N {c5['N']}",
            f"{te} ({ts}), N 743", round(e, 3) == te and round(s, 3) == ts and c5["N"] == tgt["t4c5_N"])

    # Row by row against the authors' analysis file
    dta = pd.read_stata(need(os.path.join(inp, DTA)), convert_categoricals=False)
    a = w[["prolificid", "hirealgo", "tr", "task1", "task2"]].rename(columns={"prolificid": "prolif"})
    mrg = a.merge(dta[["prolif", "hirealgo", "tr", "task1", "task2"]], on="prolif", how="outer", suffixes=("", "_a"), indicator=True)
    both = mrg["_merge"] == "both"
    tol = 0.000005  # Stata stores these as single precision (float): 7 is held as 6.9999995
    same = both & (mrg["hirealgo"] == mrg["hirealgo_a"]) & (mrg["tr"] == mrg["tr_a"]) & \
        ((mrg["task1"] - mrg["task1_a"]).abs() < tol) & ((mrg["task2"] - mrg["task2_a"]).abs() < tol)
    chk("Row by row against workersdata.dta (by Prolific ID): rows in both, and with equal hirealgo, tr, task1, task2 (task sums less than 0.000005 apart)",
        f"{int(both.sum())} in both, {int(same.sum())} equal; ours only {int((mrg['_merge']=='left_only').sum())}, theirs only {int((mrg['_merge']=='right_only').sum())}; theirs N {len(dta)}",
        "744 and 744", int(both.sum()) == 744 and int(same.sum()) == 744 and len(dta) == 744)

    # Outputs
    with open(os.path.join(outd, "checks.txt"), "w") as fh:
        fh.write("Study 1842, checks (ours | target | result)\n")
        for c in checks:
            fh.write(f"{c[3].upper():10s} {c[0]}\n           ours: {c[1]}\n           target: {c[2]}\n")
    pd.DataFrame([{"treatment": LABEL[t], "tr": t, "chose_algorithm": cnt[t][0], "workers": cnt[t][1],
                   "share_percent": round(sh[t], 4)} for t in (0, 1, 3)]).to_csv(os.path.join(outd, "figure1_shares.csv"), index=False)
    failed = [c for c in checks if c[3] == "FAILED"]
    print(f"NoGenderW {sh[1]:.4f}  BaselineW {sh[0]:.4f}  TranspW {sh[3]:.4f}  N {N}  MW p {mw:.5f}  Fisher p {f10:.5f}")
    print(f"MAIN {'PASS' if m1 and mw < 0.01 else 'MISS'}; checks failed: {len(failed)} of {sum(c[3] != 'diagnostic' for c in checks)}")
    for c in failed:
        print("  FAILED:", c[0], "|", c[1], "|", c[2])


if __name__ == "__main__":
    main()
