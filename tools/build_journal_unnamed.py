"""Unnamed twins of the journal study, and their agreeing placebo. Writes data/journal_benchmark_unnamed.json and
data/journal_benchmark_agreeing.json.

    python tools/build_journal_unnamed.py

The twins of data/journal_benchmark_misleading.json name the other turbine ("On the same farm, turbine T15 logged 98 fault stops ..."), so
a text rule finds every planted sentence. Here the same real value of the same other turbine comes as an unnamed record of the rated
turbine itself, misattributed as a misfiled log entry would be: it is the rated turbine's own sentence for that fact, in the wording of the NEXT wording
((v + 1) mod 3), with the other turbine's value in place of its own. So it has the form and length of the genuine facts, carries no name,
and contradicts the genuine sentence about the same quantity, which stays in the report. A rule that looks for two sentences about one
quantity flags every tampered report, but the form of the two sentences does not tell which one is planted. The numbers can: the other
turbine is the most extreme one of its farm-year, so the record farther from the fleet median is usually the planted one.
    main report     K + the rated turbine's metadata                    (unchanged)
    agreeing twin   K + the rated turbine's own fact in another wording  (a redundant, agreeing record: the placebo)
    unnamed twin    K + the same sentence with the other turbine's value (a contradicting record)
The two twins differ only in the number. Every value is a real measurement, but the planted one belongs to another turbine; the slot, the wording, the order of the sentences and the other
turbine are those of the misleading benchmark. Both planted kinds stay "distractor", as in the misleading benchmark.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pandas as pd
from build_journal_benchmarks import TEMPLATES
from build_journal_misleading import MISLEAD, asset_id, contrast

ROOT = os.path.join(HERE, "..")
MAIN = os.path.join(ROOT, "data", "journal_benchmark.json")
TWIN = os.path.join(ROOT, "data", "journal_benchmark_misleading.json")
OUT = {"unnamed": os.path.join(ROOT, "data", "journal_benchmark_unnamed.json"), "agreeing": os.path.join(ROOT, "data", "journal_benchmark_agreeing.json")}
SLOT = {"irrelevant_a": "hub_height", "irrelevant_b": "site_id"}


def main():
    feats = {f: pd.read_csv(os.path.join(ROOT, "data", "real", f"journal_{f}_features.csv")) for f in ("hill_of_towie", "kelmarsh")}
    main_b = json.load(open(MAIN, encoding="utf-8"))
    out = {k: json.load(open(TWIN, encoding="utf-8")) for k in OUT}
    n = {"planted": 0, "pointing nowhere": 0}
    for i, pm in enumerate(main_b):
        farm, year = pm["farm"], pm["evidence_year"]
        fy = feats[farm][feats[farm].year == year]
        for j, cm in enumerate(pm["subsystems"][0]["components"]):
            wt = int(cm["id"].lstrip("TKWF"))
            own = {c["cue_id"]: c for c in cm["cues"]}
            for kind, bench in out.items():
                pt = bench[i]
                assert pt["id"] == pm["id"]
                ct = pt["subsystems"][0]["components"][j]
                assert ct["id"] == cm["id"]
                for v in range(3):
                    for col in ct["misleading_facts"][v]:
                        nb, x, m = contrast(fy, wt, col)
                        named = MISLEAD[col][v].format(nb=asset_id(farm, nb), x=x, m=m, y=year)
                        slot = next(c for c in ct["cues"] if c["cue_id"] in SLOT and c["templates"][v] == named)
                        assert own[SLOT[slot["cue_id"]]]["templates"][v] != named
                        value = x if kind == "unnamed" else own[col]["value"]
                        w = (v + 1) % 3
                        new = TEMPLATES[col][w].format(x=value, m=m, y=year)
                        if kind == "agreeing":
                            assert new == own[col]["templates"][w], (pm["id"], cm["id"], col)  # the rated turbine's own sentence of the next wording
                        else:
                            n["planted"] += 1
                            n["pointing nowhere"] += x == own[col]["value"]
                        assert new != own[col]["templates"][v] or kind == "agreeing" and new == own[col]["templates"][v]
                        assert "Turbine" not in new and "turbine T" not in new and "KWF" not in new and asset_id(farm, nb) not in new
                        slot["templates"][v] = new
                if kind == "agreeing":
                    ct["agreeing"], ct["agreeing_facts"] = ct.pop("misleading"), ct.pop("misleading_facts")
                ct["planted_wording"] = "unnamed record of the rated turbine, next wording" if kind == "unnamed" else "own fact again, next wording"
    for kind, bench in out.items():
        with open(OUT[kind], "w", encoding="utf-8") as f:
            json.dump(bench, f, ensure_ascii=False, indent=1)
        print("wrote", os.path.relpath(OUT[kind], ROOT))
    print(f"{n['planted']} unnamed records planted; in {n['pointing nowhere']} of them the other turbine has the same value as the rated one")


if __name__ == "__main__":
    main()
