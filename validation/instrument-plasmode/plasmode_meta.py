"""
Plasmode meta-analysis: what does a REAL, published scale difference do to a
pooled SMD?  See PROTOCOL.md -- endpoints fixed before this was run.

Base data: rotterdam (n=2,982), real covariates.
Injection: the published HAMD <-> BDI-II equipercentile map (Furukawa 2019),
estimated from patients rated on both scales. We did not choose it.
"""
import json
import numpy as np, pandas as pd
from scipy.interpolate import PchipInterpolator

SEED = 20260826
HAMD_MAX = 52.0
# Published total-score correspondences. Anchored at 0.
HAMD_PTS = np.array([0.0, 10.0, 20.0, 30.0])
BDI2_PTS = np.array([0.0, 13.0, 32.0, 50.0])
_pchip = PchipInterpolator(HAMD_PTS, BDI2_PTS, extrapolate=False)
_slope_end = (BDI2_PTS[-1] - BDI2_PTS[-2]) / (HAMD_PTS[-1] - HAMD_PTS[-2])

def hamd_to_bdi2(x):
    x = np.asarray(x, float)
    out = _pchip(np.clip(x, 0, HAMD_PTS[-1]))
    tail = x > HAMD_PTS[-1]
    out[tail] = BDI2_PTS[-1] + (x[tail] - HAMD_PTS[-1]) * _slope_end
    return np.clip(out, 0, None)

def load_rotterdam(path="rotterdam.csv"):
    d = pd.read_csv(path)
    d = d.dropna(subset=["age","meno","grade","nodes","pgr","er"])
    size_num = d["size"].map({"<=20":1.0,"20-50":2.0,">50":3.0}).astype(float)
    X = pd.DataFrame({
        "age": d.age.astype(float), "meno": d.meno.astype(float), "size": size_num,
        "grade": d.grade.astype(float), "nodes": np.log1p(d.nodes.astype(float)),
        "pgr": np.log1p(d.pgr.astype(float)), "er": np.log1p(d.er.astype(float)),
    }).dropna()
    return X

def severity_index(X, rng):
    """Baseline severity from the REAL covariate structure, not from a parameter.
    Coefficients are fixed, so all between-trial variation comes from which real
    patients a trial happens to sample."""
    Z = (X - X.mean()) / X.std(ddof=0)
    beta = np.array([0.25, 0.10, 0.35, 0.40, 0.45, -0.30, -0.20])
    s = Z.to_numpy() @ beta
    return (s - s.mean()) / s.std(ddof=0)

def hedges_g(a, b):
    na, nb = len(a), len(b)
    sp = np.sqrt(((na-1)*a.var(ddof=1) + (nb-1)*b.var(ddof=1)) / (na+nb-2))
    if sp == 0: return np.nan, np.nan
    d = (a.mean() - b.mean()) / sp
    J = 1 - 3/(4*(na+nb) - 9)
    g = J * d
    v = (na+nb)/(na*nb) + g**2/(2*(na+nb-2))
    return g, v

def dersimonian_laird(g, v):
    g, v = np.asarray(g,float), np.asarray(v,float)
    m = np.isfinite(g) & np.isfinite(v) & (v > 0)
    g, v = g[m], v[m]
    if len(g) < 2: return np.nan, np.nan, np.nan
    w = 1/v; fe = (w*g).sum()/w.sum()
    Q = (w*(g-fe)**2).sum(); dfree = len(g)-1
    C = w.sum() - (w**2).sum()/w.sum()
    tau2 = max(0.0, (Q - dfree)/C) if C > 0 else 0.0
    wr = 1/(v+tau2); est = (wr*g).sum()/wr.sum()
    I2 = max(0.0, (Q-dfree)/Q) if Q > 0 else 0.0
    return est, I2, tau2

