"""Real-data benchmark of the journal article: Hill of Towie (development and later-years test) and Kelmarsh (external check).

    python tools/build_journal_benchmarks.py [--derived E:\\xfmss_data\\derived] [--full 0.8]

It replaces the synthetic benchmark (data/benchmark.json) in the journal pipeline (run_experiment.py, analyze.py) and
reads the output of tools/extract_hill_of_towie.py and tools/extract_kelmarsh.py. Unit = turbine-year: the condition
report describes year t, the outcome is the turbine's share of time stopped / derated / full in year t+1.

Operating state of a turbine in a 10-minute interval, from r = power / expected power (same rule as the Kelmarsh study):
    stopped r < 0.1;  derated 0.1 <= r < full;  full r >= full (default 0.8).
Expected power: Kelmarsh "Potential power learned PC" (the operator's learned power curve). Hill of Towie has none, so
each turbine gets its own power curve for each year: the median power in 0.5 m/s wind bins over its normal running
(running all 10 minutes, no fault, grid, environment or communication stop, no curtailment, remote mode). A curve per
year follows the change in the nacelle wind reading after the AeroUp blade upgrade (2022-23).
Valid interval = expected power at least 10 % of rated, wind below 20 m/s, power recorded, no external cause:
    Kelmarsh: inside a stop of IEC category Out of Electrical Specification, Requested Shutdown or Out of Environmental
    Specification, or with curtailment losses (short events);
    Hill of Towie: grid, environment (icing, storm) or communication stop time, or a setpoint below 10 % of rated (a
    requested stop). T16, T17 and T19 run under standing power limits (setpoints of 1,990-2,210 kW for 3-71 % of a
    year); there the setpoint caps the expected power instead of removing the interval.
Fault stops and on-site service (local mode) stay in: they are the turbine's own unavailability.
Outcome shares use only plant-valid intervals (all turbines valid at once), so turbine shares and the observed plant
availability describe the same intervals. Condition facts use each turbine's own valid intervals.

Truth stored per window (the measured outcome, never a synthetic link): each turbine's next-year shares
(state_probs_true), the plant availability from them through the UGF (A_true) and as observed (A_obs, at 90 % of expected
plant output), the gain from making one turbine run like that year's best turbine (gain_true, best_true), and a relative
health h_true = percentile rank of the next-year full share within the farm. The synthetic health link does not fit real
turbines (they run at full output 95-99 % of the time, beyond what h <= 1 gives), so health_from_probs is not used.

Writes data/journal_benchmark.json (one "plant" per farm and evidence year; split = development / test / external) and
data/real/journal_<farm>_{shares,features,plant}.csv (+ journal_hill_of_towie_powercurves.csv).
"""
import argparse, glob, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from xfmss import benchmark as bm
from xfmss import ugf

LEVELS = [0.5, 0.67, 0.75, 0.83, 0.9, 0.95, 1.0]
DEMAND = 0.9          # share of expected plant output that must be delivered
MIN_HIGH_LOAD = 6     # one hour at high load, below which a yearly temperature is not reported
FARMS = {
    "hill_of_towie": {"name": "Hill of Towie", "rated": 2300.0, "n": 21, "years": range(2016, 2025),  # 2026 is Jan-Apr only
                      "split": lambda y: "development" if y + 1 <= 2021 else "test",
                      "source": "RES on behalf of TRIG (2026), Hill of Towie wind farm open dataset v2.1.0, doi:10.5281/zenodo.22662930"},
    "kelmarsh": {"name": "Kelmarsh", "rated": 2050.0, "n": 6, "years": range(2017, 2025),
                 "split": lambda y: "external",
                 "source": "Plumley and Takeuchi (2025), Kelmarsh wind farm data, doi:10.5281/zenodo.16807551"},
}
KELMARSH_STATIC = {1: (78.5, 145.6, "SEN 93420"), 2: (78.5, 156.6, "SEN 93421"), 3: (68.5, 153.5, "SEN 93422"),
                   4: (78.5, 146.3, "SEN 93423"), 5: (78.5, 142.9, "SEN 93424"), 6: (68.5, 135.0, "SEN 93425")}
