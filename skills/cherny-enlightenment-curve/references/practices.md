# The twelve practices

Summarized from [Boris Cherny's December 2026 Threads post](https://www.threads.com/@boris_cherny/post/DhTZKwek_om).
The wording is ours. Figures are his own report of his own setup. The post
mentions features by name; assess the underlying habit, whatever tool is used.

For each practice: what he does, evidence that would show it, and how it is
easily misread.

## 1. Work through projects

He moved from cycling between many terminal sessions to a few Projects, where
Claude runs subagents and asks for help when needed. He puts his split at 95%
Projects and 5% Tag in Slack, and notes that many colleagues still prefer the CLI.

- **Evidence:** overlapping agent branches, orchestration instructions, and how
  often the person steps in.
- **Misread:** many parallel sessions can mean more supervision, not less.

## 2. Run in the cloud

About six months before the post he moved nearly all work to the cloud so it can
run unattended for hours, days or weeks. Local sessions remain for local-only jobs.

- **Evidence:** agent commits from remote runners, and work landing while the
  person was away.
- **Misread:** local work may be a sound choice for data rules, cost or hardware.
  Score how long work runs without the person, not where it runs.

## 3. Automate permission decisions

He uses auto mode, where a second Claude decides whether a tool call is allowed.
He corrects it when it blocks something wrongly.

- **Evidence:** permission settings and their history, allow and deny rules.
- **Misread:** turning off all checks is not this practice. The decision is still
  being made, just not by hand.

## 4. Let the agent check its work

He gives Claude an end-to-end way to test: a simulator, a browser, a running
container. He writes "verify" skills for parts of a codebase. He calls this as
relevant as it was a year ago.

- **Evidence:** verification skills, end-to-end tests, screenshots or run output
  attached to pull requests.
- **Misread:** a test suite existed before agents did. Look for agents running it
  and acting on failures.

## 5. Schedule recurring work

Routines handle weekly maintenance: dead code, fuzzing, shipped experiments, CI
speed, bundle size, docs.

- **Evidence:** schedules *and* run history *and* merged results.
- **Misread:** this is where configuration is most often mistaken for use.

## 6. Say what, not how

He used to give exact steps. Now he prompts as he would a coworker: fix the root
causes of all flaky tests, use CI data, be exhaustive, repeat weekly.

- **Evidence:** task descriptions and agent instructions from both periods.
- **Misread:** a short prompt can be vague instead of outcome-based. Look for a
  stated result someone could check. Detailed constraints are fine; prescribed
  steps are the thing to notice.

## 7. Give the agent your tools and context

When Claude makes a wrong call he asks what context it lacked. He keeps GitHub,
Datadog, Slack, BigQuery, Google Docs and others connected.

- **Evidence:** connected tools, and signs that agents used them.
- **Misread:** a long list of connections is not context. One well-used source
  can matter more.

## 8. Write principles down

He is *experimenting* with product principles, design principles and threat models
in the repository. He says threat models matter most: without one, Claude assumes
the worst and becomes overly conservative.

- **Evidence:** principle documents, their edit history, and decisions citing them.
- **Misread:** a file nobody has touched since the day it was generated.

## 9. Automate review and landing

At Anthropic, he says, Claude does most reviews, fixes for failing builds and
comments, and approvals. He reports better quality as well as less effort.

- **Evidence:** agent reviews, who resolved comments, who approved, defects found.
- **Misread:** human approval may be a legal or policy requirement. That is a
  constraint to record, not a gap.

## 10. Delegate optimization

He gives Claude a number to hit and a way to measure it, such as 90th-percentile
CI time under five minutes, then lets it iterate.

- **Evidence:** a target, before and after measurements, repeated attempts.
- **Misread:** a one-off speedup without a target or measurement.

## 11. Ask for explanations

For unfamiliar code or complex systems he asks for interactive artifacts and
videos, asks follow-up questions, and shares them in reviews.

- **Evidence:** diagrams or walkthroughs linked from reviews and design discussions.
- **Misread:** generated documents that nobody opened. The scale fits this
  practice poorly, so describe one decision that improved as well as, or instead
  of, a level.

## 12. Ask for things that seem too hard

The one he thinks people get wrong most: they use models the way they did when
they started. He asks for the bigger version, stays involved in key architecture
decisions, and if it does not work yet, tries again in a month or two.

- **Evidence:** the size of delegated work across the two periods, and retries of
  things that once failed.
- **Misread:** ambition without checking results. Pair this one with practice 4.
- **Ask:** the "what did you stop asking for?" question belongs here.