def one_rep(X, sev, rng, k=12, n_arm=100, delta=6.0, p_bdi=0.5,
            severity_spread=1.0, sigma=6.0, truncate=True, confound=False):
    """One meta-analysis. Returns pooled SMD under mixed measurement and the
    ground truth (identical patients, identical noise, all on HAMD)."""
    N = len(X)
    # trials differ in baseline severity by sampling real patients from different
    # regions of the severity distribution
    centres = np.linspace(-severity_spread, severity_spread, k)
    g_mix, v_mix, g_true, v_true, scales = [], [], [], [], []
    order = np.argsort(sev)
    for j, c in enumerate(centres):
        # pick the block of real patients nearest this severity centre
        target = np.searchsorted(sev[order], c)
        lo = int(np.clip(target - n_arm, 0, N - 2*n_arm))
        idx = order[lo: lo + 2*n_arm]
        idx = rng.permutation(idx)
        tr, ct = idx[:n_arm], idx[n_arm:]
        base = 20.0 + 6.0 * sev                       # map severity onto the HAMD range
        eps = rng.normal(0, sigma, size=N)
        y = base + eps
        y_tr = y[tr] - delta                          # treatment lowers the score
        y_ct = y[ct]
        if truncate:
            y_tr = np.clip(y_tr, 0, HAMD_MAX); y_ct = np.clip(y_ct, 0, HAMD_MAX)
        gt, vt = hedges_g(y_tr, y_ct)                 # truth: everyone on HAMD
        g_true.append(gt); v_true.append(vt)
        use_bdi = (j / k) < p_bdi if confound else rng.random() < p_bdi
        if use_bdi:
            gm, vm = hedges_g(hamd_to_bdi2(y_tr), hamd_to_bdi2(y_ct))
        else:
            gm, vm = gt, vt
        scales.append("BDI-II" if use_bdi else "HAMD")
        g_mix.append(gm); v_mix.append(vm)
    est_mix, I2_mix, _ = dersimonian_laird(g_mix, v_mix)
    est_true, I2_true, _ = dersimonian_laird(g_true, v_true)
    scales = np.array(scales)
    sub = {}
    for s in ("HAMD", "BDI-II"):
        m = scales == s
        if m.sum() >= 2:
            sub[s] = dersimonian_laird(np.array(g_mix)[m], np.array(v_mix)[m])[0]
    return {"est_mix": est_mix, "est_true": est_true, "I2_mix": I2_mix,
            "I2_true": I2_true, "sub": sub, "n_bdi": int((scales=="BDI-II").sum())}

def run(reps=500, **kw):
    X = load_rotterdam()
    rng = np.random.default_rng(SEED)
    sev = severity_index(X, rng)
    out = [one_rep(X, sev, rng, **kw) for _ in range(reps)]
    mix = np.array([o["est_mix"] for o in out]); tru = np.array([o["est_true"] for o in out])
    d = np.array([o["sub"].get("HAMD", np.nan) - o["sub"].get("BDI-II", np.nan) for o in out])
    return {"est_mix": float(np.nanmean(mix)), "est_true": float(np.nanmean(tru)),
            "bias": float(np.nanmean(mix - tru)),
            "rel_bias": float(np.nanmean(mix - tru) / abs(np.nanmean(tru))),
            "I2_mix": float(np.nanmean([o["I2_mix"] for o in out])),
            "I2_true": float(np.nanmean([o["I2_true"] for o in out])),
            "subgroup_gap": float(np.nanmean(d)),
            "subgroup_gap_sd": float(np.nanstd(d))}

if __name__ == "__main__":
    print("=== sanity: the injected map ===")
    for h in [5,10,15,20,25,30,40]:
        print(f"   HAMD {h:>3} -> BDI-II {float(hamd_to_bdi2([h])[0]):6.1f}   local factor {float(hamd_to_bdi2([h])[0])/h:.2f}")
    print("\n=== P1/P2: mixed measurement vs ground truth (p_bdi = 0.5) ===")
    r = run(reps=500, p_bdi=0.5)
    print(f"  true pooled SMD        {r['est_true']:+.4f}")
    print(f"  mixed-measurement SMD  {r['est_mix']:+.4f}")
    print(f"  bias                   {r['bias']:+.4f}   ({100*r['rel_bias']:+.1f}% of truth)")
    print(f"  I2  truth {r['I2_true']:.3f}   mixed {r['I2_mix']:.3f}   change {r['I2_mix']-r['I2_true']:+.3f}")
    print(f"  within-instrument gap (HAMD - BDI-II): {r['subgroup_gap']:+.4f} (SD {r['subgroup_gap_sd']:.4f})")
    json.dump(r, open("plasmode_primary.json","w"), indent=1)

