# Data model

Designed now for cross-film comparison (decision 5); the comparison view waits for three films.

## One folder per film

`films/<film_id>/` holds four files. `film_id` is a stable slug, unique across films, and every file repeats it.

| File | Schema | Holds |
|---|---|---|
| `film.json` | `film` | identity, runtime, cut coded, script-source metadata, all versions, coder block, human review, timestamp method and tolerance, storyline taxonomy, license, DOI, counts, uncertainty notice |
| `scenes.json` | `scenes` | one record per scene with its scores, `normalized_time` and a confidence |
| `relationships.json` | `relationships` | characters, sources, typed edges with baseline/added/changed status and evidence |
| `findings.json` | `findings` | the film's headline claims, each written as a check the harness can recompute |

Coding passes (agent runs, Dave's blind codes) use a fifth shape, `codes`, so any two passes can be compared.

## What makes films comparable

- **Shared codebook.** Every file names `codebook_version`; coding passes also carry `codebook_hash`. Two films are compared on emotions only when they share a codebook major version.
- **Normalized time.** `normalized_time = start_min / runtime_minutes`, 0–1, so a 131-minute film and a 134-minute film line up.
- **Storyline taxonomy.** `film.json.storylines` declares `structure` (`single` or `ensemble`) and the storyline keys. Die Hard can be a single-storyline film without bending the schema.
- **Versions.** `codebook_version`, `schema_version` and `dataset_version` are independent SemVer strings. A recode bumps `dataset_version` and is diffed, never overwritten.
- **Provenance.** The `coder` block records model id, prompt hash, run date, temperature and number of runs. `human_review` records the status, the sampled scene ids, the seed and whether the codes were blind.
- **Timestamps.** `timestamp_method` says how starts were found; `tolerance_seconds` says how far off they may be. Null means not yet stated.
- **Confidence.** Each scene carries `confidence.level` (high, medium, low or null) and `confidence.basis`.
- **Citability.** `license` (code and data separately) and `release_doi`. Zenodo issues one DOI per GitHub release of a whole repository, so codebook, schemas and data move to their own repo before the first DOI (decision 1).

## Love Actually as film 1

`dataset_version` 1.2.0 is the published 1.1.0 exhibit data with the new fields added; `python3 -m pipeline migrate-love-actually` rebuilds it from `love-actually/index.html`, and a test checks the committed files still match. No score changed. Fields the original coding did not record are null, not guessed: `coder.model_id`, `coder.prompt_hash`, `coder.temperature` and per-scene confidence. `tolerance_seconds` is 120, Dave's call on 2026-12-25: the data's one-minute resolution plus a minute for error in the index. The exhibit at love-actually.dhk.io still serves 1.1.0.

The relationship file migrates the exhibit's matrices: the 22-character grid as baseline and the 30-character, 41-edge expansion, with the published diff (17 added, 4 changed) recomputed and checked. The deleted-scene and fan-edit graph stays in `love-actually-relationship-map/extras/` under its own validator.
