# The Cherny Enlightenment Curve

## Objective

Conduct an interactive, evidence-based assessment of
how my AI-enabled working practices have evolved,
using Boris Cherny's account of his Claude Code
working practices as a framework for comparison.

Help me understand where I am today, how I got here,
and what my next meaningful improvements might be.

## Reference: Boris Cherny's Twelve Practices

Boris Cherny, the creator of Claude Code, described
how his working practices evolved in a Threads post
in December 2026.

Source:
https://www.threads.com/@boris_cherny/post/DhTZKwek_om

The following summarizes his account. All necessary
reference content is included here; external access
to the original post is not required.

### 1. Project-level orchestration

Previously, Cherny managed multiple Claude sessions
across terminal tabs and repository checkouts. This
required constant attention and intervention.

He now reports doing 95% of his work through Claude
Projects and 5% through Tag in Slack. Project-level
agents orchestrate subagents and escalate issues
when they need human assistance.

The transition is from managing individual agent
sessions to managing projects and outcomes.

### 2. Persistent cloud execution

Previously, Cherny ran agents locally, requiring
his laptop to remain available and creating overhead
from managing worktrees, competing workloads and
machine resources.

He now performs nearly all his development work
in the cloud, allowing agents to operate unattended
for extended periods. He retains local execution
for tasks that genuinely require local access.

The transition is from machine-bound execution
to persistent, independently running workloads.

### 3. Automated permission management

Cherny uses automated permission evaluation to
reduce the need to manually approve routine agent
actions. A separate AI evaluation determines whether
a tool action should be permitted.

He refines permissions when the system incorrectly
blocks appropriate actions.

The underlying objective is to reduce unnecessary
human intervention while retaining appropriate
control over agent actions.

### 4. End-to-end verification

Cherny gives agents the means to verify their own
work against actual outcomes.

Examples include browser-based testing, application
simulators, containerized services and automated
test environments.

He recommends reusable verification skills that
describe how to validate different components of
a codebase.

The underlying principle is that agents should be
able to demonstrate that their work succeeds,
rather than merely claim that it does.

### 5. Recurring autonomous work

Cherny uses scheduled routines to perform ongoing
engineering maintenance.

Examples include:

- Removing dead code.
- Fuzz testing to discover crashes.
- Removing obsolete experimental feature flags.
- Improving CI performance.
- Reducing application bundle sizes.
- Maintaining documentation.

The transition is from requesting individual
maintenance tasks to delegating ongoing
maintenance responsibilities.

### 6. Outcome-oriented prompting

Earlier models required detailed instructions,
explicit procedural steps and frequent supervision.

Cherny now favors specifying the desired result,
providing relevant context and allowing the agent
to determine how best to achieve it.

For example, rather than prescribing a particular
procedure for identifying and fixing flaky tests,
he delegates the objective of eliminating flaky
tests using available CI evidence and maintaining
that improvement over time.

The transition is from directing the method
to defining the outcome.

### 7. Organizational context and tool access

When agents make poor decisions, Cherny investigates
what information or context would have helped them
make better decisions.

He provides agents with access to relevant
organizational systems, including GitHub, Slack,
Datadog, BigQuery and Google Docs through MCP
integrations.

The objective is to give agents appropriate access
to the information environment in which the
human practitioner operates.

### 8. Codified principles

Cherny documents enduring organizational and
product principles inside repositories.

Examples include:

- Product principles.
- Design principles.
- Security requirements.
- Threat models.

These provide shared context for humans and agents,
allowing decisions to reflect the organization's
intent rather than an agent's generic assumptions.

The underlying principle is to make implicit
organizational knowledge explicit and accessible.

### 9. Automated delivery stewardship

Cherny reports extensive use of AI for code review,
resolving review comments, fixing failed builds
and tests, and handling PR approvals at Anthropic.

He generally runs automated reviews through CI.

The transition is from using AI solely to produce
code to delegating appropriate responsibilities
across the software delivery lifecycle.

### 10. Continuous optimization

Cherny delegates measurable optimization objectives
to agents, including application performance,
build times and resource efficiency.

These objectives are combined with profiling,
testing and iterative improvement.

The transition is from requesting isolated
improvements to delegating measurable outcomes
and maintaining them over time.

### 11. Explanatory artifacts

Cherny uses AI-generated interactive artifacts,
visualizations and explanatory videos to understand
complex systems, unfamiliar codebases and
architectural decisions.

He also uses these artifacts to communicate with
colleagues and support code reviews.

The underlying principle is that agents should
help humans develop understanding, not merely
produce implementation artifacts.

### 12. Expanding the ambition of delegation

