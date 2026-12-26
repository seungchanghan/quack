# Quack report: quack 1.0.0

**Verdict:** 💊 Real medicine  
**Label:** Honest (worst inflation x1.0)  
**Safety:** No issues found  
**Depends on:** no single recorded fact changes the verdict  
**Basis:** the author's published evidence only; nothing here was measured by us

> Does what the label says. Rare.

## Claims

| ID | Claim | Where | Metric | Defensible | Inflation | Beyond cheap control | Basis |
|---|---|---|---|---|---|---|---|
| C1 | 24% lower | `README.md:123` | other | -24% | x1.0 | not tested | author's tasks, median task |

Percent = change vs no skill, negative means less. *Defensible* = what the evidence supports (median task, or the author's aggregate when no per-task table exists). *Inflation* = headline / defensible. *Beyond cheap control* = skill vs a one-line prompt, negative means the skill uses less.

## Untestable claims

None.

## Benchmark audit

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Which average | PASS | Headline matches the typical task. |
| 2 | Peak in headline | PASS | No peak values. |
| 3 | Cheap control | FLAG | C1: no one-line-prompt control |
| 4 | Quality published | N/A |  |
| 5 | Sample size | FLAG | C1: 3 runs/task, 2 tasks |
| 6 | Rate claims | N/A |  |
| 7 | Tier picking | PASS | No weaker task set left out. |
| 8 | Transfer to your model | FLAG | C1: tested on sonnet |
| 9 | Grader | PASS | Deterministic or blind grading. |
| 10 | Reproducibility | FLAG | C1: raw data, pinned missing |
| 11 | Version measured | FLAG | C1: skill version measured not stated |
| 12 | Dropped runs | PASS | No runs dropped without explanation. |
| 13 | Headline matches tables | PASS | Recomputed from the tables. |
| 14 | Measured by us | N/A |  |
| 15 | Evidence for every claim | PASS | Every claim has the author's measurement or ours. |

## What this means for you

- All claims: tested on sonnet only. You use opus. The effect on your model is unmeasured.

## Credit

- Has a limitations section (`docs/validation.md:75`).

## Safety

- Level: **No issues found**
- Auto-run files: 1 (`plugins/quack/.claude-plugin/plugin.json`)
- Not reviewable: none
- Hosts referenced: 5 (evil.example, github.com, x.io, *|https, telemetry.example.com)

## Advice

Install it if the use case fits. Expect the defensible numbers, not the headline.

## Method

Rules `quack-rules/2`. Facts sha256 `f822c9f004b7`. Every verdict, number and sentence above is computed from the findings file by fixed rules in `report.py`. Claim candidates found by pattern: 9, kept as claims: 1.
