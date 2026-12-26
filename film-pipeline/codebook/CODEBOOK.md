# Codebook 0.9.0

The machine-readable version is [codebook.json](codebook.json); this page says the same thing for people. It is the Love Actually instrument, written down so a second film can be coded the same way.

## Unit

A **scene**: a continuous stretch of the film in one storyline and one dramatic situation. A new scene starts when the storyline, the location or the dramatic question changes; intercut sequences are split by storyline. A feature usually has 55–70. Each scene has an approximate start in minutes from the first frame of the cut coded, and ends where the next one starts.

## Phases

Each scene is scored three times: at its **start**, at its **turn** (the moment its situation changes or is revealed) and at its **end**.

## Emotions, 0–5 each, in this order

| Key | Label | What it covers |
|---|---|---|
| joy | Joy | Happiness, delight or celebration |
| love | Love / longing | Romantic, familial or platonic love, including love wanted and not had |
| hope | Hope | Expectation that something good may happen |
| humour | Humour | Comedy the scene is built to produce |
| grief | Grief | Loss, sorrow or mourning |
| anger | Anger / tension | Hostility, conflict or strain |
| shame | Shame / guilt | Embarrassment, guilt or a carried secret |
| fear | Fear / anxiety | Worry, dread or threat |

## The 0–5 scale

0 absent · 1 a trace · 2 noticeable but secondary · 3 clearly present · 4 dominant · 5 overwhelming. These anchors and the emotion definitions were drafted in this build from how the Love Actually scores read, and Dave approved them on 2026-12-25. Humour overlaps with audience sentiment, and anger / tension overlaps with the tension scale; the double-code should test both before 1.0.0.

## Relationship scores

- **Closeness**, 0–5: how close the central pair or group is at this point. 0 strangers or estranged, 5 intimate.
- **Tension**, 0–5: how much unresolved conflict or risk the relationship carries. 0 none, 5 breaking point.
- **Relationship state**: a short phrase, so progressions can be read along a storyline.

## Sentiment, coded two ways

- **Expressed**: the strongest sentiments characters express, one to three labels scored 0–5.
- **Audience**: what the audience is invited to feel, one to three labels scored 0–5. Kept separate because whether it can be coded reliably from a summary and a timestamp index is an open question.

## Relationship types

Romance / marriage · Family · Work · Friendship · Unrequited love · Flirtation / affair. Each edge has a primary type and at most one secondary type, a one-sentence description, and, when it comes from outside the cut coded, evidence and a confidence.

## Coding rules

1. Code from the timestamp index and scene summaries. Never store or quote dialogue; never use stills or poster art.
2. Every summary, note and description is one sentence in original words.
3. Record a per-scene confidence: high, medium or low.
4. Code emotions in the order above.
5. A recode makes a new dataset version and a diff; it never overwrites.