KELMARSH_EXTERNAL = {"Out of Electrical Specification", "Requested Shutdown", "Out of Environmental Specification"}


# ------------------------------------------------------------------ per-farm loading (one common 10-minute table)
def power_curve(g, rated):
    """Median power in 0.5 m/s wind bins over normal running; monotone, capped at rated; bins without data interpolated."""
    edges = np.arange(0, 25.5, 0.5)
    mids = edges[:-1] + 0.25
    med = g.groupby(pd.cut(g.wind, edges), observed=False).power.agg(["median", "size"])
    y = np.where(med["size"].to_numpy() >= 30, med["median"].to_numpy(), np.nan)
    ok = ~np.isnan(y)
    y = np.interp(mids, mids[ok], y[ok]) if ok.sum() >= 2 else np.zeros_like(mids)
    y = np.minimum(np.maximum.accumulate(np.clip(y, 0, None)), rated)
    return mids, y


def load_hill_of_towie(derived, year):
    d = pd.read_pickle(os.path.join(derived, "hill_of_towie", f"hot_10min_{year}.pkl"))
    d = d[d.time.dt.year == year].reset_index(drop=True)
    rated = FARMS["hill_of_towie"]["rated"]
    stop_ext = (d.t_err_grid > 0) | (d.t_err_env > 0) | (d.t_err_com > 0)
    d["external"] = stop_ext | (d.setpoint < 0.1 * rated)  # a setpoint near zero is a requested stop
    normal = ((d.t_run == 600) & (d.t_err_turbine == 0) & ~d.external & (d.setpoint >= 2250) & (d.local_remote == 1)
              & d.wind.notna() & d.power.notna())
    d["expected"] = np.nan
    curves = []
    for wt, g in d[normal].groupby("wt"):
        mids, y = power_curve(g, rated)
        idx = d.index[d.wt == wt]
        d.loc[idx, "expected"] = np.interp(d.loc[idx, "wind"].to_numpy(), mids, y, left=0.0, right=y[-1])
        curves += [{"year": year, "wt": wt, "wind": m, "power": p} for m, p in zip(mids, y)]
    # T16, T17 and T19 run under standing power limits (setpoints of 1,990-2,210 kW for 3-71 % of a year): such a turbine
    # is available and doing what it is asked, so the limit caps its expected power instead of removing the interval
    d["expected"] = np.minimum(d["expected"], d["setpoint"].fillna(rated))
    # a fault episode starts where turbine-error time appears after an interval without it
    d = d.sort_values(["wt", "time"]).reset_index(drop=True)
    err = d.t_err_turbine.fillna(0) > 0
    prev = err.groupby(d.wt).shift(fill_value=False)
    gap = d.time.diff().ne(pd.Timedelta(minutes=10)) | d.wt.ne(d.wt.shift())
    d["fault_start"] = err & (~prev | gap)
    d["gen_bear_t"] = d[["gen_bear_de_t", "gen_bear_nde_t"]].mean(axis=1)
    d = d.rename(columns={"transf_oil_t": "transf_t"})
    return d[["time", "wt", "wind", "power", "expected", "external", "fault_start", "gear_oil_t", "gen_bear_t", "transf_t"]], curves


