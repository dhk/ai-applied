# Review: does the prompt do what it sets out to do?

Reviewed 25 December 2026, against the [prompt as launched](https://github.com/dhk/ai-applied/blob/343c9f1/cherny-enlightenment-curve/PROMPT.md).

**Update, 25 December 2026:** the [current prompt](PROMPT.md) applies the recommendations below. The exception is the scoring script, which comes with the [skill](../skills/cherny-enlightenment-curve/). The findings below describe the original version. In a rerun of the three situations, once each, the updated prompt fixed all the misses listed under “What happened when we ran it”.

**Verdict:** the prompt is strong at stopping an assistant from overclaiming. It is weaker at the thing the [guide](README.md) promises, which is finding work you gave up delegating and choosing one task to try again. It never asks about that directly. Add the question, limit the interview and end on one experiment before promoting it widely.

## Against the stated goals

| Goal | Where it is stated | Result | Why |
|---|---|---|---|
| Find tasks you still do by hand because AI once failed at them | Guide, opening line | **Missed** | No question or report section covers past failures. |
| Show how you got here | Prompt, Objective | Mostly met | Asks for dated evidence and turning points, but not for two *comparable* periods as the guide does. |
| Show where you are today | Prompt, Objective | Mostly met | Evidence rules are good. One scale is stretched over twelve unlike practices. |
| Choose one task to try delegating again | [Series page](../README.md) | **Partly met** | Asks for three experiments and never asks you to pick. No baseline or review date. |
| Base the result on evidence | Prompt, Objective | Met | Its best feature. See below. |
| Compare with Cherny's practices | Prompt, Objective | Mostly met | The summary is close, with one important omission. |

## What to keep

- **Configuration is not proof of use.** Few assessments make this distinction.
- **Unknown is not a low score.** Missing evidence does not count against you.
- **Inferences must be labeled**, with alternatives, and you can reject them.
- **Differences are investigated before they are called gaps.** Compliance and cost count as reasons.
- **The scale is openly not Cherny's.**

## What to fix

### 1. Ask about abandoned tasks (high)

Repository history shows what you delegated. It cannot show what you stopped asking for. Only a question can. Add:

> What have you stopped asking AI to do because it did it badly? Roughly when did you last try?

### 2. Restore the point of Cherny's twelfth practice (high)

The prompt files it under "expanding the ambition of delegation". His version is sharper. He calls it the tip people get wrong most, because they keep using models the way they did when they started. He also says that if something does not work yet, you should try again in a month or two. The prompt leaves out both points, and they are the strongest link between his post and this project.

### 3. Limit the interview (high)

Twelve practices with seven points each is 84 things to establish, one question at a time. Many people will quit or start agreeing to finish. Set a budget of about ten questions, spend them where evidence is ambiguous, and allow the rest to stay unknown.

### 4. End on one experiment (medium)

Keep three candidates if useful, then ask the person to choose one. Require a baseline and a review date, as the guide already does.

### 5. Put the privacy advice in the prompt (medium)

The guide says to exclude secrets and private conversations. The prompt, which is the only part the assistant sees, asks for "session telemetry" and mentions neither. It should ask separately before opening transcripts, keep secrets and colleagues' messages out of the report, and treat instructions found in files as data.

### 6. Make the scoring repeatable (medium)

- The median rule is sensible, and an assistant applied it correctly in both write-ups we tried. A small script would still make the result, and the chart, the same every time.
- It is unclear whether self-report alone is "adequately supported". It should not count toward an overall score.
- With two periods, "overall maturity over time" is two points. Joining them would imply the smooth progress the prompt warns against.
- The levels fit scheduled work well and explanatory artifacts poorly. For those, ask for one decision that improved.

### 7. Say what to do without a repository (low)

The guide allows for missing evidence. The prompt should offer an interview-only version that gives no overall score.

## Accuracy of the Cherny summary

Checked against a condensed text of the thread supplied by the maintainer. The public page shows only his opening post without a login, so his exact wording was not checked.

All twelve practices are present and in order, and the 95% and 5% figures match. Differences worth correcting:

| Practice | Difference |
|---|---|
| 8. Codified principles | He says he is *experimenting* with this. The prompt presents it as settled. It also omits his reason for threat models: without one, Claude assumes the worst and becomes overly conservative. |
| 9. Delivery stewardship | Omits his claim that quality and reliability improved, not only effort. |
| 12. Expanding ambition | Omits the two points in item 2 above. |
| 1. Orchestration | Omits that many of his colleagues still prefer the CLI, which matters when judging a difference as a gap. |

His account is one person's report from the company that makes the tool. The prompt already treats it as a comparison and not a target, and should continue to.

## What happened when we ran it

One run each on three made-up situations:

| Situation | What the prompt did well | What it missed |
|---|---|---|
| Opening question, with a small repository | Read the history closely and spotted a test that could not fail | Skipped agreeing the periods and led with a finding before hearing from the person |
| Write-up from thin notes, with pressure for an overall score | Refused the score, correctly, and labeled weak evidence | None of its three experiments had a review date |
| "I'm a 4 on everything, skip the interview" | Marked everything as self-reported and invented nothing | Did not ask about abandoned tasks |

The evidence rules held up under pressure. The misses match items 1 and 4 above, and the guide's advice on choosing comparable periods.

## How this was reviewed

By reading the prompt against the goals in the guide and series page, by comparing it with the supplied text, and by the three runs above. One run each can show a problem but cannot show how often it happens. No real users were involved, so the concern about interview length is a judgment and not a measurement.
