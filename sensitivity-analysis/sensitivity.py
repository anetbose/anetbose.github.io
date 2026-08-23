#!/usr/bin/env python3
"""Sensitivity analysis for the enforcement-circumvention balance score.

Implements the specification in the internal working document
("Sensitivity Analysis Specification", main_7), sections 5.1-5.5.

Two models:
  B   = R_circ - R_enf            (relaxability only; E10 included, enf weights sum 26)
  B_a = R^a_circ - R^a_enf        (relaxability x adoptability; E10 dropped, enf
                                   weights sum 24; the adoptability multiplier applies
                                   only to informational constraints)

Per the author's instruction, E10 is dropped from the r x a model and adoptability
enters as a sampled variable, exactly as the spec's parameter block encodes.

Outputs: baseline reproduction, breakeven thresholds, the FedRAMP variant (5.3),
uniform Monte Carlo (5.4.1), Saltelli/Sobol indices (5.4.2-3), tornado data,
and memo-informed robustness variants keyed to the consolidated update memo.
"""

import json
import numpy as np
from SALib.sample import saltelli
from SALib.analyze import sobol

rng = np.random.default_rng(42)

# ---------------------------------------------------------------- parameter block
# (w_lo, w_hi, r_lo, r_hi, a_lo, a_hi, informational)  -- verbatim from section 5.5
ENF = {
    "E1":  (2.5, 3.0, 1.00, 1.00, 0.25, 0.75, True),
    "E2":  (2.5, 3.0, 1.00, 1.00, 0.25, 0.75, True),
    "E3":  (1.5, 2.5, 0.75, 1.00, 0.25, 0.50, True),
    "E4":  (1.5, 2.5, 0.50, 0.75, 0.25, 0.50, True),
    "E5":  (2.5, 3.0, 0.00, 0.15, 0.00, 0.25, False),
    "E6":  (2.5, 3.0, 0.00, 0.25, 0.00, 0.25, False),
    "E7":  (2.5, 3.0, 0.00, 0.10, 0.00, 0.00, False),
    "E8":  (2.5, 3.0, 0.50, 0.75, 0.25, 0.50, True),
    "E9":  (1.5, 2.5, 0.00, 0.25, 0.00, 0.25, False),
    "E10": (1.5, 2.5, 0.00, 0.25, 0.25, 0.50, False),
}
CIRC = {
    "C1": (2.5, 3.0, 0.75, 1.00, 0.75, 1.00, True),
    "C2": (2.5, 3.0, 0.50, 1.00, 0.75, 1.00, True),
    "C3": (2.5, 3.0, 0.75, 1.00, 0.75, 1.00, True),
    "C4": (2.5, 3.0, 0.00, 0.15, 0.00, 0.25, False),
    "C5": (2.5, 3.0, 0.00, 0.25, 0.00, 0.25, False),
    "C6": (1.5, 2.5, 0.50, 0.75, 0.75, 1.00, True),
    "C7": (1.5, 2.5, 0.50, 0.50, 0.75, 1.00, True),
    "C8": (1.5, 2.5, 0.50, 0.75, 0.75, 1.00, True),
    "C9": (0.5, 1.5, 0.00, 0.25, 0.00, 0.25, False),
}
BASELINE_W = {"E1": 3, "E2": 3, "E3": 2, "E4": 2, "E5": 3, "E6": 3, "E7": 3,
              "E8": 3, "E9": 2, "E10": 2,
              "C1": 3, "C2": 3, "C3": 3, "C4": 3, "C5": 3, "C6": 2, "C7": 2,
              "C8": 2, "C9": 1}
BASELINE_R = {"E1": 1.00, "E2": 1.00, "E3": 0.75, "E4": 0.50, "E5": 0, "E6": 0,
              "E7": 0, "E8": 0.50, "E9": 0, "E10": 0.25,
              "C1": 0.75, "C2": 0.75, "C3": 0.75, "C4": 0, "C5": 0,
              "C6": 0.75, "C7": 0.50, "C8": 0.50, "C9": 0}