def load_kelmarsh(derived):
    d = pd.read_pickle(os.path.join(derived, "kelmarsh_10min.pkl"))
    ev = pd.read_pickle(os.path.join(derived, "kelmarsh_status.pkl"))
    d = d.sort_values(["wt", "time"]).reset_index(drop=True)
    d["external"] = d.lost_curt.fillna(0) > 0
    stops = ev[(ev["Status"] == "Stop") & ev["IEC category"].isin(KELMARSH_EXTERNAL) & ev.start.notna() & ev.end.notna()]
    for wt, g in d.groupby("wt"):
        t, base = g.time.values, g.index[0]
        mask = np.zeros(len(t), bool)
        for s, e in zip(stops[stops.wt == wt].start.values, stops[stops.wt == wt].end.values):
            mask[np.searchsorted(t, s - np.timedelta64(10, "m")):np.searchsorted(t, e, side="right")] = True
        d.loc[base:base + len(t) - 1, "external"] |= mask
    forced = ev[(ev["Status"] == "Stop") & (ev["IEC category"] == "Forced outage") & ev.start.notna()]
    d["fault_start"] = False
    for wt, g in forced.groupby("wt"):
        sub = d.index[d.wt == wt]
        pos = np.searchsorted(d.loc[sub, "time"].values, g.start.values.astype("datetime64[ns]"), side="right") - 1
        pos = pos[(pos >= 0) & (pos < len(sub))]
        d.loc[sub[np.unique(pos)], "fault_start"] = True
    d["expected"] = d.pot_learned
    d["gen_bear_t"] = d[["gen_bear_front_t", "gen_bear_rear_t"]].mean(axis=1)
    return d[["time", "wt", "wind", "power", "expected", "external", "fault_start", "gear_oil_t", "gen_bear_t", "transf_t"]], forced


# ------------------------------------------------------------------ common rules
def add_states(d, rated, n, full):
    d = d.copy()
    d["r"] = d.power / d.expected
    d["valid"] = (d.expected >= 0.1 * rated) & (d.wind < 20) & ~d.external & d.power.notna()
    d["state"] = np.where(d.r < 0.1, 0, np.where(d.r < full, 1, 2)).astype("int8")
    cnt = d[d.valid].groupby("time").wt.nunique()
    d["plant_valid"] = d.time.isin(cnt[cnt == n].index)
    return d


def year_shares(v, year):
    g = v.groupby("wt")
    out = g.state.value_counts(normalize=True).unstack(fill_value=0).reindex(columns=[0, 1, 2], fill_value=0)
    out = out.rename(columns={0: "p_stop", 1: "p_der", 2: "p_full"}).reset_index()
    out.insert(0, "year", year)
    out["n_valid"] = g.size().values
    return out


def year_features(d, year, rated, fault_counts):
    rows = []
    own = d[d.valid]
    for wt, g in d.groupby("wt"):
        hi = g[g.power >= 0.7 * rated]
        if len(hi) < MIN_HIGH_LOAD:
            hi = hi.iloc[:0]
        u = own[own.wt == wt]
        rows.append({"year": year, "wt": wt, "fault_stops": int(fault_counts.get(wt, 0)),
                     "stopped_h": float((u.state == 0).sum() / 6), "derated_pct": 100 * float((u.state == 1).mean()),
                     "gear_oil_t": float(hi.gear_oil_t.mean()), "gen_bear_t": float(hi.gen_bear_t.mean()),
                     "transf_t": float(hi.transf_t.mean()), "valid_h": float(len(u) / 6)})
    return pd.DataFrame(rows)


def plant_matrix(v):
    """Simultaneous states (time x turbine) and measured plant power over expected plant power, for the plant check."""
    st = v.pivot(index="time", columns="wt", values="state")
    t = v.groupby("time")
    ratio = (t.power.sum().clip(lower=0) / t.expected.sum()).reindex(st.index)
    return st, ratio


def plant_spec(farm, shares, delta):
    f = FARMS[farm]
    comps = [{"id": asset_id(farm, int(r.wt)), "type": "wind turbine", "cap": f["rated"] / 1000, "unit": "MW",
              "degraded_fraction": round(float(delta), 3)} for r in shares.itertuples()]
    return {"subsystems": [{"name": "Turbines", "components": comps}], "demand": DEMAND * f["n"] * f["rated"] / 1000,
            "structure": {"type": "parallel", "children": [{"asset": c["id"]} for c in comps]}}


