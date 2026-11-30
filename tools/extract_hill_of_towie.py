"""Step 1 of the Hill of Towie case study: read the raw Zenodo zips once and keep what the study needs.

    python tools/extract_hill_of_towie.py [--src E:\\xfmss_data\\hill_of_towie]
                                          [--out E:\\xfmss_data\\derived\\hill_of_towie] [--workers 2]

For each year it reads, straight from the zip and month by month, the five 10-minute tables the study uses (turbine,
grid, temperature, pressure and status-flag tables), keeps the selected signals, joins them per turbine and time
and saves hot_10min_<year>.pkl. It also writes the alarm log (hot_alarms.pkl), the operator-log downtime
(hot_shutdown.pkl) and the turbine list with the AeroUp upgrade dates (hot_turbines.pkl and .csv).

Conventions (see Hill_of_Towie_data_dictionary.md):
- the Siemens SCADA stamps the END of each 10-minute period; here `time` is the START (stamp minus 10 minutes),
  as in Kelmarsh and in ShutdownDuration.csv; all times are UTC;
- turbines are numbered wt = 1..21 (T01..T21), from StationId = 2304509 + wt;
- a signal missing from a month's file is kept as an empty column (a few fields appear or vanish between years).
The yearly files are not joined into one table: 11.6 million rows do not fit in memory next to other work.
"""
import argparse, glob, os, re, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
import pandas as pd

STATION0 = 2304509
# table -> {output name: raw column}; names checked against the 2016, 2019, 2022, 2025 and 2026 files
SIGNALS = {
    "tblSCTurbine": {"wind": "wtc_AcWindSp_mean", "wind_pri": "wtc_PrWindSp_mean", "wind_sec": "wtc_SeWindSp_mean",
                     "gen_rpm": "wtc_GenRpm_mean", "pitch_a": "wtc_PitcPosA_mean", "setpoint": "wtc_PowerRef_endvalue",
                     "oper_state": "wtc_WTOperSt_endvalue", "boost_ava": "wtc_BoostAva_mean",
                     "boost_act": "wtc_BoostAct_mean"},
    "tblSCTurGrid": {"power": "wtc_ActPower_mean", "power_min": "wtc_ActPower_min", "power_max": "wtc_ActPower_max"},
    "tblSCTurTemp": {"ambient_t": "wtc_AmbieTmp_mean", "nacelle_t": "wtc_NacelTmp_mean", "hub_t": "wtc_HubTemp_mean",
                     "gear_oil_t": "wtc_GeOilTmp_mean", "gbx_hs_gen_t": "wtc_HSGenTmp_mean",
                     "gbx_hs_rot_t": "wtc_HSRotTmp_mean", "gbx_ims_gen_t": "wtc_IMSGenTm_mean",
                     "gbx_ims_rot_t": "wtc_IMSRotTm_mean", "gen_bear_nde_t": "wtc_GenBeGTm_mean",
                     "gen_bear_de_t": "wtc_GenBeRTm_mean", "gen_wind_u_t": "wtc_Gen1U1Tm_mean",
                     "gen_wind_v_t": "wtc_Gen1V1Tm_mean", "gen_wind_w_t": "wtc_Gen1W1Tm_mean",
                     "main_bear_t": "wtc_MainBTmp_mean", "hyd_oil_t": "wtc_HydOilTm_mean",
                     "transf_oil_t": "wtc_TraOilTF_mean", "transf_room_t": "wtc_TraRooTF_mean",
                     "conv_water_t": "wtc_ConvWTmp_mean"},
    "tblSCTurPress": {"gear_oil_p": "wtc_GearPres_mean", "brake_p": "wtc_BrakPres_mean", "hyd_p": "wtc_HydPress_mean"},
    "tblSCTurFlag": {"t_run": "wtc_ScInOper_timeon", "t_ready": "wtc_ScReToOp_timeon",
                     "t_err_turbine": "wtc_ScTurSto_timeon", "t_err_grid": "wtc_ScGrdSto_timeon",
                     "t_err_env": "wtc_ScEnvSto_timeon", "t_err_com": "wtc_ScComSto_timeon",
                     "t_wind_ok": "wtc_ScWindIR_timeon", "t_brake": "wtc_ScBrakOp_timeon",
                     "alarm_code": "wtc_AlarmCde_endvalue", "op_code": "wtc_OpCode_endvalue",
                     "local_remote": "wtc_LocRemSt_endvalue"},  # wtc_Turbstat_endvalue is always empty
}
ORDER = ["time", "wt"] + [k for t in SIGNALS.values() for k in t]