BASELINE_A = {"E1": 0.50, "E2": 0.50, "E3": 0.50, "E4": 0.50, "E5": 0.25,
              "E6": 0, "E7": 0, "E8": 0.25, "E9": 0.25, "E10": 0.25,
              "C1": 1.00, "C2": 0.75, "C3": 1.00, "C4": 0.25, "C5": 0.25,
              "C6": 1.00, "C7": 0.75, "C8": 0.75, "C9": 0.25}

ENF_IDS = list(ENF)                       # E10 included (r-only model)
ENF_IDS_RA = [i for i in ENF_IDS if i != "E10"]   # E10 dropped (r x a model)
CIRC_IDS = list(CIRC)
SPEC = {**ENF, **CIRC}
INFORMATIONAL = {k: v[6] for k, v in SPEC.items()}


def R_side(ids, w, r, a=None):
    """Weighted mean of r (or r*a on informational constraints) over one side."""
    num, den = 0.0, 0.0
    for i in ids:
        contrib = w[i] * r[i]
        if a is not None and INFORMATIONAL[i]:
            contrib *= a[i]
        num += contrib
        den += w[i]
    return num / den


def B_r_only(w, r, enf_ids=ENF_IDS):
    return R_side(CIRC_IDS, w, r) - R_side(enf_ids, w, r)


def B_rxa(w, r, a):
    return (R_side(CIRC_IDS, w, r, a) - R_side(ENF_IDS_RA, w, r, a))


def scenario(which):
    """strict / central / generous parameter sets."""
    w = dict(BASELINE_W)
    if which == "central":
        return w, dict(BASELINE_R), dict(BASELINE_A)
    idx = (2, 4) if which == "strict" else (3, 5)
    r = {k: SPEC[k][idx[0]] for k in SPEC}
    a = {k: SPEC[k][idx[1]] for k in SPEC}
    return w, r, a


# ---------------------------------------------------------------- 5.1 baselines
def baselines():
    rows = []
    for which in ("strict", "central", "generous"):
        w, r, a = scenario(which)
        rows.append(("r-only", which,
                     R_side(ENF_IDS, w, r), R_side(CIRC_IDS, w, r),
                     B_r_only(w, r)))
    for which in ("strict", "central", "generous"):
        w, r, a = scenario(which)
        rows.append(("rxa", which,
                     R_side(ENF_IDS_RA, w, r, a), R_side(CIRC_IDS, w, r, a),
                     B_rxa(w, r, a)))
    # r-only with E10 also dropped, for completeness on the author's instruction
    for which in ("strict", "central", "generous"):
        w, r, a = scenario(which)
        rows.append(("r-only-noE10", which,
                     R_side(ENF_IDS_RA, w, r), R_side(CIRC_IDS, w, r),
                     R_side(CIRC_IDS, w, r) - R_side(ENF_IDS_RA, w, r)))
    return rows


# ---------------------------------------------------------------- 5.2 breakevens
def breakeven(param, model):
    """Value of r for `param` driving B to zero, all else central. None if no root in [0,1]."""
    w, r, a = scenario("central")

    def f(x):
        rr = dict(r)
        rr[param] = x
        return B_r_only(w, rr) if model == "r" else B_rxa(w, rr, a)

    lo, hi = f(0.0), f(1.0)
    # B is monotone in any single r, so a sign change over [0,1] is necessary and sufficient
    if lo * hi > 0:
        return None
    a_, b_ = 0.0, 1.0
    for _ in range(80):
        m = (a_ + b_) / 2
        if f(a_) * f(m) <= 0:
            b_ = m
        else:
            a_ = m
    return (a_ + b_) / 2