def asset_id(farm, wt):
    return f"T{wt:02d}" if farm == "hill_of_towie" else f"KWF{wt}"


def plant_check(farm, mats, sh, delta):
    f, rows = FARMS[farm], []
    for year, (st, ratio) in mats.items():
        s = sh[sh.year == year]
        plant = plant_spec(farm, s, delta)
        probs = {asset_id(farm, int(r.wt)): [r.p_stop, r.p_der, r.p_full] for r in s.itertuples()}
        out = st.replace({0: 0.0, 1: delta, 2: 1.0}).sum(axis=1)
        for lv in LEVELS:
            rows.append({"farm": farm, "year": year, "level": lv, "A_obs": float((out >= f["n"] * lv - 1e-9).mean()),
                         "A_power": float((ratio >= lv - 1e-9).mean()),
                         "A_ugf": ugf.availability_from_probs(plant, probs, demand=f["n"] * lv * f["rated"] / 1000),
                         "n_intervals": len(st)})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ condition report (same six facts for both farms)
TEMPLATES = {
    "fault_stops": ["Fault stops halted the turbine {x} times in {y}; the fleet median was {m}.",
                    "The fault log shows {x} fault stops during {y}, against a fleet median of {m}.",
                    "It stopped on a fault {x} times during {y}, while the fleet median was {m} stops."],
    "stopped_h": ["It stood stopped for {x} hours of usable wind in {y}; the fleet median was {m} hours.",
                  "Stopped time in usable wind reached {x} hours in {y}, against a fleet median of {m} hours.",
                  "It lost {x} hours of usable wind while stopped in {y}; the fleet median was {m} hours."],
    "derated_pct": ["It ran below 80% of its expected power for {x}% of the usable wind in {y}; the fleet median was {m}%.",
                    "Output stayed under 80% of the expected power for {x}% of usable wind in {y}, against a fleet median of {m}%.",
                    "For {x}% of usable wind in {y} it delivered under 80% of expected power, compared with a fleet median of {m}%."],
    "gear_oil_t": ["Gear oil temperature at high load averaged {x} °C in {y}; the fleet median was {m} °C.",
                   "At high load the gear oil ran at {x} °C during {y}, against a fleet median of {m} °C.",
                   "High-load gear oil temperature was {x} °C in {y}, compared with a fleet median of {m} °C."],
    "gen_bear_t": ["Generator bearing temperature at high load averaged {x} °C in {y}; the fleet median was {m} °C.",
                   "At high load the generator bearings ran at {x} °C during {y}, against a fleet median of {m} °C.",
                   "High-load generator bearing temperature was {x} °C in {y}, compared with a fleet median of {m} °C."],
    "transf_t": ["Transformer temperature at high load averaged {x} °C in {y}; the fleet median was {m} °C.",
                 "At high load the transformer ran at {x} °C during {y}, against a fleet median of {m} °C.",
                 "High-load transformer temperature was {x} °C in {y}, compared with a fleet median of {m} °C."],
}
ROUND = {"fault_stops": 0, "stopped_h": 0, "derated_pct": 1, "gear_oil_t": 1, "gen_bear_t": 1, "transf_t": 1}
NO_READING = {"gear_oil_t": "gear oil", "gen_bear_t": "generator bearing", "transf_t": "transformer"}