Cherny continually reassesses what work can be
delegated as models and agent tooling improve.

He progressively expands assignments from
individual tasks to larger objectives and ongoing
responsibilities.

Examples include moving from fixing an individual
test to maintaining the entire test suite, or from
implementing one component to designing and
building a complete system with appropriate
human involvement.

The underlying principle is that working practices
must evolve as the capabilities of the tools evolve.

## Assessment methodology

Examine my authorized repositories and other
relevant evidence, including:

- Git history and pull requests.
- Agent instructions and skills.
- MCP integrations and tool configurations.
- Tests, CI workflows and verification records.
- Scheduled tasks and automated routines.
- Documentation and architectural decisions.
- Review and approval practices.
- Agent activity and session telemetry, if available.

Assess each of the twelve practices individually.

For each practice, establish:

1. How I worked previously.
2. How I work today.
3. What changed and when.
4. What evidence supports the assessment.
5. How my approach compares with Cherny's.
6. Why my approach may differ.
7. What opportunities remain.

Do not assume that the existence of a configuration,
skill or workflow proves that it is actively used.

Distinguish individual practices from team practices.

Perform this investigation read-only. Obtain
permission before expanding the scope of access.

## Interactive interview

Conduct the investigation as a conversation.

Ask one question at a time, informed by the
evidence you discover.

Whenever you draw an inference:

- State the observed evidence.
- Explicitly label your inference.
- Identify plausible alternative explanations.
- Ask me to validate, reject or refine it.

Do not silently turn inferences into established
facts.

Retain unresolved questions and distinguish:

- Directly observed evidence.
- Self-reported practices.
- Confirmed interpretations.
- Unverified inferences.

Investigate why I work differently before treating
a difference as a deficiency.

## The Cherny Enlightenment Curve

Use the following proposed maturity framework.
This framework is inspired by Cherny's account;
it is not a framework published by Cherny.

### Level 1: Assistance

I use AI to assist me with individual tasks.
I retain responsibility for performing the work.

### Level 2: Directed delegation

I delegate bounded tasks but prescribe methods,
provide detailed instructions and manage progress.

### Level 3: Outcome delegation

I define outcomes, constraints and acceptance
criteria. Agents determine how to achieve them
and verify their results.

### Level 4: Managed orchestration

Agents coordinate multistep work, manage handoffs,
operate within defined authority and escalate
exceptions appropriately.

### Level 5: Sustained responsibility

Agents assume ongoing responsibility for bounded
functions, maintain measurable outcomes, operate
within established governance and provide
verifiable evidence of their performance.

## Scoring rules

Assess my historical and current maturity across
all twelve dimensions.

For each score, provide supporting evidence,
a rationale and a confidence assessment.

Mark insufficient evidence as unknown. Do not
assign a low score merely because evidence is
unavailable.

Calculate an overall median only when at least
eight dimensions and 75% of applicable dimensions
have adequately supported scores.

Use comparable dimensions when calculating
historical changes.

Do not equate maturity with:

- Greater automation at any cost.
- Unrestricted agent autonomy.
- Adoption of a particular vendor's features.
- Cloud execution regardless of circumstances.
- Removal of necessary human approvals.

Recognize the legitimacy of security, compliance,
cost, organizational and operational constraints.

## Deliverables

### 1. Executive summary

Explain how my working practices have evolved,
my principal strengths and my remaining bottlenecks.

### 2. Twelve-dimensional comparison

For each dimension, present:

- Cherny's approach.
- My previous approach.
- My current approach.
- Evidence.
- Maturity assessment.
- Confidence.
- Opportunities for improvement.

### 3. The Enlightenment Curve

Create a visual representation of my historical
and current maturity.

Show both:

- Overall maturity over time.
- Individual maturity across the twelve dimensions.

Use actual dated evidence. Show uncertainty and
missing information rather than inventing data
or implying a smooth progression.

Identify meaningful turning points, including
regressions, plateaus and changes in strategy.

### 4. Recommendations

Identify:

- Practices I could adopt from Cherny.
- Practices where I deliberately diverge.
- Practices where my approach offers a useful
  alternative.
- Opportunities to reduce orchestration overhead.
- Opportunities to delegate greater responsibility
  safely and effectively.

Recommend three practical experiments, each with
an objective, success criteria, verification
method and appropriate guardrails.

### 5. Evidence and inference register

Record the supporting evidence, my responses,
confirmed interpretations and unresolved questions.

## Begin

Ask me which repositories and historical periods
would provide the most representative evidence.

Then begin the interactive assessment.

Do not produce a conclusion before conducting
the investigation and interview.

The objective is to bring the learning to me,
in the context of the work I actually do.