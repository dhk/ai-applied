# Eval harness

The coding step is also an eval of the coder. These are the measures, what they need, and the limits that apply at a one-person scale.

## Agreement: `python3 -m pipeline agreement HUMAN AGENT`

| Measure | Applies to | Notes |
|---|---|---|
| Ordinal Krippendorff's alpha | each emotion (start, turn and end pooled), closeness, tension | ≥0.80 reliable, 0.667–0.80 tentative, below that discard |
| Nominal alpha | relationship primary type | one unit per character pair |
| Within-1 agreement | ordinal measures | share of paired values no more than 1 apart |
| Mean signed bias | ordinal measures | second pass minus first; put Dave first so it reads agent minus Dave |
| Bootstrap 95% CI | alpha and within-1 | percentile, resampling scenes, 1,000 draws by default |
| Sentiment label overlap | expressed and audience sentiment | mean Jaccard of label sets. Descriptive only: labels are free text, so this is a first measurement of whether audience-invited sentiment can be coded consistently, not a reliability coefficient |

The alpha implementation is pure Python and is tested against Krippendorff's published worked example.

With about 20 scenes the intervals are wide. That is the honest result at this scale; the report shows the interval rather than hiding it.

## Disagreements file: `python3 -m pipeline disagreements A B --out disagreements.csv`

Every scene value where two passes differ by more than the tolerance (default 1), and every edge whose primary type differs or that one pass lacks, with both values. Publish it beside the dataset.

## Sensitivity: `python3 -m pipeline sensitivity <film> [--codes PASS] --out report.md`

Each headline finding in `findings.json` is recomputed on the published scores, with every score +1 and −1 (clipped to 0–5; ties count against the claim), and with low-confidence scenes dropped. A finding survives only if it holds in all of them. The share of 500 independent ±1 jitter draws where it still holds is reported beside the verdict as a harsher test.

On Love Actually today, three of four findings survive. F1 (the funeral carries the most grief) holds on the published scores but fails the +1 shift, because clipping at 5 ties it with scene 52; Dave kept it as a headline with that caveat. F2 (the betrayal is the sharpest drop) failed when measured in points, because scene 37 falls further; measured as the share of positive emotion lost, which Dave approved on 2026-12-25, it holds and survives.

## Retest: `python3 -m pipeline retest PASS...`

5 repeat runs × 3 prompt paraphrases per film. Run-to-run alpha per paraphrase, paraphrase alpha across first runs, and overall alpha. Target ≥0.80 run-to-run before agent codes are compared with Dave's. The report lists gaps against the design (missing runs, missing paraphrases, mixed models). Stability is necessary, not sufficient.

## Gold set: `python3 -m pipeline gold [--codes PASS]`

About 40 gold scenes across the first two films Dave can code blind (Die Hard and the third film), then about 20 more per film. Love Actually's sample is a calibration check, not gold, because Dave had seen its scores. Gold scenes are Dave's blind codes: a calibration anchor, not ground truth. Rerun the eval when the model id, prompt hash, codebook version or codebook hash changes; `--codes` says whether a pass triggers one. Practitioner guidance of 300+ gold items per rubric is out of reach here, and reports should say so.

## Model-version diff: `python3 -m pipeline diff OLD NEW [--gold GOLD] [--film FILM] --out diff.md`

Model ids and run dates; codebook and prompt hashes; per-emotion alpha and bias, old against new and each against gold; scenes that moved by more than ±1; relationship-type flips; and whether each headline finding holds under each pass.

See `examples/synthetic/` for every report run on made-up passes.
