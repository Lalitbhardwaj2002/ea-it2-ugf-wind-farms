"""Neutral twins of the journal study: the same turbine-years and wordings as data/journal_benchmark_misleading.json, with every
misleading fact replaced by harmless metadata of the SAME other turbine. Writes data/journal_benchmark_neutral.json.

    python tools/build_journal_neutral.py

A misleading fact stands where the main report has the hub height and rotor diameter (irrelevant_a) or the station or serial number with
the position or elevation (irrelevant_b). The neutral sentence names the same other turbine in the same opening words as the misleading
fact and then gives that turbine's own value of the metadata that stood there. So the three reports of a wording differ only here:
    main report    metadata of the rated turbine
    neutral twin   the same kind of metadata of another turbine       (effect of naming another turbine)
    twin           fault stops or stopped hours of that other turbine  (adds the effect of the misleading content)
Every sentence is true. Nothing else changes, not even the order of the sentences.
"""
import json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MAIN = os.path.join(ROOT, "data", "journal_benchmark.json")
TWIN = os.path.join(ROOT, "data", "journal_benchmark_misleading.json")
OUT = os.path.join(ROOT, "data", "journal_benchmark_neutral.json")
NAME = re.compile(r"^(?:Turbine|On the same farm, turbine|Another turbine of the farm,) (T\d\d|KWF\d)\b")
OPEN = ["Turbine {nb} of the same farm", "On the same farm, turbine {nb}", "Another turbine of the farm, {nb},"]
HUB = ["{o} has its hub {hub} m above the ground and carries a rotor {rotor} m in diameter.",
       "{o} has a rotor {rotor} m across and a hub height of {hub} m above ground level.",
       "{o} has its hub {hub} m above ground, under {art} {rotor} m diameter rotor."]
SITE = {"hill_of_towie": ["{o} is registered as station {reg} and stands at {place} on the site.",
                          "{o} is listed as station {reg}, located at {place}.",
                          "{o} has the station number {reg}, and its foundation sits at {place}."],
        "kelmarsh": ["{o} is registered as {reg} and stands at an elevation of {place} m on the site.",
                     "{o} is listed as {reg}, at an elevation of {place} m above sea level.",
                     "{o} has the serial number {reg}, and its foundation sits at {place} m elevation."]}


def metadata(comp, farm):
    """the metadata of one turbine, read from its own sentences in the main benchmark"""
    t = {c["cue_id"]: c["templates"][0] for c in comp["cues"] if c["kind"] == "distractor"}
    hub, rotor = re.fullmatch(r"Its hub stands ([\d.]+) m above the ground, carrying a rotor (\d+) m in diameter\.", t["hub_height"]).groups()
    if farm == "kelmarsh":
        reg, place = re.fullmatch(r"It is registered as (SEN \d+) and stands at an elevation of ([\d.]+) m on the site\.", t["site_id"]).groups()
    else:
        reg, place = re.fullmatch(r"It is registered as station (\d+) and stands at (.+) on the site\.", t["site_id"]).groups()
    return {"hub": hub, "rotor": rotor, "art": "an" if rotor.startswith("8") else "a", "reg": reg, "place": place}


def main():
    main_b, twin_b = (json.load(open(p, encoding="utf-8")) for p in (MAIN, TWIN))
    n = 0
    for pm, pt in zip(main_b, twin_b):
        assert pm["id"] == pt["id"]
        farm = pm["farm"]
        meta = {c["id"]: metadata(c, farm) for c in pm["subsystems"][0]["components"]}
        for cm, ct in zip(pm["subsystems"][0]["components"], pt["subsystems"][0]["components"]):
            own = {c["cue_id"]: c["templates"] for c in cm["cues"]}
            for cue, src, tpl in (("irrelevant_a", "hub_height", HUB), ("irrelevant_b", "site_id", SITE[farm])):
                c = next(x for x in ct["cues"] if x["cue_id"] == cue)
                for v in range(3):
                    if c["templates"][v] == own[src][v]:
                        continue  # this wording keeps the metadata of the rated turbine
                    nb = NAME.match(c["templates"][v]).group(1)
                    assert nb != cm["id"]
                    c["templates"][v] = tpl[v].format(o=OPEN[v].format(nb=nb), **meta[nb])
                    n += 1
            ct["neutral"] = ct.pop("misleading")
            ct.pop("misleading_facts")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(twin_b, f, ensure_ascii=False, indent=1)
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {n} neutral sentences")


if __name__ == "__main__":
    main()
