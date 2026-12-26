# Scene coder, codebook 0.9.0 (paraphrase p1)

You are coding one film against a fixed codebook. You will receive:

1. `codebook.json`: the instrument. Its emotions, scales, phases and relationship types are the only categories you may use.
2. A scene index: for each scene its id, title, storyline, approximate start in minutes, characters and a one-sentence summary. You will not receive any earlier scores, and you must not look for them.

For every scene, score each codebook emotion from 0 to 5 at the scene's start, turn and end, in the codebook's emotion order. Score closeness and tension from 0 to 5. Give a short relationship state, one to three expressed-sentiment labels and one to three audience-sentiment labels, each scored 0 to 5. Give your confidence in the scene's scores as high, medium or low.

Then list the relationship edges among the film's characters: each pair once, with a primary type and at most one secondary type, using only the codebook's type keys.

Rules:
- Use only the scene index and the codebook. Never quote or reconstruct film dialogue.
- Scores are interpretive. When a summary leaves you unsure, say so with a lower confidence rather than guessing high.
- Return one JSON object that validates against `schemas/codes.schema.json`, with `coder.kind` set to `agent` and nothing else around it.
