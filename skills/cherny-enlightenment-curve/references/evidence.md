# Finding dated evidence

All commands here only read. Run them inside a repository the person has agreed
to share, and set the dates to the agreed periods. Skip any tool that is missing.

```bash
A_START=2026-01-01 A_END=2026-03-31   # earlier period; repeat for the later one
```

## Git

```bash
# How much work, and whose
git shortlog -sn --no-merges --since=$A_START --until=$A_END HEAD

# Commits that credit an agent
git log --since=$A_START --until=$A_END --format='%h %ad %an %s%n    %(trailers:key=Co-Authored-By,valueonly,separator=%x2C )' --date=short

# When agent instructions, skills, tool connections and workflows appeared or changed
git log --date=short --format='%n%ad %h %s' --name-status -- \
  CLAUDE.md AGENTS.md '**/CLAUDE.md' '**/AGENTS.md' .claude .mcp.json .github/workflows docs
```

A missing trailer does not mean no AI was used, and a trailer does not say how
much was delegated. Squash merges can hide both. Use trailers to choose what to
ask about, not to calculate a percentage of AI work.

## GitHub

```bash
# Pull requests in a period, with reviewers and size
gh pr list --state all --limit 200 --search "created:$A_START..$A_END" \
  --json number,title,author,createdAt,mergedAt,additions,deletions,reviews

# Did a scheduled workflow run, and did it succeed?
gh run list --event schedule --limit 50 --json workflowName,createdAt,conclusion
```

GitHub removes old run logs, so an empty result for an early period means
"unknown", not "never ran".

## Claude Code

Project settings live in `.claude/`. Personal settings live in `~/.claude/`, which
is outside the repository: ask first. Session transcripts under
`~/.claude/projects/` need their own explicit yes. With permission, start with
file dates and counts, and open a transcript only for a specific question. Old
transcripts may have been cleaned up, so absence proves nothing.

## Comparing the periods

Check that the work is comparable before reading anything into a difference. A
month of launches and a month of maintenance look different whatever the tools.
Note changes in team size, codebase, job or model, because each is an alternative
explanation for the change you are about to describe.
