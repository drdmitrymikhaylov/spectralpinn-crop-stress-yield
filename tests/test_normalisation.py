"""Pins check 6 of README.md ("The cascade under four normalisations") to
results/normalisation_check.json and results/exp2_sensor_cascade.json.

Needs no dataset.   python -m pytest tests/test_normalisation.py
"""

import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
README = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())


def load(name):
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


NC = load("normalisation_check.json")
E2 = load("exp2_sensor_cascade.json")
CK = load("readme_checks.json")["sensor_gains"]
C, G = NC["cells"], NC["gains_over_five_band"]
TREATMENTS = ("published", "raw", "snv", "snv+brightness")
SENSORS = ("field spectroradiometer", "drone hyperspectral (VNIR)", "drone hyperspectral + SWIR",
           "multispectral 5-band", "multispectral + 1610 nm", "multispectral + PRI pair",
           "multispectral + PRI + SWIR", "RGB")
TARGETS = ("water stress", "heat")
BASE = "multispectral 5-band"


def cell(how, s, t):
    return C[f"{how}|{s}|{t}"]


def test_published_treatment_reproduces_exp2():
    assert NC["config"]["seeds"] == [100, 101, 102, 103, 104] and NC["config"]["n"] == E2["config"]["n"] == 735
    worst = 0.0
    for s in SENSORS:
        for t in TARGETS:
            worst = max(worst, abs(cell("published", s, t)["auc"] - E2["cells"][f"{s}|{t}"]["auc"]))
            assert round(cell("published", s, t)["auc"], 3) == round(E2["cells"][f"{s}|{t}"]["auc"], 3)
    assert worst < 1e-4 and abs(worst - NC["config"]["max_deviation_from_stored_exp2"]) < 1e-12
    assert "reproduces the table above to 2·10⁻⁵ in AUC" in README


def test_feature_counts_follow_the_treatment():
    for s in SENSORS:
        n = cell("raw", s, "heat")["n_bands"]
        assert cell("raw", s, "heat")["n_features"] == n
        assert cell("snv", s, "heat")["n_features"] == n
        assert cell("snv+brightness", s, "heat")["n_features"] == n + 2
        assert cell("published", s, "heat")["n_features"] == n
    assert cell("published", "RGB", "heat")["n_bands"] == 3
    # RGB raw is the published RGB; every other instrument's published cell is its SNV cell
    for t in TARGETS:
        assert cell("published", "RGB", t)["per_draw"] == cell("raw", "RGB", t)["per_draw"]
        for s in SENSORS[:-1]:
            assert cell("published", s, t)["per_draw"] == cell("snv", s, t)["per_draw"]


def test_cells_as_printed():
    want = {  # instrument: (drought under the four treatments, heat under the four treatments)
        "field spectroradiometer": ((0.881, 0.905, 0.881, 0.895), (0.982, 0.981, 0.982, 0.982)),
        "drone hyperspectral (VNIR)": ((0.831, 0.851, 0.831, 0.847), (0.906, 0.916, 0.906, 0.914)),
        "drone hyperspectral + SWIR": ((0.839, 0.882, 0.839, 0.858), (0.958, 0.963, 0.958, 0.958)),
        "multispectral 5-band": ((0.817, 0.819, 0.817, 0.823), (0.694, 0.716, 0.694, 0.704)),
        "multispectral + 1610 nm": ((0.839, 0.830, 0.839, 0.831), (0.684, 0.732, 0.684, 0.717)),
        "multispectral + PRI pair": ((0.828, 0.822, 0.828, 0.839), (0.803, 0.769, 0.803, 0.808)),
        "multispectral + PRI + SWIR": ((0.845, 0.830, 0.845, 0.842), (0.789, 0.775, 0.789, 0.802)),
        "RGB": ((0.802, 0.802, 0.558, 0.798), (0.725, 0.725, 0.569, 0.724)),
    }
    for s, (w, h) in want.items():
        for how, ww, hh in zip(TREATMENTS, w, h):
            assert round(cell(how, s, "water stress")["auc"], 3) == ww, (s, how)
            assert round(cell(how, s, "heat")["auc"], 3) == hh, (s, how)
    assert "| RGB | 0.802 | 0.802 | 0.558 | 0.798 | 0.725 | 0.725 | 0.569 | 0.724 |" in README
    assert "| multispectral + 531/570 pair | 0.828 | 0.822 | 0.828 | 0.839 | 0.803 | 0.769 | 0.803 | 0.808 |" in README


def test_gains_use_the_check5_convention_and_reproduce_it():
    for key, g in G.items():
        how, label, t = key.split("|")
        s = {"one band at 1610 nm": "multispectral + 1610 nm", "narrow pair at 531 and 570 nm": "multispectral + PRI pair",
             "both additions": "multispectral + PRI + SWIR", "RGB instead": "RGB"}[label]
        a, b = cell(how, s, t), cell(how, BASE, t)
        assert abs(g["gain"] - (a["auc"] - b["auc"])) < 1e-12
        assert abs(g["sd_of_difference"] - math.hypot(a["auc_sd"], b["auc_sd"])) < 1e-12
        assert abs(g["gain_in_sd"] - g["gain"] / g["sd_of_difference"]) < 1e-9
    # the published column is check 5
    for label, ck in (("one band at 1610 nm", "multispectral + 1610 nm"), ("narrow pair at 531 and 570 nm", "multispectral + PRI pair")):
        for t in TARGETS:
            assert abs(G[f"published|{label}|{t}"]["gain"] - CK[f"{ck}|{t}"]["gain"]) < 1e-4
            assert round(G[f"published|{label}|{t}"]["gain_in_sd"], 1) == round(CK[f"{ck}|{t}"]["in_sd"], 1)
    assert abs(G["published|RGB instead|heat"]["gain"] - CK["RGB minus 5-band|heat"]["gain"]) < 1e-4