# ---------------------------------------------------------------- 5.3 variant
def fedramp_variant():
    """Enforcement adoptability 0.75 on informational constraints (FedRAMP 20x +
    BIS IT Modernization Act passing)."""
    w, r, a = scenario("central")
    for i in ENF_IDS_RA:
        if INFORMATIONAL[i]:
            a[i] = 0.75
    return R_side(ENF_IDS_RA, w, r, a), B_rxa(w, r, a)


# ---------------------------------------------------------------- 5.4.1 Monte Carlo
def mc_params(model):
    """(names, bounds) for the sampled parameter vector."""
    names, bounds = [], []
    ids = (ENF_IDS + CIRC_IDS) if model == "r" else (ENF_IDS_RA + CIRC_IDS)
    for i in ids:
        w_lo, w_hi, r_lo, r_hi, a_lo, a_hi, info = SPEC[i]
        names.append(f"{i}_w"); bounds.append((w_lo, w_hi))
        names.append(f"{i}_r"); bounds.append((r_lo, r_hi))
        if model == "rxa" and info:
            names.append(f"{i}_a"); bounds.append((a_lo, a_hi))
    return names, bounds


def evaluate(model, X, names):
    """Vectorised B over an (N, D) sample matrix."""
    cols = {n: X[:, j] for j, n in enumerate(names)}
    ids = (ENF_IDS + CIRC_IDS) if model == "r" else (ENF_IDS_RA + CIRC_IDS)
    enf_ids = ENF_IDS if model == "r" else ENF_IDS_RA

    def side(side_ids):
        num = 0.0
        den = 0.0
        for i in side_ids:
            w = cols[f"{i}_w"]
            r = cols[f"{i}_r"]
            c = w * r
            if model == "rxa" and INFORMATIONAL[i]:
                c = c * cols[f"{i}_a"]
            num = num + c
            den = den + w
        return num / den

    return side(CIRC_IDS) - side(enf_ids)


def monte_carlo(model, n=200_000):
    names, bounds = mc_params(model)
    lo = np.array([b[0] for b in bounds])
    hi = np.array([b[1] for b in bounds])
    X = lo + (hi - lo) * rng.random((n, len(bounds)))
    B = evaluate(model, X, names)
    return {
        "n": n, "params": len(names),
        "mean": float(B.mean()), "median": float(np.median(B)),
        "p5": float(np.percentile(B, 5)), "p95": float(np.percentile(B, 95)),
        "prob_positive": float((B > 0).mean()),
        "min": float(B.min()), "max": float(B.max()),
    }, B


# ---------------------------------------------------------------- 5.4.2-3 Sobol
def sobol_run(model, n=2048):
    names, bounds = mc_params(model)
    # Saltelli sampling needs non-degenerate bounds; widen fixed parameters by
    # an epsilon that cannot move B at the fourth decimal.
    eps = 1e-9
    sb = [(lo, hi if hi > lo else lo + eps) for lo, hi in bounds]
    problem = {"num_vars": len(names), "names": names, "bounds": sb}
    X = saltelli.sample(problem, n, calc_second_order=True)
    Y = evaluate(model, X, names)
    res = sobol.analyze(problem, Y, calc_second_order=True, print_to_console=False)
    out = []
    for j, name in enumerate(names):
        s1, st = float(res["S1"][j]), float(res["ST"][j])
        out.append({"param": name, "S1": s1, "ST": st, "interaction": st - s1})
    out.sort(key=lambda d: -d["ST"])
    return {"n_base": n, "n_evals": len(Y), "num_vars": len(names), "indices": out}