def read_table(z, name, mapping):
    """One monthly table -> (time, wt, signals), times moved to the start of the period, duplicates dropped."""
    with z.open(name) as f:
        cols = list(pd.read_csv(f, nrows=0).columns)
    present = {raw: out for out, raw in mapping.items() if raw in cols}
    with z.open(name) as f:
        d = pd.read_csv(f, usecols=["TimeStamp", "StationId"] + list(present), low_memory=False)
    d = d.rename(columns=present)
    for c in present.values():
        d[c] = pd.to_numeric(d[c], errors="coerce").astype("float32")
    d["time"] = pd.to_datetime(d.pop("TimeStamp"), format="%Y-%m-%d %H:%M:%S", errors="coerce") - pd.Timedelta(minutes=10)
    d["wt"] = pd.to_numeric(d.pop("StationId"), errors="coerce") - STATION0  # float: other stations may be far off
    keep = d["wt"].between(1, 21) & d["time"].notna()
    bad = int((~keep).sum())
    d = d[keep].copy()
    d["wt"] = d["wt"].astype("int8")
    dup = int(d.duplicated(["time", "wt"]).sum())
    d = d.drop_duplicates(["time", "wt"], keep="first")
    for out in mapping:
        if out not in d.columns:
            d[out] = pd.Series(float("nan"), index=d.index, dtype="float32")
    return d, len(present), bad, dup


def extract_year(args):
    zp, out = args
    year = os.path.basename(zp)[:4]
    target = os.path.join(out, f"hot_10min_{year}.pkl")
    if os.path.exists(target):
        return f"{year}: already extracted"
    z = zipfile.ZipFile(zp)
    months = sorted({m.group(1) for n in z.namelist() if (m := re.search(r"_(\d{4}_\d{2})\.csv$", n))})
    parts, notes = [], []
    for mon in months:
        merged = None
        for table, mapping in SIGNALS.items():
            name = next((n for n in z.namelist() if os.path.basename(n) == f"{table}_{mon}.csv"), None)
            if name is None:
                notes.append(f"{mon} {table} missing")
                continue
            d, found, bad, dup = read_table(z, name, mapping)
            if found < len(mapping):
                notes.append(f"{mon} {table}: {found}/{len(mapping)} signals present")
            if bad or dup:
                notes.append(f"{mon} {table}: {bad} rows with bad time/turbine, {dup} duplicates dropped")
            merged = d if merged is None else merged.merge(d, on=["time", "wt"], how="outer")
        parts.append(merged)
    # the last 10 minutes of each month are in two monthly files (identical values): keep one
    df = (pd.concat(parts, ignore_index=True)[ORDER].sort_values(["wt", "time"], ignore_index=True)
          .drop_duplicates(["wt", "time"], keep="first", ignore_index=True))
    df["wt"] = df["wt"].astype("int8")
    df.to_pickle(target)
    per_wt = df.groupby("wt").size()
    miss = {c: f"{df[c].isna().mean():.1%}" for c in ["wind", "power", "gear_oil_t", "gen_bear_de_t", "t_run"]}
    # signals that are present in some months only (schema changes) are listed once, not per month
    partial = sorted({re.sub(r"^\d{4}_\d{2} ", "", n) for n in notes if "signals present" in n})
    other = [n for n in notes if "signals present" not in n]
    return (f"{year}: {len(df):,} rows, {df['time'].min()} to {df['time'].max()}, rows per turbine "
            f"{per_wt.min():,}-{per_wt.max():,}; missing {miss}"
            + (f"\n      partial tables: {partial}" if partial else "")
            + (f"\n      notes: {other[:8]}{' ...' if len(other) > 8 else ''}" if other else ""))


