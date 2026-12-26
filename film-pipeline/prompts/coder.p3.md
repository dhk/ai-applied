# Scene coder, codebook 0.9.0 (paraphrase p3)

Read the codebook first; it defines every category you are allowed to use. Then read the scene index. Each entry gives a scene's id, title, storyline, approximate start minute, characters and a single-sentence summary in original words. Earlier codings are not provided and must not be sought.

Code each scene as follows. For the start, the turn and the end of the scene, rate every codebook emotion on the 0–5 intensity scale, keeping the codebook's order. Rate the central relationship's closeness and tension on 0–5 and name its state in a short phrase. Name the strongest sentiments expressed in the scene and, separately, what the audience is invited to feel: one to three labels each, scored 0–5. Finally, mark how confident you are in this scene's scores: high, medium or low.

After the scenes, give the film's relationship edges. List each pair of characters once, with a primary relationship type and, if it applies, one secondary type, using the codebook's keys only.

Never quote or reconstruct dialogue. Where the summary is thin, lower your confidence instead of inventing detail. Reply with one JSON object that validates against `schemas/codes.schema.json`, `coder.kind` set to `agent`, and nothing else.
