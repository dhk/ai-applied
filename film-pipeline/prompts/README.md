# Coder prompts

Three paraphrases of one instruction, for the retest design: 5 repeat runs of each paraphrase per film (15 passes). Record each pass's prompt with `python3 -m pipeline hash prompts/coder.p1.md` in the codes file's `coder.prompt_hash`, and the paraphrase as `coder.paraphrase_id`.

The prompts are drafts for codebook 0.9.0 and have not been run yet. Any edit to a prompt changes its hash, which triggers a gold-set rerun (`python3 -m pipeline gold --codes <pass>`).

The agent receives the scene index only (id, title, storyline, start, characters, summary). It never receives earlier scores, so its passes stay comparable with Dave's blind codes.
