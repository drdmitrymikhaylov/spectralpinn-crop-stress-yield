"""Pins check 7 of README.md ("The canopy step under three treatments, with
the plot as the unit") to results/exp3_normalisation_check.json and
results/exp3_leaf_to_canopy.json.

Needs no dataset.   python -m pytest tests/test_canopy_normalisation.py
Run as a script it prints the table rows and the prose numbers.
"""

import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
README = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())


def load(name):
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


NC = load("exp3_normalisation_check.json")
E3 = load("exp3_leaf_to_canopy.json")
TREATMENTS = ("raw", "snv", "snv+brightness")
LABEL = {"raw": "raw", "snv": "SNV (published)", "snv+brightness": "SNV + brightness",
         "indices": "indices"}
CELLS = ("leaf to leaf", "canopy to canopy", "leaf to canopy",
         "leaf to canopy, standardised")
CELL_LABEL = {"leaf to leaf": "leaf → leaf", "canopy to canopy": "canopy → canopy",
              "leaf to canopy": "leaf → canopy",
              "leaf to canopy, standardised": "leaf → canopy, standardised"}
MINUS = "\u2212"


def cell(how, k):
    return NC["indices"][k] if how == "indices" else NC["full_spectrum"][how][k]


def num(v, nd):
    s = f"{abs(v):.{nd}f}"
    if float(s) == 0.0:
        return s
    return (MINUS if v < 0 else "") + s


def signed(v, nd=2):
    s = f"{abs(v):.{nd}f}"
    if float(s) == 0.0:
        return s
    return (MINUS if v < 0 else "+") + s


def ci(c, nd=2):
    return f"[{num(c[0], nd)}, {num(c[1], nd)}]"


def auc_cell(v):
    return f"{num(v['auc'], 3)} {ci(v['ci95_plot'])}"


def diff_cell(d):
    lo, hi = d["ci95_plot"]
    return f"{signed(d['diff'], 3)} [{signed(lo)}, {signed(hi)}], {100 * d['share_positive']:.0f} %"


def table_a():
    rows = []
    for k in CELLS:
        rows.append(f"| {CELL_LABEL[k]} | " + " | ".join(
            auc_cell(cell(h, k)) for h in TREATMENTS + ("indices",)) + " |")
    return rows


def table_b():
    rows = []
    for k in CELLS:
        f, i = cell("snv", k), cell("indices", k)
        rows.append(f"| {CELL_LABEL[k]} | {ci(f['ci95_spectrum'])} | {ci(f['ci95_plot'])} "
                    f"| {ci(i['ci95_spectrum'])} | {ci(i['ci95_plot'])} |")
    return rows


PAIRS = (("canopy to canopy - leaf to leaf", "canopy → canopy minus leaf → leaf"),
         ("canopy to canopy - leaf to canopy", "canopy → canopy minus leaf → canopy"),
         ("standardised - plain, leaf to canopy", "standardised minus plain, leaf → canopy"))


def table_c():
    rows = []
    for key, label in PAIRS:
        rows.append(f"| {label} | " + " | ".join(
            diff_cell(NC["paired"][f"{key}|{h}"]) for h in TREATMENTS + ("indices",)) + " |")
    return rows


def table_d():
    rows = []
    for k in CELLS:
        rows.append(f"| {CELL_LABEL[k]} | " + " | ".join(
            diff_cell(NC["paired"][f"{c}|{k}"]) for c in ("raw - snv", "indices - raw", "indices - snv")) + " |")
    return rows


def test_published_cells_reproduce():
    assert NC["config"]["max_deviation_from_stored"] < 3e-3
    for k in CELLS:
        for fname, how in (("full spectrum", "snv"), ("indices", "indices")):
            s, v = E3["cells"][f"{fname}|{k}"], cell(how, k)
            assert abs(v["auc"] - s["auc"]) < 3e-3
            assert max(abs(a - b) for a, b in zip(v["ci95_spectrum"], s["ci95"])) < 3e-3
            assert v["n"] == s["n"]
    for sc in ("leaf", "canopy"):
        a, b = NC["three_class"]["snv"][sc], E3["three_class"][sc]
        assert a["n"] == b["n"] and abs(a["accuracy"] - b["accuracy"]) < 1.5 / b["n"]
    assert NC["config"]["n_leaf"] == E3["config"]["n_leaf"] == 517
    assert NC["config"]["n_canopy"] == E3["config"]["n_canopy"] == 86


def test_units_and_brightness():
    for how in TREATMENTS + ("indices",):
        for k in CELLS:
            v = cell(how, k)
            assert v["n_plots"] == 12 and v["n_drought_plots"] == 6 and v["n_control_plots"] == 6
            assert v["n"] == (341 if k == "leaf to leaf" else 62)
    b = NC["config"]["brightness"]
    for sc in ("leaf", "canopy"):
        assert b[sc]["mean_R_drought"] > b[sc]["mean_R_control"]
        assert b[sc]["auc_mean_R_drought"] > 0.5
    assert round(b["canopy"]["auc_mean_R_drought"], 3) == 0.713
    assert round(b["leaf"]["auc_mean_R_drought"], 3) == 0.652
    assert round(b["canopy"]["mean_R_drought"], 3) == 0.244
    assert round(b["canopy"]["mean_R_control"], 3) == 0.219
    assert round(b["canopy"]["sd_of_mean_R"] / b["leaf"]["sd_of_mean_R"], 1) == 1.9


