# Film pipeline

A fixed instrument for treating a feature film as a dataset, so each new film is data entry rather than a fresh build. It grew out of [Love Actually, explained with analytics](../love-actually/), and it doubles as an eval harness for the model that does the coding: if you can measure a movie, you can measure an LLM.

Every score here is interpretive and every timestamp approximate. The pipeline's job is to make that uncertainty visible: blind human codes, published disagreements, and findings that are re-checked under small changes to the scores.

## Status

- [x] Codebook 0.9.0: the Love Actually instrument, written down ([codebook/](codebook/))
- [x] Schemas for film, scenes, relationships, coding passes and findings ([schemas/](schemas/))
- [x] Validator for any film; the original extras validator is unchanged
- [x] Love Actually migrated as film 1, dataset 1.2.0, with no score changed
- [x] Eval harness: alpha, within-1, bias, bootstrap CIs, disagreements, sensitivity, retest, model-version diff
- [x] Blind sample for Love Actually drawn and pre-registered (20 of 64 scenes, every storyline)
- [ ] Dave's blind codes on the sample
- [ ] First real agent passes (5 runs × 3 prompt paraphrases)
- [x] Die Hard spine as film 2 (55 chapters, 7 lanes, roster with roles; coding is step 2)
- [ ] Die Hard coded + blind double-code, then freeze codebook 1.0.0
- [ ] Codebook, schemas and data split into their own repo before the first DOI
- [ ] Cross-film comparison view (waits for three films)

## Pipeline

| Step | What happens | Command | Gate |
|---|---|---|---|
| 1. Index | Build a timestamp index from a script source: part ranges, line counts, timestamps. No script text is stored. | by hand, into `film.json` | |
| 2. Blind sample | Draw about 20 scenes, stratified by storyline, and a coding sheet with no scores on it. | `python3 -m pipeline blind-sample <film>` | |
| 3. Human codes | Dave codes the sheet before seeing any agent output. | `python3 -m pipeline sheet-to-codes <film> <sheet> --blind` | |
| 4. Agent codes | 5 runs of each of 3 prompt paraphrases against the codebook. | see [prompts/](prompts/) | |
| 5. Eval | Agreement with Dave, retest stability, disagreements file. | `agreement`, `retest`, `disagreements` | **Coding sign-off: Dave's explicit yes** |
| 6. Validate | Schema, versions, counts, timestamps, storylines, edges, no dialogue. Must pass before anything renders. | `python3 -m pipeline validate` | |
| 7. Findings | Recompute each headline finding under ±1 shifts and with low-confidence scenes dropped. Only surviving findings go in headlines. | `python3 -m pipeline sensitivity <film>` | |
| 8. Publish | Folder in dhk/ai-applied, PR, Vercel project, subdomain, HTTPS and share-card check. | | **Merge and any post: Dave's explicit yes** |

Run every command from this folder. The only dependency is `jsonschema`.

```
pip install jsonschema
python3 -m pipeline validate
python3 -m unittest discover -s tests
python3 examples/make_synthetic.py   # the whole harness on made-up passes
```

## Layout

| Path | What it holds |
|---|---|
| `codebook/` | `codebook.json` (machine-readable), `CODEBOOK.md`, `CHANGELOG.md` |
| `schemas/` | JSON Schema 2020-12 for `film`, `scenes`, `relationships`, `codes` (one coding pass) and `findings` |
| `pipeline/` | validator, blind sampler, Love Actually migration, CLI |
| `pipeline/eval/` | Krippendorff's alpha, agreement metrics, disagreements, sensitivity, retest, model-version diff |
| `prompts/` | three paraphrases of the coder prompt |
| `films/<film_id>/` | `film.json`, `scenes.json`, `relationships.json`, `findings.json`, `review/` |
| `gold/manifest.json` | gold-set policy and the record of the last eval |
| `examples/synthetic/` | reports from made-up passes, to show what each report looks like |
| `docs/` | [data model](docs/data-model.md), [eval harness](docs/eval-harness.md), [blind coding](docs/blind-coding.md) |

## Rules this folder keeps

- No film dialogue, stills or poster art. Summaries are one sentence in original words; the validator rejects quoted passages.
- Every dataset file carries an `uncertainty_notice`; every view and download must show it.
- Small-data sites stay on Vercel. The Hobby plan is non-commercial only, so `commercial_use` must stay false and the validator fails if it is set.
- One person plus agents. Nothing here assumes a lab or a team.

## Decisions this build follows (Dave, 2026-12-25)

1. The template lives here, self-contained; codebook, schemas and data move to their own repo before the first DOI.
2. Die Hard is film 2.
3. The Love Actually instrument is codebook 0.9.0; 1.0.0 is frozen after film 2 and a blind double-code.
4. Films are coded on request, with a soft target of one a quarter.
5. The cross-film data model is designed now; the comparison view waits for three films.

## License

Code: [MIT](../LICENSE). The films are not ours; the analysis and dataset are. The data license is still to be chosen before the first DOI.
