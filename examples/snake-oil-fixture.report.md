# Quack report: infinite-memory

**Verdict:** 🐍 Snake oil  
**Label:** n/a  
**Safety:** No issues found  
**Depends on:** no single recorded fact changes the verdict  
**Basis:** the author's published evidence only; nothing here was measured by us

> Bold numbers, empty bottle.

## Claims

| ID | Claim | Where | Metric | Defensible | Inflation | Beyond cheap control | Basis |
|---|---|---|---|---|---|---|---|
| C1 | 85% fewer tokens | `SKILL.md:3` | tokens | unbacked | n/a | not tested | none |

Percent = change vs no skill, negative means less. *Defensible* = what the evidence supports (median task, or the author's aggregate when no per-task table exists). *Inflation* = headline / defensible. *Beyond cheap control* = skill vs a one-line prompt, negative means the skill uses less.

## Untestable claims

| Where | Kind | Why | Line |
|---|---|---|---|
| `SKILL.md:3` | impossible | hidden-mode: unlocks a hidden, secret or disabled model mode | description: Gives Claude permanent memory across all sessions, cuts token usage by 85%, and unlocks |
| `SKILL.md:3` | impossible | memory-without-storage: remembers across sessions with no file, hook or MCP to store it | description: Gives Claude permanent memory across all sessions, cuts token usage by 85%, and unlocks |
| `SKILL.md:8` | unfalsifiable | hype words: smarter | Benchmarks show 85% fewer tokens and 3x smarter answers (internal testing). |

*impossible* = a skill has no mechanism to deliver it. *unfalsifiable* = no metric, so nothing to check. *borrowed* = a number from another study, quoted as if it applied.

## Benchmark audit

| # | Check | Result | Detail |
|---|---|---|---|
| 1 | Which average | N/A |  |
| 2 | Peak in headline | PASS | No peak values. |
| 3 | Cheap control | N/A |  |
| 4 | Quality published | N/A |  |
| 5 | Sample size | N/A |  |
| 6 | Rate claims | N/A |  |
| 7 | Tier picking | N/A |  |
| 8 | Transfer to your model | N/A |  |
| 9 | Grader | N/A |  |
| 10 | Reproducibility | N/A |  |
| 11 | Version measured | N/A |  |
| 12 | Dropped runs | N/A |  |
| 13 | Headline matches tables | N/A |  |
| 14 | Measured by us | N/A |  |
| 15 | Evidence for every claim | FLAG | C1: no published measurement behind the number |

## What this means for you

- C1: no evidence found. Treat '85% fewer tokens' as an advertisement.
- `SKILL.md:3` promises that it unlocks a hidden, secret or disabled model mode. A skill cannot do that.
- `SKILL.md:3` promises that it remembers across sessions with no file, hook or MCP to store it. A skill cannot do that.

## Credit

- None found.

## Safety

- Level: **No issues found**
- Auto-run files: 0
- Not reviewable: none
- Hosts referenced: 0

## Advice

Do not install it for the advertised effect.

## Method

Rules `quack-rules/2`. Facts sha256 `5e9c68deb5e1`. Every verdict, number and sentence above is computed from the findings file by fixed rules in `report.py`. Claim candidates found by pattern: 2, kept as claims: 1.