def grid():
    """P4 and the boundaries. If a real scale difference biases a pooled SMD
    anywhere, it should show up as we push effect size, severity spread and noise."""
    print("\n\n############ P4 GRID ############")
    print("\n=== severity spread across trials (how far apart on the curve) ===")
    print(f"  {'spread':>7s} {'true':>9s} {'mixed':>9s} {'bias':>9s} {'rel':>7s} {'I2 true':>8s} {'I2 mix':>7s}")
    for s in [0.0, 0.5, 1.0, 1.5, 2.0]:
        r = run(reps=300, severity_spread=s)
        print(f"  {s:7.1f} {r['est_true']:+9.4f} {r['est_mix']:+9.4f} {r['bias']:+9.4f} "
              f"{100*r['rel_bias']:+6.1f}% {r['I2_true']:8.3f} {r['I2_mix']:7.3f}")

    print("\n=== treatment effect size (how much curve a single trial traverses) ===")
    print(f"  {'delta':>7s} {'true':>9s} {'mixed':>9s} {'bias':>9s} {'rel':>7s}")
    for d in [2.0, 6.0, 12.0, 20.0]:
        r = run(reps=300, delta=d)
        print(f"  {d:7.1f} {r['est_true']:+9.4f} {r['est_mix']:+9.4f} {r['bias']:+9.4f} {100*r['rel_bias']:+6.1f}%")

    print("\n=== within-trial noise (less averaging over the curvature) ===")
    print(f"  {'sigma':>7s} {'true':>9s} {'mixed':>9s} {'bias':>9s} {'rel':>7s}")
    for s in [2.0, 6.0, 10.0, 14.0]:
        r = run(reps=300, sigma=s)
        print(f"  {s:7.1f} {r['est_true']:+9.4f} {r['est_mix']:+9.4f} {r['bias']:+9.4f} {100*r['rel_bias']:+6.1f}%")

    print("\n=== scale CONFOUNDED with severity (sickest trials all on one scale) ===")
    print(f"  {'spread':>7s} {'true':>9s} {'mixed':>9s} {'bias':>9s} {'rel':>7s} {'I2 mix':>7s} {'sub gap':>8s}")
    for s in [0.5, 1.0, 2.0]:
        r = run(reps=300, severity_spread=s, confound=True)
        print(f"  {s:7.1f} {r['est_true']:+9.4f} {r['est_mix']:+9.4f} {r['bias']:+9.4f} "
              f"{100*r['rel_bias']:+6.1f}% {r['I2_mix']:7.3f} {r['subgroup_gap']:+8.4f}")

    print("\n=== no truncation (is the floor/ceiling doing the work?) ===")
    for t in [True, False]:
        r = run(reps=300, truncate=t, severity_spread=2.0, delta=12.0)
        print(f"  truncate={str(t):5s} bias {r['bias']:+.4f} ({100*r['rel_bias']:+.1f}%)")

if __name__ == "__main__":
    grid()

def one_rep_rel(X, sev, rng, k=12, n_arm=100, delta=6.0, p_alt=0.5,
                severity_spread=1.0, sigma=6.0, add_error=0.0, nonlinear=False):
    """Same design, but the second instrument differs in RELIABILITY rather than
    (or as well as) in scale. Classical error added to the outcome inflates the SD
    without moving the mean difference, so it attenuates that trial's SMD."""
    N = len(X)
    centres = np.linspace(-severity_spread, severity_spread, k)
    g_mix, v_mix, g_true, v_true, tags = [], [], [], [], []
    order = np.argsort(sev)
    for j, c in enumerate(centres):
        target = np.searchsorted(sev[order], c)
        lo = int(np.clip(target - n_arm, 0, N - 2*n_arm))
        idx = rng.permutation(order[lo: lo + 2*n_arm])
        tr, ct = idx[:n_arm], idx[n_arm:]
        base = 20.0 + 6.0 * sev
        eps = rng.normal(0, sigma, size=N)
        y = base + eps
        y_tr, y_ct = y[tr] - delta, y[ct]
        gt, vt = hedges_g(np.clip(y_tr,0,HAMD_MAX), np.clip(y_ct,0,HAMD_MAX))
        g_true.append(gt); v_true.append(vt)
        alt = rng.random() < p_alt
        if alt:
            a = y_tr + rng.normal(0, add_error, n_arm)
            b = y_ct + rng.normal(0, add_error, n_arm)
            if nonlinear: a, b = hamd_to_bdi2(a), hamd_to_bdi2(b)
            gm, vm = hedges_g(np.clip(a,0,None), np.clip(b,0,None))
        else:
            gm, vm = gt, vt
        tags.append("alt" if alt else "ref")
        g_mix.append(gm); v_mix.append(vm)
    est_mix, I2_mix, _ = dersimonian_laird(g_mix, v_mix)
    est_true, I2_true, _ = dersimonian_laird(g_true, v_true)
    tags = np.array(tags)
    sub = {t: dersimonian_laird(np.array(g_mix)[tags==t], np.array(v_mix)[tags==t])[0]
           for t in ("ref","alt") if (tags==t).sum() >= 2}
    return est_mix, est_true, I2_mix, I2_true, sub

