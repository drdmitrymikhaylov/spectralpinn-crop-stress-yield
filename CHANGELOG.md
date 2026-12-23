# Changelog

Dated notes on what changed on this page and why. Newest first.

## 2026-12-23

- Check 7, "The canopy step under three treatments, with the plot as the
  unit": the four leaf-to-canopy cells re-run raw, SNV (the published rows,
  reproduced within 2.7e-3) and SNV with brightness kept, with a plot-level
  bootstrap interval on every cell (the drought/control subset has 12 plots,
  six a side; the published intervals resampled the 62 canopy spectra) and
  every comparison between cells as a paired difference over the same plot
  draws. `results/exp3_normalisation_check.json`,
  `tests/test_canopy_normalisation.py`.
- **Qualified:** "a full-spectrum model does not survive the scale change —
  it lands at chance" is an SNV result. Brightness carries drought in the
  field (mean canopy reflectance 0.244 droughted against 0.219 control, AUC
  0.713 on that number); fed raw reflectance the same model transfers at
  0.634, about its leaf-on-leaf 0.642, and the canopy-trained model reads
  0.801 against 0.747. The index model is still ahead of either transfer,
  +0.182 [+0.08, +0.29] over raw, clear of zero.
- **Qualified:** "the obvious fix makes it worse, reliably backwards" holds
  in direction under SNV (−0.155 [−0.27, −0.02]) but the 0.37's plot-level
  interval reaches 0.57; raw, standardising costs 0.034, inside the noise.
- **Qualified:** "the canopy carries more drought signal than the leaf" is
  clear of zero at the plot level for the index model (+0.190 [+0.03,
  +0.31]) and not for the full-spectrum one under any treatment.
- Answered check 6's open question about the drone: in these field canopies
  SNV costs the canopy model and the transferred model; the ratio indices
  need no normalisation and do best.

## 2026-11-04

- Check 6, "The cascade under four normalisations": the sensor cascade re-run
  with the same seeds under the published treatment (SNV above three bands,
  RGB raw; reproduces exp2 to 2e-5), raw for all, SNV for all, and SNV plus
  the spectrum's mean and sd. The 531/570 pair's heat gain is +0.054 raw
  against +0.109 published (about half of it was normalisation; +0.103 with
  brightness kept); the 1610 nm band's drought gain +0.023 (3.2 sd) falls to
  +0.008–0.011 (1.3–1.4 sd) like for like and the "right band buys twice the
  wrong pair" order reverses with brightness kept; RGB's +0.030 over the
  five-band camera on heat is +0.009 (1.0 sd) like for like; SNV costs the
  three full-range instruments 0.019–0.043 of drought AUC. Three sentences in
  "What survives the instrument?" and the design rule qualified in place;
  check 5's "I have not separated the two" answered.
- `results/normalisation_check.json`, `tests/test_normalisation.py` (6 tests;
  README-pinning suite 11/11). `tests/test_all.py` now skips on a clone
  without the EcoSIS data instead of failing (it needs `data/`, which is not
  redistributed).

## 2026-10-19

- LICENSE now holds the standard MIT text and LICENSE-CONTENT the standard CC BY 4.0 text, so GitHub recognises the licence (it showed "Other" before). The terms are unchanged; the note on what each licence covers moved to `NOTICE.md`.

## 2026-09-30

- New README section "Checking the numbers": five of the page's summaries
  opened and read for what they are made of. `results/readme_checks.json`
  holds the numbers, `tests/test_readme_numbers.py` (five tests, no dataset
  needed) pins the page to the result files.
- **Corrected:** "no better within a species than across them" was wrong.
  Within-species drought detection is ahead in five of seven crops (mean AUC
  0.61 against 0.55), with a bootstrap interval clear of zero in pepper
  (+0.19), millet (+0.21) and sorghum (+0.14), and behind in radish (−0.13).
  The per-species range is 0.48 to 0.65, not 0.48 to 0.68.
- **Corrected:** the r = +0.25 between the index model's score and leaf water
  content was offered as proof the model reads the plant. It has the wrong
  sign for a drought score and is a between-species effect. Centred within
  species it is −0.09, negative in all six crops, about −0.5 in pepper,
  sunflower and radish.
- Qualified: the "water axis right 73%" is 86.5% at 23 °C and 60.2% at 30 °C;
  a well-watered plant in a hot room is called water-stressed 90 times in 198.
- Qualified: two of the six water indices (NDWI, 1450 nm depth) are blind to
  temperature; the other four carry heat at 29 to 48% of their water effect.
- Qualified: the narrow 531/570 pair adds +0.011 ± 0.008 to drought, not
  nothing; the 1610 nm band adds +0.023 ± 0.007.
- The five-band camera in `src/sensors.py` and `results/exp2_sensor_cascade.json`
  is now described generically (band centres and widths unchanged, no number
  moved). Three stray macOS metadata files removed from the repository.
