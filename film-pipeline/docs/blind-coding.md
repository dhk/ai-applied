# Blind coding

LLM suggestions anchor human labels: annotators shown model output largely adopt it. So Dave codes a sample before seeing any agent scores for that film.

## Protocol

1. `python3 -m pipeline blind-sample <film>` draws about 20 scenes, stratified by storyline (proportional, at least one per storyline), with a fixed seed, and writes `review/blind-sample.json` and `review/blind-sheet.csv`. Commit the sample before any agent run: that pre-registers it.
2. The sheet carries only id, title, storyline, start, characters and the one-line summary. No scores, relationship state, arc note or verdict.
3. Dave fills the sheet, then `python3 -m pipeline sheet-to-codes <film> review/blind-sheet.csv --blind --out review/dhk-blind.json`. `--blind` is his attestation that he had not seen agent scores.
4. Only then are agent passes opened and compared. The harness warns when a human pass is not marked blind.

## Love Actually is a special case

Dave built the Love Actually exhibit and has seen its published scores, so his codes on its sample cannot be blind. His decision (2026-12-25): he codes the 20 sampled scenes as a calibration check, with `coder.blind` false, and they stay out of the gold set. Gold starts with Die Hard, the first film he can code truly blind; the first 40 gold scenes come from Die Hard and the third film.
