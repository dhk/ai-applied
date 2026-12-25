# Interview and evidence notes: checkout service
Person: Sam. Periods agreed: Early 2026 (2026-01-01 to 2026-03-31) and Late 2026 (2026-10-01 to 2026-12-20).
Interview finished. Sam has agreed to files being written in this folder.

1 Projects: Early, one terminal session, Sam drove each step (seen in PR 12 thread, 2026-02-02). Late, a lead agent split PR 88 into three subagent branches and asked Sam one question (seen, 2026-11-20).
2 Cloud: not discussed, nothing found.
3 Permissions: Late, settings file has allow rules added 2026-10-14 and Sam agreed that routine calls no longer interrupt. Early: nothing found.
4 Checking work: Early, Sam ran tests by hand and pasted failures (PR 15, 2026-02-11). Late, the agent runs the browser test and attaches screenshots (PR 91, 2026-11-28).
5 Recurring work: .github/workflows/weekly-cleanup.yml was added 2026-10-06. No run history was available. Sam: "I think it runs? I've never looked."
6 What not how: Early, issue 9 (2026-01-22) has 14 numbered steps. Late, issue 70 (2026-11-03) states a result and a check. Sam agreed this is typical.
7 Context: Late, the agent read the error tracker while fixing PR 85 (seen, 2026-11-12). Early: nothing found.
8 Principles: docs/SECURITY.md added 2026-10-30, cited in PR 90 review (2026-11-25). Early: no such file existed, and Sam confirmed nobody wrote principles down.
9 Review: Early, a colleague reviewed everything (PR 12, PR 15). Late, agent reviews first, a human must approve because of the payment-card audit (PR 88, PR 91).
10 Optimization: Sam says "it got our build down a lot in November". No measurements found.
11 Explanations: not discussed, nothing found.
12 Hard things: Sam says bigger jobs go to the agent now. No examples checked.

Other answers from Sam:
- Stopped asking AI to fix flaky tests in about March 2026. It kept adding sleeps. Has not tried since.
- Does database migrations by hand on purpose. An agent tried in November 2026 and Sam prefers to own that risk.
- Turning point: the outage on 2026-10-02 led to the screenshots rule (incident doc).
