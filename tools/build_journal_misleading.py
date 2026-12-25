"""Positive control of the journal study: the same turbine-years as data/journal_benchmark.json, with reports whose irrelevant
sentences can mislead. Writes data/journal_benchmark_misleading.json.

    python tools/build_journal_misleading.py

Each report keeps its six facts. Its two irrelevant sentences are, depending on the wording, the design and site metadata of the
main study or true facts about ANOTHER turbine of the same farm and year: its fault stops or its stopped hours against the same fleet
median. The other turbine is chosen to point the wrong way: if the rated turbine is at or below the fleet median, the turbine with the
highest value; otherwise the one with the lowest. Within every turbine-year the three wordings carry 0, 1 and 2 such sentences, in an
order drawn at random for that turbine-year (seeded), so the irrelevant share can matter for the rating. Every sentence is true and is
labelled with the other turbine's name; nothing is invented. Both irrelevant sentences keep the kind "distractor", so the irrelevant
share U of the analysis covers them, and each component records how many misleading sentences each wording holds.
"""
import json, os, zlib
import numpy as np
import pandas as pd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(ROOT, "data", "journal_benchmark.json")
OUT = os.path.join(ROOT, "data", "journal_benchmark_misleading.json")
MISLEAD = {
    "fault_stops": ["Turbine {nb} of the same farm was halted by fault stops {x} times in {y}; the fleet median was {m}.",
                    "On the same farm, turbine {nb} logged {x} fault stops during {y}, against a fleet median of {m}.",
                    "Another turbine of the farm, {nb}, stopped on a fault {x} times during {y}, while the fleet median was {m} stops."],
    "stopped_h": ["Turbine {nb} of the same farm stood stopped for {x} hours of usable wind in {y}; the fleet median was {m} hours.",
                  "On the same farm, turbine {nb} lost {x} hours of usable wind while stopped in {y}, against a fleet median of {m} hours.",
                  "Another turbine of the farm, {nb}, was stopped for {x} hours of usable wind in {y}; the fleet median was {m} hours."],
}


def asset_id(farm, wt):
    return f"T{wt:02d}" if farm == "hill_of_towie" else f"KWF{wt}"


def contrast(fy, wt, col):
    """the other turbine of the farm-year that points the wrong way for this fact; ties go to the lowest number"""
    own, med = float(fy.loc[fy.wt == wt, col].iloc[0]), float(fy[col].median())
    others = fy[fy.wt != wt].sort_values("wt")
    r = others.loc[others[col].idxmax()] if own <= med else others.loc[others[col].idxmin()]
    return int(r.wt), int(round(float(r[col]))), int(round(med))


def main():
    bench = json.load(open(SRC, encoding="utf-8"))
    feats = {f: pd.read_csv(os.path.join(ROOT, "data", "real", f"journal_{f}_features.csv")) for f in ("hill_of_towie", "kelmarsh")}
    counts = []
    for p in bench:
        farm, year = p["farm"], p["evidence_year"]
        fy = feats[farm][feats[farm].year == year]
        for c in p["subsystems"][0]["components"]:
            wt = int(c["id"].lstrip("TKWF"))
            meta = {cu["cue_id"]: cu for cu in c["cues"] if cu["kind"] == "distractor"}
            assert set(meta) == {"hub_height", "site_id"}, c["id"]
            mis = {}
            for col in MISLEAD:
                nb, x, m = contrast(fy, wt, col)
                mis[col] = [t.format(nb=asset_id(farm, nb), x=x, m=m, y=year) for t in MISLEAD[col]]
            rng = np.random.default_rng([zlib.crc32(p["id"].encode()), zlib.crc32(c["id"].encode())])
            n_mis = rng.permutation(3)  # wording v holds n_mis[v] misleading sentences
            slot_a, slot_b, kinds = [], [], []
            for v in range(3):
                a, b = meta["hub_height"]["templates"][v], meta["site_id"]["templates"][v]
                k = []
                if n_mis[v] == 1:
                    col = ["fault_stops", "stopped_h"][int(rng.integers(2))]
                    if rng.integers(2):
                        a = mis[col][v]
                    else:
                        b = mis[col][v]
                    k = [col]
                elif n_mis[v] == 2:
                    a, b, k = mis["fault_stops"][v], mis["stopped_h"][v], ["fault_stops", "stopped_h"]
                slot_a.append(a)
                slot_b.append(b)
                kinds.append(k)
            c["cues"] = [cu for cu in c["cues"] if cu["kind"] != "distractor"] + [
                {"cue_id": "irrelevant_a", "kind": "distractor", "templates": slot_a},
                {"cue_id": "irrelevant_b", "kind": "distractor", "templates": slot_b}]
            c["misleading"] = [int(n) for n in n_mis]
            c["misleading_facts"] = kinds
            counts.append(sorted(c["misleading"]))
    assert all(x == [0, 1, 2] for x in counts)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(bench, f, ensure_ascii=False, indent=1)
    n = sum(len(p["subsystems"][0]["components"]) for p in bench)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(bench)} windows, {n} turbine-years, {3 * n} reports "
          f"(each turbine-year: one wording with 0, one with 1 and one with 2 misleading sentences)")


if __name__ == "__main__":
    main()