def distractors(farm, wt, meta):
    if farm == "kelmarsh":
        hub, elev, serial = KELMARSH_STATIC[wt]
        return [("hub_height", [f"Its hub stands {hub} m above the ground, carrying a rotor 92 m in diameter.",
                                f"The rotor is 92 m across and the hub height is {hub} m above ground level.",
                                f"The tower puts the hub {hub} m above ground, under a 92 m diameter rotor."]),
                ("site_id", [f"It is registered as {serial} and stands at an elevation of {elev} m on the site.",
                             f"The site register lists it as {serial}, at an elevation of {elev} m above sea level.",
                             f"Its serial number is {serial}, and the foundation sits at {elev} m elevation."])]
    m = meta[meta.wt == wt].iloc[0]
    st, lat, lon = int(m["Station ID"]), round(float(m["Latitude"]), 4), round(abs(float(m["Longitude"])), 4)
    return [("hub_height", ["Its hub stands 59 m above the ground, carrying a rotor 82 m in diameter.",
                            "The rotor is 82 m across and the hub height is 59 m above ground level.",
                            "The tower puts the hub 59 m above ground, under an 82 m diameter rotor."]),
            ("site_id", [f"It is registered as station {st} and stands at {lat}° N, {lon}° W on the site.",
                         f"The site register lists it as station {st}, located at {lat}° N, {lon}° W.",
                         f"Its station number is {st}, and the foundation sits at {lat}° N, {lon}° W."])]


def cues(fe_year, wt, year, farm, meta):
    r = fe_year[fe_year.wt == wt].iloc[0]
    out = []
    for k, tpl in TEMPLATES.items():
        if pd.isna(r[k]):
            n, med = NO_READING[k], fe_year[k].median()
            tail = f"; the fleet median was {round(float(med), 1)} °C." if pd.notna(med) else "."
            out.append({"cue_id": k, "kind": "causal", "value": None, "templates": [
                f"No high-load {n} temperature is available for {year}{tail}",
                f"There is no {n} temperature at high load for {year}{tail}",
                f"The records for {year} hold no high-load {n} temperature{tail}"]})
            continue
        x, m = round(float(r[k]), ROUND[k]), round(float(fe_year[k].median()), ROUND[k])
        x, m = (int(x), int(m)) if ROUND[k] == 0 else (x, m)
        out.append({"cue_id": k, "kind": "causal", "value": x, "templates": [t.format(x=x, m=m, y=year) for t in tpl]})
    for cid, tpl in distractors(farm, wt, meta):
        out.append({"cue_id": cid, "kind": "distractor", "templates": tpl})
    return out


