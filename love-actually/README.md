# Love Actually, explained with analytics

What happens when a curiosity becomes a project? If you can measure a movie, you can measure an LLM.

It started with a relationship matrix: 22 characters, six kinds of relationship, most of the grid empty. Then it needed a time dimension. 64 scenes are coded for relationship state, sentiment (expressed vs. what the audience is invited to feel), and eight emotions at the start, turn and end of each scene — drawn as a Minard-style river so love, grief, shame and hope can be watched surging and draining across the film, and per storyline.

The matrix then grew up: an expanded version (30 characters, split cells where a pair carries two relationship types) and a diff computed from the two edge lists — 17 edges added, 4 changed. Rufus turns out to be a connector. Michael explains Sarah. The work edges hide inside the romances.

Live: https://love-actually.dhk.io (Vercel; root directory `love-actually/`)
Dataset: downloadable from the site, Data & method tab (scenes JSON/CSV, matrices CSV).
Contact: email@dhk.io · www.dhk.io

## Status

- [x] Relationship Matrix: Original (22) | Expanded (30) | Diff, hover/click describes every relationship
- [x] Emotion river + timeline player, 64 scenes, nine storyline lanes, couple pops to the top
- [x] Dataset downloads, share card, poster view
- [x] Deployed to love-actually.dhk.io (Vercel + DNS)
- [ ] Posted: Instagram @davehk8 and @dhkondataandai, LinkedIn, Substack

## Method, honestly

Scores are interpretive coding (0–5), timestamps approximate, scene descriptions original. No film dialogue or stills are reproduced. The discipline is the point: define units, code consistently, show uncertainty, version the dataset, diff the versions. Evals are sentiment analysis with consequences.

## Stack

| Layer | Choice |
|---|---|
| App | Single static `index.html`, no framework, no build step |
| Data | Embedded dataset + downloadable JSON/CSV (small data stays with the app) |
| Hosting | Vercel (apps); Namecheap only for bulk/database-served data |
| Design | Warm adaptation of the DHK design system: sans throughout, warm paper, warm cobalt, Heathrow Christmas palette |

## Key files

| File | Purpose |
|---|---|
| `index.html` | The whole exhibit |
| `og-image.png` | 1200×630 share card |
| `og-image.svg` | Share-card motif, text version |
| `vercel.json` | Clean URLs, share-card caching |

## License

[MIT](../LICENSE). The film is not ours; the analysis and dataset are.
