# The Cherny Enlightenment Curve

Which tasks do you still do by hand because an AI assistant failed at them six months ago?

[Boris Cherny’s account of how he uses Claude Code](https://www.threads.com/@boris_cherny/post/DhTZKwek_om) offers twelve starting points for investigating that question. The [prompt](PROMPT.md) summarizes his practices and adds an interview, a five-level delegation scale and a historical comparison. The scale is an experimental interpretation. Cherny did not propose it.

## Why the name

![An illustrative chart. What AI can do rises in steps while what you ask of it stays flat after a failed task. Cherny's practices expose the gap, retrying closes some of it, and the curve is your own dated path.](why-the-name.svg)

- **Cherny:** his twelve practices show what someone else now asks of AI, which makes your own habits easier to see.
- **Enlightenment:** a small joke. It’s a grand word for retrying something you gave up on and finding that it works now. Cherny’s last tip makes a similar point: people keep using AI the way they did when they started.
- **Curve:** the result is your own path over time, with flat stretches and setbacks.

![The abstract shape of the Cherny Enlightenment Curve. Left, capability versus habit: what AI can do rises in steps while what you ask of it stays flat after a task fails on an older model; the gap between them is capability you never ask for, until Cherny's practices expose the gap and retrying closes some of it. Right, the five-level maturity rubric from 1 assistance to 5 sustained responsibility, scored per practice from evidence; unknown is not a low score.](abstract-curve.png)

## A worked example: my run

![My run of the Cherny Enlightenment Curve, scored from my own project history. Median today is Level 3, outcome delegation, up from Level 2 in spring 2026; 7 of 8 comparable practices moved up, recurring work stayed at 2, and December was a partial step back after a November turning point. Where to next: hear about silence, decision briefs with a map, and a routine merge lane.](my-run.jpg)

The full assessment — interview, scores, evidence and the three experiments — is in the [worked example report](https://github.com/dhk/computational-experiments/blob/main/worked-examples/enlightenment-curve/report.md).

## Run the retrospective

1. Pick a project you know well and two periods with comparable work. An earlier release and a recent one make a useful pair.
2. Open the [prompt](PROMPT.md), copy its contents into an assistant with read-only access to the selected evidence, and answer its opening question. Use only material you have permission to share. Exclude secrets and private conversations.
3. Challenge the assistant’s interpretations. A scheduled workflow proves someone configured it. Run logs can show whether it ran. Neither tells you who relied on it.
4. Choose one of the proposed experiments. Record a baseline, agree on a success criterion and decide when to review the result.

## Or install the skill

The [skill](../skills/cherny-enlightenment-curve/) runs the same retrospective without copying and pasting. It adds a script that applies the scoring rules and draws the curve the same way each time, and a guide to finding evidence in Git, GitHub and Claude Code.

Install it into Claude Code, Codex, Cursor or another supported agent with the skills CLI:

```bash
npx skills add dhk/ai-applied --skill cherny-enlightenment-curve
```

Or, inside Claude Code, add this repository as a plugin marketplace:

```
/plugin marketplace add dhk/ai-applied
/plugin install cherny-enlightenment-curve@ai-applied
```

Or copy it by hand from a clone of this repository:

```bash
mkdir -p ~/.claude/skills
cp -r skills/cherny-enlightenment-curve ~/.claude/skills/
```

Start Claude Code in your project and ask, “How has my work with AI changed this year?” Drawing the curve needs Python 3.8 or later.

![A sample curve for a fictional project. Five practices moved up between two periods, five are unknown, and no overall score is given because too few have evidence.](sample-curve.svg)

This sample uses a fictional project. It has no overall score because too few practices had evidence.

## Example experiment

Suppose you stopped asking an agent to investigate flaky tests because its suggestions cost more time to review than they saved. Give it three previously resolved failures with the fixes hidden. Ask for a diagnosis and a reproducible check for each. Keep the agent read-only. Compare its findings with the recorded fixes and time your review. Decide in advance whether two correct diagnoses in under 20 minutes of total review would justify a live trial.

## Interpret the result

Treat the scores as conversation starters. A higher level describes broader delegation, which may or may not improve outcomes. Compare the same practices across both periods and leave gaps where evidence is missing. For practices such as explaining complex systems, a concrete example of a better decision may tell you more than a score.