# ---------------------------------------------------- memo-informed variants
def memo_variants():
    """Robustness variants keyed to the consolidated update memo (Aug 22, 2026).

    These are exploratory re-scores reflecting evidence the memo verified after
    the spec's scores were fixed. Each is a one-parameter change from central.
    """
    out = []
    w, r, a = scenario("central")

    # V1 -- memo items 15/16: SWE-bench Pro "below 25%" (the C2 counter-evidence)
    # is badly outdated (frontier ~80%; strict public set ~59%). The strict
    # reading of C2 loses its main counter, so central r moves 0.75 -> 1.00.
    rr = dict(r); rr["C2"] = 1.00
    out.append(("V1  C2 r 0.75->1.00 (memo 15-16, SWE-bench Pro outdated)",
                B_r_only(w, rr), B_rxa(w, rr, a)))

    # V2 -- memo items 23/38/39: AISI incident report + the two July 2026 lab
    # disclosures supply the missing class (b)-adjacent evidence for C1
    # (agents sustaining coherent false identities / documentation in the wild).
    rr = dict(r); rr["C1"] = 1.00
    out.append(("V2  C1 r 0.75->1.00 (memo 23/38/39, doc-coherence gap narrows)",
                B_r_only(w, rr), B_rxa(w, rr, a)))

    # V3 -- memo item 31: BIS FY2027 structural overhaul ($450M, +1,077 positions,
    # 18x penalties). Treated as enforcement adoptability rising one step on all
    # informational enforcement constraints (a +0.25, capped at 1.0).
    aa = dict(a)
    for i in ENF_IDS_RA:
        if INFORMATIONAL[i]:
            aa[i] = min(1.0, aa[i] + 0.25)
    out.append(("V3  enf adoptability +0.25 (memo 31, BIS FY2027 overhaul)",
                B_r_only(w, r), B_rxa(w, r, aa)))

    # V4 -- memo item 39 / complication 3: agent-driven forensics (Hugging Face)
    # makes evidentiary assembly partly informational; E6 r 0 -> 0.25 (the spec's
    # generous ceiling), gate otherwise retained.
    rr = dict(r); rr["E6"] = 0.25
    out.append(("V4  E6 r 0->0.25 (memo 39, agent-driven forensic assembly)",
                B_r_only(w, rr), B_rxa(w, rr, a)))

    # V5 -- memo items 14/18: METR horizon prediction verified & exceeded; OSWorld
    # at/above human baseline with verified runs. Strengthens C2 and C3 jointly.
    rr = dict(r); rr["C2"] = 1.00; rr["C3"] = 1.00
    out.append(("V5  C2,C3 r ->1.00 (memo 14/18, METR verified + OSWorld >= human)",
                B_r_only(w, rr), B_rxa(w, rr, a)))

    # V6 -- adversarial combination: V3's enforcement gains together with the
    # reward-hacking discount of memo item 19 (all circumvention r reduced one
    # step where they rest on benchmark evidence: C2, C3 -0.25).
    rr = dict(r); rr["C2"] = 0.50; rr["C3"] = 0.50
    out.append(("V6  enf a +0.25 AND C2,C3 r -0.25 (memo 31 + 19, adversarial)",
                B_r_only(w, rr), B_rxa(w, rr, aa)))

    return out


