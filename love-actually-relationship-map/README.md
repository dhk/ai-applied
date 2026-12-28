# Love Actually Relationship Map

Who in *Love Actually* is actually connected to whom, and how? This experiment turns the film's ensemble into data and looks at it three ways.

## What is here

- `relationships.json`: 22 characters and 24 typed relationships. Each character is tagged with where they connect to the story (`setting`) and a storyline `cluster`.
- `index.html`: an interactive D3 view. Group characters by where they met, by connected storyline cluster, or not at all. Drag nodes; hover a line for the relationship.
- `explorer/`: a four-chapter walk through the original matrix, the expanded matrix, what changed, and the Mia–Mark bridge.
- `extras/`: what deleted scenes and a fan edit add, with sources and a schema.
- `build_figures.py`: regenerates a 22x22 grid (cells colored by relationship type) and a cycle graph.

## Relationship types

| Type | Meaning |
|---|---|
| Romance / marriage | Couples and marriages |
| Flirtation / affair | Harry and Mia |
| Unrequited love | Mark and Juliet |
| Family | Siblings, in-laws, step-parent |
| Friendship | Friends, including Billy and Joe |
| Work | Boss/employee and set colleagues |

Each pair gets one primary type. Shared events (the wedding, the school pageant, Heathrow) are not counted as relationships.

## What it shows

Four cyclic storyline groups (six independent cycles in total; the wedding four form a complete graph): the wedding circle (Juliet, Peter, Mark, Jamie), Harry's office (Harry, Sarah, Karl), Karen's family (Karen, Harry, David), and the film set (John, Judy, Tony).

Four disconnected clusters: Karen's web (11 characters), wedding and France (5), Colin and the film set (4), and Billy and Joe (2).

## Why the numbers differ from love-actually.dhk.io

Both start from the same 22 characters and 24 pairs, then expand for different reasons.

| | Explorer (`explorer/`) | [Exhibit](https://love-actually.dhk.io) (`../love-actually/`) |
|---|---|---|
| Question | What do cut scenes and a fan edit change? | Who else in the film matters? |
| Characters | 26 (4 added) | 30 (8 added) |
| Pairs | 30 (6 added) | 41 (17 added) |
| Types per pair | One | Primary, plus an optional secondary |

Only two added pairs appear in both: Karen and Bernard (Bernie in the exhibit), and Sarah and Michael. The Headmistress, Geraldine and the Mia–Mark link are only in the explorer. Neither count is the correct one; each follows from what it set out to include.

## Judge it

Edge types are one reader's judgment, and some settings are assigned (Jamie sits with the wedding; Daniel with Karen's circle). Change `relationships.json` where you disagree and see which loops and clusters survive.

## Run it

Serve this folder over HTTP and open the localhost URL — `python -m http.server`, then http://localhost:8000/ — because the page fetches `relationships.json`, which browsers block under `file://`. It also loads D3 from a CDN. For figures: `pip install matplotlib networkx` then `python build_figures.py`.
