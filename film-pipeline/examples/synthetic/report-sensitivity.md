# Sensitivity: Love Actually

A finding survives when it holds on the published scores, with every score shifted +1 and -1 (clipped to 0-5; ties count against it), and with low-confidence scenes dropped.
Jitter is reported beside it: the share of 500 draws, each score moved independently by -1, 0 or +1, where the finding still holds.

| Finding | Base | +1 | -1 | Drop low | Survives | Jitter |
|---|---|---|---|---|---|---|
| F1: The funeral is the river's coldest water: no other scene carries as much grief. | yes | yes | yes | yes | **yes** | 78% |
| F2: The betrayal is the film's sharpest drop. | yes | yes | yes | yes | **yes** | 66% |
| F3: At the necklace discovery the river turns cold. | yes | yes | yes | yes | **yes** | 75% |
| F4: Harry, Karen and Mia is the most strained storyline. | yes | yes | yes | yes | **yes** | 84% |

Caveats:
- F1: Fragile at the scale ceiling: a +1 shift ties the funeral with Karen confronting Harry at 5. Kept as a headline by Dave's decision on 2026-12-25.