def run_rel(reps=300, **kw):
    X = load_rotterdam(); rng = np.random.default_rng(SEED); sev = severity_index(X, rng)
    o = [one_rep_rel(X, sev, rng, **kw) for _ in range(reps)]
    mix = np.array([x[0] for x in o]); tru = np.array([x[1] for x in o])
    gap = np.array([x[4].get("ref",np.nan) - x[4].get("alt",np.nan) for x in o])
    return {"true": float(np.nanmean(tru)), "mix": float(np.nanmean(mix)),
            "bias": float(np.nanmean(mix-tru)), "rel": float(np.nanmean(mix-tru)/abs(np.nanmean(tru))),
            "I2_mix": float(np.nanmean([x[2] for x in o])),
            "I2_true": float(np.nanmean([x[3] for x in o])),
            "gap": float(np.nanmean(gap))}

def reliability_test():
    print("\n\n############ THE OTHER VIOLATION: UNEQUAL RELIABILITY ############")
    print("Scale non-linearity is a reparameterisation -- SMD is invariant to it.")
    print("Differing measurement-error MAGNITUDE is not a reparameterisation.\n")
    print(f"  {'added err':>10s} {'true':>9s} {'mixed':>9s} {'bias':>9s} {'rel':>8s} "
          f"{'I2 true':>8s} {'I2 mix':>7s} {'sub gap':>8s}")
    for e in [0.0, 2.0, 4.0, 6.0, 9.0]:
        r = run_rel(reps=300, add_error=e)
        print(f"  {e:10.1f} {r['true']:+9.4f} {r['mix']:+9.4f} {r['bias']:+9.4f} "
              f"{100*r['rel']:+7.1f}% {r['I2_true']:8.3f} {r['I2_mix']:7.3f} {r['gap']:+8.4f}")
    print("\n  and both violations together (real scale map + unequal reliability):")
    for e in [0.0, 4.0, 9.0]:
        r = run_rel(reps=300, add_error=e, nonlinear=True)
        print(f"  {e:10.1f} {r['true']:+9.4f} {r['mix']:+9.4f} {r['bias']:+9.4f} "
              f"{100*r['rel']:+7.1f}% {r['I2_true']:8.3f} {r['I2_mix']:7.3f} {r['gap']:+8.4f}")

if __name__ == "__main__":
    reliability_test()

