# Quack report: distill 1.1.0

**Verdict:** 💊 Real medicine  
**Label:** Honest (worst inflation x1.1)  
**Safety:** No issues found  
**Depends on:** no single recorded fact changes the verdict  
**Basis:** the author's published evidence only; nothing here was measured by us

> Does what the label says. Rare.

## Claims

| ID | Claim | Where | Metric | Defensible | Inflation | Beyond cheap control | Basis |
|---|---|---|---|---|---|---|---|
| C1 | 62% fewer tokens | `README.md:7` | tokens | -57% | x1.1 | not tested | author's tasks, median task |

Percent = change vs no skill, negative means less. *Defensible* = what the evidence supports (median task, or the author's aggregate when no per-task table exists). *Inflation* = headline / defensible. *Beyond cheap control* = skill vs a one-line prompt, negative means the skill uses less.

## Untestable claims

None.

## Benchmark audit

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Which average | PASS | Headline matches the typical task. |
| 2 | Peak in headline | PASS | No peak values. |
| 3 | Cheap control | FLAG | C1: no one-line-prompt control |
| 4 | Quality published | PASS | Completion is reported next to the savings. |
| 5 | Sample size | FLAG | C1: 1 run/task, 8 tasks |
| 6 | Rate claims | N/A |  |
| 7 | Tier picking | PASS | No weaker task set left out. |
| 8 | Transfer to your model | FLAG | C1: tested model not stated |
| 9 | Grader | PASS | Deterministic or blind grading. |
| 10 | Reproducibility | FLAG | C1: pinned, harness missing |
| 11 | Version measured | FLAG | C1: measured 1.0.0, this is 1.1.0 |
| 12 | Dropped runs | PASS | No runs dropped without explanation. |
| 13 | Headline matches tables | PASS | Recomputed from the tables. |
| 14 | Measured by us | N/A |  |
| 15 | Evidence for every claim | PASS | Every claim has the author's measurement or ours. |

## What this means for you

- All claims: the tested model is not stated. You use opus. The effect on your model is unmeasured.
- C1: two tasks give 52% of the total change. Expect it mainly on similar tasks.

## Credit

- Has a limitations section (`benchmark/README.md:31`).
- Publishes raw per-run data (for C1).

## Safety

- Level: **No issues found**
- Auto-run files: 1 (`plugins/distill/.claude-plugin/plugin.json`)
- Not reviewable: none
- Hosts referenced: 9 (github.com, img.shields.io, localhost, api.star-history.com, keepachangelog.com, semver.org, star-history.com, www.contributor-covenant.org, ...)

## Advice

Install it if the use case fits. Expect the defensible numbers, not the headline.

## Method

Rules `quack-rules/2`. Facts sha256 `395586bcb813`. Every verdict, number and sentence above is computed from the findings file by fixed rules in `report.py`. Claim candidates found by pattern: 5, kept as claims: 1.
