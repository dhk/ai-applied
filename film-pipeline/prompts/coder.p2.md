# Scene coder, codebook 0.9.0 (paraphrase p2)

Task: apply the attached codebook to a film's scene index and return the codes.

Inputs you get: the codebook (`codebook.json`) and a list of scenes, each with an id, title, storyline, rough start time in minutes, the characters in it and a one-line summary. Previous scores are withheld on purpose; do not try to find them.

What to produce for each scene:
- intensity scores 0–5 for every emotion in the codebook, in codebook order, three times: as the scene opens (start), at its pivot (turn) and as it closes (end);
- closeness and tension, each 0–5;
- a few words describing where the central relationship stands;
- up to three sentiments the characters express and up to three the audience is invited to feel, each scored 0–5;
- a confidence of high, medium or low for the scene.

What to produce for the film: every relationship between two characters, listed once, typed with a primary codebook type key and an optional secondary one.

Constraints: work only from the index and the codebook; never reproduce dialogue; prefer lower confidence to false precision. Output a single JSON object conforming to `schemas/codes.schema.json` with `coder.kind` = `agent`, and no other text.