# ---------------------------------------------------------------- main
def main():
    results = {}

    print("=== 5.1 Baseline reproduction ===")
    spec_targets = {
        ("r-only", "strict"): (0.385, 0.409, 0.024),
        ("r-only", "central"): (0.404, 0.466, 0.062),
        ("r-only", "generous"): (0.548, 0.657, 0.109),
        ("rxa", "strict"): (0.104, 0.307, 0.203),
        ("rxa", "central"): (0.193, 0.418, 0.225),
        ("rxa", "generous"): (0.391, 0.657, 0.266),
    }
    base = baselines()
    results["baselines"] = []
    for model, which, renf, rcirc, b in base:
        t = spec_targets.get((model, which))
        ok = ""
        if t:
            ok = "MATCH" if (abs(renf - t[0]) < 6e-4 and abs(rcirc - t[1]) < 6e-4
                             and abs(b - t[2]) < 6e-4) else f"MISMATCH spec={t}"
        print(f"{model:14s} {which:9s} Renf={renf:.4f} Rcirc={rcirc:.4f} "
              f"B={b:+.4f}  {ok}")
        results["baselines"].append({"model": model, "scenario": which,
                                     "Renf": round(renf, 4),
                                     "Rcirc": round(rcirc, 4),
                                     "B": round(b, 4), "check": ok})

    print("\n=== 5.2 Breakeven thresholds (all else central) ===")
    results["breakevens"] = []
    for p in ("E5", "E6", "E7", "E8", "E9", "C1", "C2", "C3", "C6", "C7", "C8"):
        br = breakeven(p, "r")
        bra = breakeven(p, "rxa")
        central = BASELINE_R[p]
        gap = None if br is None else abs(br - central)
        fmt = lambda v: "none in [0,1]" if v is None else f"{v:.3f}"
        print(f"{p:4s} central={central:.2f}  r-only={fmt(br)}  rxa={fmt(bra)}"
              + (f"  gap={gap:.3f}" if gap is not None else ""))
        results["breakevens"].append({"param": p, "central": central,
                                      "r_only": br, "rxa": bra, "gap": gap})

    print("\n=== 5.3 FedRAMP variant ===")
    ra_enf, ba = fedramp_variant()
    print(f"Ra_enf={ra_enf:.4f}  Ba={ba:+.4f}   (spec: 0.312, +0.105)")
    results["fedramp_variant"] = {"Ra_enf": round(ra_enf, 4), "Ba": round(ba, 4)}

    print("\n=== 5.4.1 Uniform Monte Carlo, N=200,000 ===")
    results["monte_carlo"] = {}
    mc_samples = {}
    for model in ("r", "rxa"):
        stats, B = monte_carlo(model)
        mc_samples[model] = B
        results["monte_carlo"][model] = stats
        print(f"{model:4s} D={stats['params']}  mean={stats['mean']:+.4f} "
              f"median={stats['median']:+.4f} "
              f"5-95=[{stats['p5']:+.4f}, {stats['p95']:+.4f}] "
              f"Pr(B>0)={stats['prob_positive']:.4f}")

    print("\n=== 5.4.2-3 Sobol indices (Saltelli, N=2048) ===")
    results["sobol"] = {}
    for model in ("r", "rxa"):
        sr = sobol_run(model)
        results["sobol"][model] = sr
        print(f"\n{model} model: {sr['num_vars']} parameters, "
              f"{sr['n_evals']} evaluations. Top 12 by ST:")
        for d in sr["indices"][:12]:
            print(f"  {d['param']:6s} S1={d['S1']:+.4f} ST={d['ST']:.4f} "
                  f"interaction={d['interaction']:+.4f}")
        gated = [d for d in sr["indices"]
                 if d["param"].split("_")[0] in ("E5", "E6", "E7", "C4", "C5")]
        print(f"  gated-constraint max ST: "
              f"{max(d['ST'] for d in gated):.4f} "
              f"({max(gated, key=lambda d: d['ST'])['param']})")

    print("\n=== Memo-informed robustness variants (central point) ===")
    results["memo_variants"] = []
    w, r, a = scenario("central")
    b0, ba0 = B_r_only(w, r), B_rxa(w, r, a)
    print(f"{'baseline (central)':64s} B={b0:+.4f}  Ba={ba0:+.4f}")
    for label, b, ba_ in memo_variants():
        print(f"{label:64s} B={b:+.4f}  Ba={ba_:+.4f}")
        results["memo_variants"].append({"variant": label, "B": round(b, 4),
                                         "Ba": round(ba_, 4)})

    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    np.save("mc_r.npy", mc_samples["r"][:50_000])
    np.save("mc_rxa.npy", mc_samples["rxa"][:50_000])
    print("\nWrote results.json, mc_r.npy, mc_rxa.npy")


if __name__ == "__main__":
    main()