def test_paired_differences_are_what_they_say():
    P = NC["paired"]
    for key, d in P.items():
        comp, how = key.split("|")
        if comp.startswith("canopy to canopy - leaf to leaf"):
            a, b = cell(how, "canopy to canopy"), cell(how, "leaf to leaf")
        elif comp.startswith("canopy to canopy - leaf to canopy"):
            a, b = cell(how, "canopy to canopy"), cell(how, "leaf to canopy")
        elif comp.startswith("standardised"):
            a, b = cell(how, "leaf to canopy, standardised"), cell(how, "leaf to canopy")
        else:
            x, y = comp.split(" - ")
            a, b = cell(x, how), cell(y, how)
        assert abs(d["diff"] - (a["auc"] - b["auc"])) < 1e-9
        lo, hi = d["ci95_plot"]
        assert lo <= d["diff"] <= hi
        if lo > 0:
            assert d["share_positive"] >= 0.975
        if hi < 0:
            assert d["share_positive"] <= 0.025
        assert d["n_draws"] >= 1900


def test_the_claims():
    P = NC["paired"]
    # the full-spectrum transfer "at chance" is an SNV number
    assert cell("snv", "leaf to canopy")["auc"] < 0.53
    assert cell("raw", "leaf to canopy")["auc"] > 0.63
    d = P["raw - snv|leaf to canopy"]
    assert d["ci95_plot"][0] < 0 < d["ci95_plot"][1] and d["share_positive"] > 0.9
    # the indices are still ahead of either, clear of zero at the plot level
    for base in ("raw", "snv"):
        assert P[f"indices - {base}|leaf to canopy"]["ci95_plot"][0] > 0
    # "makes it worse": clear of zero under SNV only
    assert P["standardised - plain, leaf to canopy|snv"]["ci95_plot"][1] < 0
    assert P["standardised - plain, leaf to canopy|raw"]["ci95_plot"][1] > 0
    assert P["standardised - plain, leaf to canopy|snv+brightness"]["ci95_plot"][1] > 0
    # the standardised SNV cell's plot interval covers chance
    assert cell("snv", "leaf to canopy, standardised")["ci95_plot"][1] > 0.5
    # "canopy carries more than the leaf": clear of zero with the indices only
    assert P["canopy to canopy - leaf to leaf|indices"]["ci95_plot"][0] > 0
    for how in TREATMENTS:
        assert P[f"canopy to canopy - leaf to leaf|{how}"]["ci95_plot"][0] <= 0
    # the indices transfer at exactly their canopy-trained accuracy
    assert abs(P["canopy to canopy - leaf to canopy|indices"]["diff"]) < 5e-4
    # SNV costs the canopy model and the transferred model
    assert P["raw - snv|canopy to canopy"]["diff"] > 0.05
    assert P["raw - snv|leaf to canopy, standardised"]["ci95_plot"][0] > 0
    # three classes: nothing moves by more than 0.04
    for how in TREATMENTS:
        for sc in ("leaf", "canopy"):
            assert abs(NC["three_class"][how][sc]["accuracy"]
                       - NC["three_class"]["snv"][sc]["accuracy"]) < 0.04


def test_readme_tables():
    for row in table_a() + table_b() + table_c() + table_d():
        assert " ".join(row.split()) in README, row


def test_readme_prose():
    b = NC["config"]["brightness"]
    tc = NC["three_class"]
    anchors = [
        "12 plots (six droughted, six control)",
        f"{num(b['canopy']['mean_R_drought'], 3)} against {num(b['canopy']['mean_R_control'], 3)}",
        f"AUC {num(b['canopy']['auc_mean_R_drought'], 3)}",
        f"{num(b['leaf']['auc_mean_R_drought'], 3)} at the leaf",
        f"{num(cell('raw', 'leaf to canopy')['auc'], 3)} raw",
        f"{num(cell('raw', 'leaf to leaf')['auc'], 3)}",
        f"{signed(NC['paired']['raw - snv|leaf to canopy']['diff'], 3)}",
        f"{signed(NC['paired']['indices - raw|leaf to canopy']['diff'], 3)}",
        f"{signed(NC['paired']['standardised - plain, leaf to canopy|snv']['diff'], 3)}",
        f"{signed(NC['paired']['standardised - plain, leaf to canopy|raw']['diff'], 3)}",
        f"{signed(NC['paired']['canopy to canopy - leaf to leaf|indices']['diff'], 3)}",
        f"{signed(NC['paired']['canopy to canopy - leaf to leaf|snv']['diff'], 3)}",
        f"{100 * NC['paired']['canopy to canopy - leaf to leaf|snv']['share_positive']:.0f} % of plot draws",
        f"{signed(NC['paired']['raw - snv|canopy to canopy']['diff'], 3)}",
        f"{num(tc['raw']['leaf']['accuracy'], 3)} and {num(tc['raw']['canopy']['accuracy'], 3)} raw",
        f"{NC['config']['max_deviation_from_stored'] * 1000:.1f}e-3",
    ]
    for a in anchors:
        assert a in README, a


if __name__ == "__main__":
    for name, rows in (("A", table_a()), ("B", table_b()), ("C", table_c()), ("D", table_d())):
        print(f"table {name}")
        for r in rows:
            print(r)
        print()
    b = NC["config"]["brightness"]
    print("brightness", json.dumps(b, indent=0))
    print("max deviation", NC["config"]["max_deviation_from_stored"])
    print("three-class", json.dumps(NC["three_class"]))
    for k, v in NC["paired"].items():
        print(f"{k:55s} {diff_cell(v)}")