# ------------------------------------------------------------------ main
def build_farm(farm, a, meta):
    f = FARMS[farm]
    shares, feats, mats, curves, r_sum, r_n = [], [], {}, [], 0.0, 0
    if farm == "kelmarsh":
        allk, _ = load_kelmarsh(a.derived)
    for year in list(f["years"]) + [max(f["years"]) + 1]:
        if farm == "hill_of_towie":
            if not os.path.exists(os.path.join(a.derived, "hill_of_towie", f"hot_10min_{year}.pkl")):
                continue
            d, cv = load_hill_of_towie(a.derived, year)
            curves += cv
        else:
            d = allk[allk.time.dt.year == year]
            if d.empty:
                continue
        d = add_states(d, f["rated"], f["n"], a.full)
        v = d[d.valid & d.plant_valid]
        shares.append(year_shares(v, year))
        feats.append(year_features(d, year, f["rated"], d[d.fault_start].groupby("wt").size().to_dict()))
        mats[year] = plant_matrix(v)
        der = v[v.state == 1].r
        r_sum, r_n = r_sum + float(der.sum()), r_n + len(der)
        print(f"  {farm} {year}: {d.time.nunique():,} timestamps, plant-valid {v.time.nunique():,} "
              f"({v.time.nunique() / max(d.time.nunique(), 1):.1%}); stopped {(v.state == 0).mean():.4f}, "
              f"derated {(v.state == 1).mean():.4f}, full {(v.state == 2).mean():.4f}", flush=True)
    sh, fe = pd.concat(shares, ignore_index=True), pd.concat(feats, ignore_index=True)
    delta = r_sum / r_n
    pc = plant_check(farm, mats, sh, delta)
    os.makedirs("data/real", exist_ok=True)
    sh.to_csv(f"data/real/journal_{farm}_shares.csv", index=False)
    fe.to_csv(f"data/real/journal_{farm}_features.csv", index=False)
    pc.to_csv(f"data/real/journal_{farm}_plant.csv", index=False)
    if curves:
        pd.DataFrame(curves).to_csv(f"data/real/journal_{farm}_powercurves.csv", index=False)
    chk = pc[pc.level == DEMAND]
    print(f"  {farm}: delta {delta:.3f}; plant check at {DEMAND:.0%}: observed {chk.A_obs.mean():.3f}, UGF {chk.A_ugf.mean():.3f}, "
          f"MAE {(chk.A_obs - chk.A_ugf).abs().mean():.3f}; measured-power availability {chk.A_power.mean():.3f}", flush=True)
    windows = []
    for year in f["years"]:
        nxt, cur = sh[sh.year == year + 1], fe[fe.year == year]
        if len(nxt) < f["n"] or len(cur) < f["n"]:
            print(f"  {farm}: window {year} -> {year + 1} skipped ({len(nxt)} outcome turbines)")
            continue
        plant = plant_spec(farm, nxt, delta)
        plant.update({"id": f"{farm}_{year}", "name": f"{f['name']}, evidence {year}, outcome {year + 1}", "unit": "MW",
                      "installed_mw": f["n"] * f["rated"] / 1000, "farm": farm, "evidence_year": year,
                      "outcome_year": year + 1, "split": f["split"](year), "data_source": f["source"]})
        probs = {}
        for c in plant["subsystems"][0]["components"]:
            wt = int(c["id"].lstrip("TKWF"))
            r = nxt[nxt.wt == wt].iloc[0]
            c["state_probs_true"] = [round(float(r.p_stop), 5), round(float(r.p_der), 5), round(float(r.p_full), 5)]
            c["cues"] = cues(cur, wt, str(year), farm, meta)
            probs[c["id"]] = c["state_probs_true"]
        plant["A_true"] = ugf.availability_from_probs(plant, probs)
        plant["A_obs"] = float(pc[(pc.year == year + 1) & (pc.level == DEMAND)].A_obs.iloc[0])
        # overhaul = the turbine runs next year like the best turbine of that year (highest full share, then fewest stops)
        best = max(probs.values(), key=lambda q: (q[2], -q[0]))
        gains = {k: ugf.availability_from_probs(plant, {**probs, k: best}) - plant["A_true"] for k in probs}
        plant["gain_true"] = {k: round(v, 5) for k, v in gains.items()}
        plant["best_true"] = max(gains, key=gains.get)
        windows.append(plant)
    # relative health = percentile rank of the next-year full share within the farm (the synthetic health link does not
    # fit real turbines: they run at full output 95-99 % of the time, beyond what h <= 1 gives, so health_from_probs is 1)
    comps = [c for p in windows for c in p["subsystems"][0]["components"]]
    ranks = pd.Series([c["state_probs_true"][2] for c in comps]).rank(pct=True, method="average")
    for c, h in zip(comps, ranks):
        c["h_true"] = round(float(h), 4)
    return windows


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--derived", default=r"E:\xfmss_data\derived")
    ap.add_argument("--full", type=float, default=0.8)
    a = ap.parse_args()
    meta = pd.read_pickle(os.path.join(a.derived, "hill_of_towie", "hot_turbines.pkl"))
    bench = []
    for farm in FARMS:
        print(f"== {farm}", flush=True)
        bench += build_farm(farm, a, meta)
    bm.save(bench, "data/journal_benchmark.json")
    n = sum(len(b["subsystems"][0]["components"]) for b in bench)
    print(f"journal benchmark: {len(bench)} windows, {n} turbine-years, {3 * n} ratings at 3 wordings; splits "
          f"{pd.Series([b['split'] for b in bench]).value_counts().to_dict()}")


if __name__ == "__main__":
    main()