def alarms(src, out):
    parts = []
    for zp in sorted(glob.glob(os.path.join(src, "20[0-9][0-9].zip"))):
        z = zipfile.ZipFile(zp)
        for n in sorted(n for n in z.namelist() if os.path.basename(n).startswith("tblAlarmLog_")):
            with z.open(n) as f:
                parts.append(pd.read_csv(f, dtype=str))
    a = pd.concat(parts, ignore_index=True).drop_duplicates()
    station = pd.to_numeric(a["StationNr"], errors="coerce")
    turbine = (station - STATION0).between(1, 21)
    others = station[~turbine].value_counts().head(5).to_dict()
    a = a[turbine]
    a = pd.DataFrame({"on": pd.to_datetime(a["TimeOn"], errors="coerce"),
                      "off": pd.to_datetime(a["TimeOff"], errors="coerce"),
                      "wt": (station[turbine] - STATION0).astype("int8"),
                      "code": pd.to_numeric(a["Alarmcode"], errors="coerce").astype("Int32")})
    a = a.sort_values(["wt", "on"], ignore_index=True)
    a.to_pickle(os.path.join(out, "hot_alarms.pkl"))
    open_ = a["off"].isna().mean()
    return (f"alarms: {len(a):,} turbine rows, {a['code'].nunique()} distinct codes, {a['on'].min()} to {a['on'].max()}; "
            f"{open_:.1%} have no end time; {int((~turbine).sum()):,} rows from other stations set aside "
            f"(most frequent station numbers: {others})")


def shutdown(src, out):
    with zipfile.ZipFile(os.path.join(src, "Hill_of_Towie_ShutdownDuration.zip")) as z:
        name = next(n for n in z.namelist() if n.endswith(".csv"))
        with z.open(name) as f:
            s = pd.read_csv(f)
    s = pd.DataFrame({"time": pd.to_datetime(s["TimeStamp_StartFormat"], utc=True).dt.tz_localize(None),
                      "wt": s["TurbineName"].str.extract(r"T(\d+)", expand=False).astype("int8"),
                      "down_s": pd.to_numeric(s["ShutdownDuration"], errors="coerce").astype("float32")})
    s = s.sort_values(["wt", "time"], ignore_index=True)
    s.to_pickle(os.path.join(out, "hot_shutdown.pkl"))
    return (f"shutdown: {len(s):,} rows, {s['time'].min()} to {s['time'].max()}; "
            f"{(s['down_s'] > 0).mean():.2%} of intervals with downtime")


def turbines(src, out):
    meta = pd.read_csv(os.path.join(src, "Hill_of_Towie_turbine_metadata.csv"), encoding="utf-8-sig")
    up = pd.read_csv(os.path.join(src, "Hill_of_Towie_AeroUp_install_dates.csv"), encoding="utf-8-sig")
    t = meta.merge(up, left_on="Turbine Name", right_on="Turbine", how="left").drop(columns=["Turbine"])
    t.insert(0, "wt", t["Turbine Name"].str.extract(r"T(\d+)", expand=False).astype(int))
    t.to_pickle(os.path.join(out, "hot_turbines.pkl"))
    t.to_csv(os.path.join(out, "hot_turbines.csv"), index=False)
    return f"turbines: {len(t)} with metadata, {t['First date of AeroUp works'].notna().sum()} with AeroUp dates"


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=r"E:\xfmss_data\hill_of_towie")
    ap.add_argument("--out", default=r"E:\xfmss_data\derived\hill_of_towie")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    print(turbines(a.src, a.out), flush=True)
    print(shutdown(a.src, a.out), flush=True)
    print(alarms(a.src, a.out), flush=True)
    years = sorted(glob.glob(os.path.join(a.src, "20[0-9][0-9].zip")))
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        for msg in pool.map(extract_year, [(zp, a.out) for zp in years]):
            print(msg, flush=True)
    print("EXTRACTION COMPLETE", flush=True)


if __name__ == "__main__":
    main()