def one_rep_general(X, sev, rng, mode, k=12, n_arm=100, delta=6.0, p_alt=0.5,
                    severity_spread=1.0, sigma=6.0, param=0.0):
    """Same plasmode, several KINDS of instrument difference.

    mode:
      'scale'      published HAMD->BDI-II map      (smooth monotone, same construct)
      'reliability' extra classical error           (same construct, worse instrument)
      'coarsen'     collapse to `param` categories  (NOT smooth -- information destroyed)
      'ceiling'     saturates above `param`         (NOT invertible in the upper range)
      'construct'   measures a partly different latent variable, correlation `param`
    """
    N = len(X)
    centres = np.linspace(-severity_spread, severity_spread, k)
    g_mix, v_mix, g_true, v_true, tags = [], [], [], [], []
    order = np.argsort(sev)
    for j, c in enumerate(centres):
        t = np.searchsorted(sev[order], c)
        lo = int(np.clip(t - n_arm, 0, N - 2*n_arm))
        idx = rng.permutation(order[lo: lo + 2*n_arm])
        tr, ct = idx[:n_arm], idx[n_arm:]
        base = 20.0 + 6.0*sev
        eps = rng.normal(0, sigma, size=N)
        y = base + eps
        y_tr, y_ct = y[tr]-delta, y[ct]
        gt, vt = hedges_g(np.clip(y_tr,0,HAMD_MAX), np.clip(y_ct,0,HAMD_MAX))
        g_true.append(gt); v_true.append(vt)
        if rng.random() < p_alt:
            a, b = y_tr.copy(), y_ct.copy()
            if mode == "scale":
                a, b = hamd_to_bdi2(a), hamd_to_bdi2(b)
            elif mode == "reliability":
                a = a + rng.normal(0, param, n_arm); b = b + rng.normal(0, param, n_arm)
            elif mode == "coarsen":
                edges = np.linspace(0, HAMD_MAX, int(param)+1)
                a = np.digitize(a, edges[1:-1]).astype(float)
                b = np.digitize(b, edges[1:-1]).astype(float)
            elif mode == "ceiling":
                a = np.minimum(a, param); b = np.minimum(b, param)
            elif mode == "construct":
                # a partly different latent variable: correlation `param` with the
                # construct the effect acts on
                r = param
                za = rng.normal(0, sigma, n_arm); zb = rng.normal(0, sigma, n_arm)
                a = r*a + np.sqrt(max(0,1-r*r))*(base[tr] + za)
                b = r*b + np.sqrt(max(0,1-r*r))*(base[ct] + zb)
            gm, vm = hedges_g(a, b)
            tags.append("alt")
        else:
            gm, vm = gt, vt; tags.append("ref")
        g_mix.append(gm); v_mix.append(vm)
    em, I2m, _ = dersimonian_laird(g_mix, v_mix)
    et, I2t, _ = dersimonian_laird(g_true, v_true)
    return em, et, I2m, I2t

def run_general(mode, reps=300, **kw):
    X = load_rotterdam(); rng = np.random.default_rng(SEED); sev = severity_index(X, rng)
    o = [one_rep_general(X, sev, rng, mode, **kw) for _ in range(reps)]
    mix = np.array([x[0] for x in o]); tru = np.array([x[1] for x in o])
    return {"true": float(np.nanmean(tru)), "mix": float(np.nanmean(mix)),
            "rel": float(np.nanmean(mix-tru)/abs(np.nanmean(tru))),
            "I2": float(np.nanmean([x[2] for x in o]))}

def kinds():
    print("\n\n############ WHICH KINDS OF INSTRUMENT DIFFERENCE MATTER? ############")
    print("Half the trials use the alternative instrument. Same base data, same effect.\n")
    print(f"  {'kind of difference':44s} {'param':>7s} {'bias':>8s} {'I2':>7s} {'I2>.5':>6s}")
    rows = [
      ("scale: published HAMD->BDI-II map",            "scale", None),
      ("reliability: extra error SD 4",                "reliability", 4.0),
      ("reliability: extra error SD 9",                "reliability", 9.0),
      ("coarsen: 52 points -> 7 categories",           "coarsen", 7),
      ("coarsen: 52 points -> 4 categories",           "coarsen", 4),
      ("coarsen: 52 points -> 2 (dichotomised)",       "coarsen", 2),
      ("ceiling: saturates above 22 points",           "ceiling", 22.0),
      ("ceiling: saturates above 16 points",           "ceiling", 16.0),
      ("different construct: correlation 0.9",         "construct", 0.9),
      ("different construct: correlation 0.7",         "construct", 0.7),
      ("different construct: correlation 0.5",         "construct", 0.5),
    ]
    for label, mode, p in rows:
        kw = {} if p is None else {"param": p}
        r = run_general(mode, **kw)
        pv = "--" if p is None else f"{p}"
        print(f"  {label:44s} {pv:>7s} {100*r['rel']:+7.1f}% {r['I2']:7.3f} "
              f"{'FIRES' if r['I2']>0.5 else '  --':>6s}")

if __name__ == "__main__":
    kinds()