def test_gains_table_as_printed():
    def fmt(how, label, t):
        g = G[f"{how}|{label}|{t}"]
        return "%+.3f (%.1f sd)" % (g["gain"], g["gain_in_sd"])
    rows = {
        "one band at 1610 nm": ("+0.023 (3.2 sd)", "+0.011 (1.4 sd)", "+0.008 (1.3 sd)", "-0.011 (-1.0 sd)", "+0.016 (1.5 sd)", "+0.013 (1.1 sd)"),
        "narrow pair at 531 and 570 nm": ("+0.011 (1.4 sd)", "+0.003 (0.4 sd)", "+0.015 (2.1 sd)", "+0.109 (10.7 sd)", "+0.054 (4.9 sd)", "+0.103 (9.6 sd)"),
        "both additions": ("+0.029 (4.2 sd)", "+0.011 (1.4 sd)", "+0.019 (3.2 sd)", "+0.095 (5.9 sd)", "+0.060 (4.7 sd)", "+0.098 (7.0 sd)"),
        "RGB instead": ("-0.015 (-2.2 sd)", "-0.017 (-2.2 sd)", "-0.025 (-3.0 sd)", "+0.030 (3.0 sd)", "+0.009 (1.0 sd)", "+0.020 (2.0 sd)"),
    }
    for label, want in rows.items():
        got = tuple(fmt(h, label, t) for t in TARGETS for h in ("published", "raw", "snv+brightness"))
        assert got == want, (label, got)
        assert "| %s | %s |" % (label, " | ".join(want).replace("-", "−")) in README


def test_the_four_readings():
    # heat: the PRI pair buys heat under every treatment but RGB-SNV is excluded; half size raw
    for how in ("published", "raw", "snv+brightness"):
        assert G[f"{how}|narrow pair at 531 and 570 nm|heat"]["gain_in_sd"] > 4.5
    assert round(G["raw|narrow pair at 531 and 570 nm|heat"]["gain"] / G["published|narrow pair at 531 and 570 nm|heat"]["gain"], 1) == 0.5
    assert round(cell("raw", BASE, "heat")["auc"] - cell("published", BASE, "heat")["auc"], 3) == 0.021
    assert round(cell("published", "multispectral + PRI pair", "heat")["auc"] - cell("raw", "multispectral + PRI pair", "heat")["auc"], 3) == 0.034
    # drought: the 1610 nm gain is not clear of noise like for like, and the order with the pair reverses
    for how in ("raw", "snv+brightness"):
        assert abs(G[f"{how}|one band at 1610 nm|water stress"]["gain_in_sd"]) < 2
        assert abs(G[f"{how}|one band at 1610 nm|heat"]["gain_in_sd"]) < 2
    assert G["raw|one band at 1610 nm|water stress"]["gain"] > G["raw|narrow pair at 531 and 570 nm|water stress"]["gain"]
    assert G["snv+brightness|one band at 1610 nm|water stress"]["gain"] < G["snv+brightness|narrow pair at 531 and 570 nm|water stress"]["gain"]
    # RGB: the +0.030 on heat is the normalisation
    assert round(G["raw|RGB instead|heat"]["gain"], 3) == 0.009 and abs(G["raw|RGB instead|heat"]["gain_in_sd"]) <= 1.05
    assert G["snv+brightness|RGB instead|heat"]["gain_in_sd"] < 2.05
    assert cell("snv", "RGB", "heat")["auc"] < 0.6 and cell("snv", "RGB", "water stress")["auc"] < 0.6
    # SNV costs the full-range instruments drought AUC
    costs = {s: round(cell("raw", s, "water stress")["auc"] - cell("published", s, "water stress")["auc"], 3) for s in SENSORS[:3]}
    assert costs == {"field spectroradiometer": 0.024, "drone hyperspectral (VNIR)": 0.019, "drone hyperspectral + SWIR": 0.043}
    # what does not move
    for how in TREATMENTS:
        d = {s: cell(how, s, "water stress")["auc"] for s in SENSORS}
        assert max(d, key=d.get) == "field spectroradiometer" and min(d, key=d.get) == "RGB"
        h = {s: cell(how, s, "heat")["auc"] for s in SENSORS}
        assert min(h[s] for s in SENSORS[:3]) > max(h[s] for s in SENSORS[3:])
    cut_raw = cell("raw", "field spectroradiometer", "water stress")["auc"] - cell("raw", "drone hyperspectral (VNIR)", "water stress")["auc"]
    cut_pub = cell("published", "field spectroradiometer", "water stress")["auc"] - cell("published", "drone hyperspectral (VNIR)", "water stress")["auc"]
    assert round(cut_raw, 3) == 0.054 and round(cut_pub, 3) == 0.050
    for how in TREATMENTS:
        assert round(cell(how, BASE, "water stress")["auc"], 2) == 0.82
    for text in ("about half of the published +0.109 is normalisation", "RGB is +0.009 (1.0 sd) on heat raw",
                 "with brightness kept it reverses, 0.008 against 0.015", "costs the field spectroradiometer 0.024 of drought AUC"):
        assert text in README
