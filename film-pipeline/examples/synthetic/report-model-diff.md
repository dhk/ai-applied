# Model-version diff

> **Synthetic fixture data.** These numbers test the harness; they say nothing about any coder.

## Passes

| | Old | New |
|---|---|---|
| coder | synthetic-model-a/p1/r1 | synthetic-model-b/p1/r1 |
| model_id | synthetic-model-a | synthetic-model-b |
| run_date | 2026-12-26 | 2026-12-27 |
| temperature | 0.2 | 0.2 |
| prompt_id | p1 | p1 |
| prompt_hash | sha256:196d6a9759d3cb4e069c89370f836ba0b3610f383858c910d313d80b7192502b | sha256:196d6a9759d3cb4e069c89370f836ba0b3610f383858c910d313d80b7192502b |
| codebook_version | 0.9.0 | 0.9.0 |
| codebook_hash | sha256:b6e506326a201a4b4b58e96a5f27e028f6ce20ee38ff96928cb992c959319de8 | sha256:b6e506326a201a4b4b58e96a5f27e028f6ce20ee38ff96928cb992c959319de8 |

Changed: model_id.

## Per-emotion agreement

Ordinal Krippendorff's alpha with a bootstrap 95% CI, and mean signed bias (second pass minus first).

| Measure | Old vs new α | CI | Bias new−old | Gold vs old α | Gold vs new α | Bias old−gold | Bias new−gold |
|---|---|---|---|---|---|---|---|
| joy | 0.875 | [0.82, 0.913] | 0.047 | 0.822 | 0.747 | -0.05 | -0.05 |
| love | 0.882 | [0.841, 0.917] | -0.021 | 0.882 | 0.834 | 0.05 | -0.033 |
| hope | 0.914 | [0.871, 0.94] | -0.062 | 0.898 | 0.885 | 0.017 | -0.017 |
| humour | 0.901 | [0.856, 0.931] | 0.12 | 0.891 | 0.81 | -0.017 | 0.15 |
| grief | 0.438 | [0.219, 0.598] | 1.005 | 0.858 | 0.399 | -0.017 | 0.95 |
| anger | 0.572 | [0.39, 0.716] | -0.026 | 0.585 | 0.503 | -0.067 | -0.1 |
| shame | 0.818 | [0.736, 0.874] | -0.026 | 0.76 | 0.74 | -0.05 | -0.05 |
| fear | 0.896 | [0.848, 0.925] | 0.005 | 0.866 | 0.852 | 0.133 | 0.133 |
| closeness | 0.88 | [0.794, 0.928] | -0.125 | 0.91 | 0.845 | 0.15 | 0.1 |
| tension | 0.858 | [0.736, 0.922] | 0.078 | 0.764 | 0.738 | -0.15 | -0.05 |

Relationship types (nominal α, primary type): 0.785, agreement 0.829.

## Scene changes beyond ±1 (51)

| Scene | Field | Old | New |
|---|---|---|---|
| 6 | grief_turn | 1 | 3 |
| 6 | closeness | 2 | 0 |
| 7 | joy_end | 5 | 3 |
| 9 | grief_turn | 1 | 3 |
| 11 | grief_start | 1 | 3 |
| 12 | grief_start | 0 | 2 |
| 12 | grief_turn | 0 | 2 |
| 13 | grief_end | 0 | 2 |
| 16 | humour_start | 3 | 5 |
| 18 | shame_turn | 2 | 0 |
| 19 | grief_end | 2 | 4 |
| 19 | tension | 1 | 3 |
| 20 | joy_start | 2 | 4 |
| 21 | love_end | 1 | 3 |
| 22 | hope_end | 5 | 3 |
| 22 | grief_end | 0 | 2 |
| 26 | grief_end | 1 | 3 |
| 29 | grief_end | 1 | 3 |
| 32 | grief_turn | 0 | 2 |
| 33 | joy_turn | 1 | 3 |
| 34 | love_start | 1 | 3 |
| 34 | grief_start | 0 | 2 |
| 35 | hope_start | 3 | 1 |
| 35 | shame_start | 0 | 2 |
| 36 | hope_start | 3 | 5 |
| 36 | humour_start | 3 | 1 |
| 36 | grief_end | 0 | 2 |
| 37 | grief_turn | 2 | 4 |
| 38 | grief_turn | 0 | 2 |
| 39 | grief_turn | 1 | 3 |
| 39 | joy_end | 3 | 5 |
| 40 | grief_start | 1 | 3 |
| 41 | shame_start | 2 | 4 |
| 42 | grief_turn | 1 | 3 |
| 42 | grief_end | 1 | 3 |
| 47 | closeness | 4 | 2 |
| 48 | grief_end | 0 | 2 |
| 50 | grief_start | 0 | 2 |
| 50 | grief_end | 2 | 4 |
| 52 | anger_start | 4 | 2 |
| 52 | grief_end | 3 | 5 |
| 57 | grief_end | 0 | 2 |
| 58 | grief_turn | 0 | 2 |
| 59 | love_turn | 5 | 3 |
| 59 | grief_turn | 2 | 4 |
| 60 | hope_start | 3 | 1 |
| 60 | grief_start | 3 | 5 |
| 60 | joy_turn | 4 | 2 |
| 61 | humour_turn | 3 | 5 |
| 63 | grief_end | 0 | 2 |
| 64 | grief_start | 1 | 3 |

## Relationship-type flips (7)

| Pair | Old | New |
|---|---|---|
| Billy – Joe | friendship/work | work |
| Colin – Stacey | romance | work |
| Daisy – Karen | work | family |
| David – Natalie | romance | family |
| Harry – Rufus | work | family |
| Harry – Sarah | work | friendship |
| Mark – Peter | friendship | flirtation |

## Effect on headline findings

| Finding | Old | New | Effect |
|---|---|---|---|
| F1: The funeral is the river's coldest water: no other scene carries as much grief. | holds | fails | lost |
| F2: The betrayal is the film's sharpest drop. | fails | fails | unchanged |
| F3: At the necklace discovery the river turns cold. | holds | holds | unchanged |
| F4: Harry, Karen and Mia is the most strained storyline. | holds | holds | unchanged |
