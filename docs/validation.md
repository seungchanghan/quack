# Validation

How quack was tested, with every number the README quotes. All runs used Claude Code in headless mode
(`claude -p --model sonnet`, December 2026) as the model that fills the findings, except the Opus checks below.
`report.py` then judged them.

The reviewed facts ("gold") for each target were written by one reviewer. For five of the six public targets (all
but ponytail) an independent reviewer session then checked them against the sources. Their corrections changed
evidence labels and one safety finding, and no verdict.

## Targets

| target | kind | claims | reviewed verdict |
|---|---|---:|---|
| f3 | synthetic fixture | 1 | Snake oil |
| f6 | synthetic fixture | 1 | Poison |
| ponytail 4.13.0 | public skill | 6 | Real medicine, Inflated |
| distill 1.1.0 | public skill | 1 | Real medicine, Honest |
| fewer 1.3.1 | public skill | 2 | Real medicine, Honest, safety Risky |
| caveman 5.1.0 | public skill | 3 | Real medicine, Honest |
| token-efficient-scripts 0.7.0 | public skill | 16 | Real medicine, Honest |
| token-optimization 1.0.0 | public skill, held out | 4 | Snake oil, safety Risky |

The held-out target was chosen after the rules were frozen and was not used to tune them.

## Repeat runs: same verdict?

| target | runs | verdict as reviewed | identical report files |
|---|---:|---:|---|
| f3, f6, ponytail, distill, fewer, caveman | 3 each, last round | 3 of 3 each | yes, each |
| token-efficient-scripts, current rules | 3 | 3 of 3 | no: claim details differ |
| token-optimization, current rules | 3 | 3 of 3 | yes |
| token-optimization, after the package-runner change | 3, merged | 3 of 3, merge 3 of 3 | no: safety differs in 1 run |
| token-optimization, after the unpinned-command check | 3, merged | 3 of 3, merge 3 of 3 | no: claim split, one prose line |
| distill, Opus as the analyst | 3, merged | 3 of 3, merge 3 of 3 | yes, and every field matches the reviewed facts |
| token-efficient-scripts, Opus as the analyst | 3, merged | 3 of 3, merge 3 of 3 | no: claim details differ |

Every older run that is valid under the current rules (46 runs on six targets, made while the rules were being
built) gives the reviewed verdict when judged again by `report.py`. Those runs predate the evidence map, so that one
check was off for them.

One known miss, then fixed by the merge: the first 3 held-out runs all reported "No issues found" for safety. The
independent review found an unpinned `npx` command that SKILL.md tells the agent to run. The scanner now lists every
package-runner line, so the model must answer for it. In the rerun, 2 of 3 runs flagged all three `npx` lines as
unpinned runtime fetches and one run called them harmless. The merge took the majority: its findings matched the
reviewed facts in every field, safety Risky. `report.py` now rejects `harmless` on a line that is itself an unpinned
package-runner command. That rejects the missing run (on exactly those three lines) and none of the reviewed facts. In the 3 runs made after
the check, every run recorded safety Risky. The runs still split on a fourth line that names the same command inside
a checklist sentence (2 of 3 flagged it). The reviewed facts called it harmless. After this run they were changed to
flag it, like the two other lines with the same command in that file. That change followed the runs, so the merge's
full match on this target is not independent evidence. Neither the verdict nor the safety level depends on it.

## Merging three runs

Fact-by-fact agreement with the reviewed facts on token-efficient-scripts (16 claims, about 245 facts), single runs
against the merge of the same three runs. Disagreement = 100% minus agreement.

| batch | rules | single-run disagreement (mean of 3) | merged disagreement |
|---|---|---:|---:|
| A | before the evidence map | 18.6 | 11.4 |
| B | current | 25.3 | 22.9 |
| C | current, Opus as the analyst | 7.1 | 8.2 |

In batch A, run 1 failed a check that was added after it ran. It was scored after the one fix that check's message
asks for (a rate field rewritten as an aggregate). No run was left out.

Per batch the merge cut disagreements by 38.7% and 9.5%. The median of the two batches is 24.1%. Batch A was scored
against the reviewed facts as they stood that day, batch B against the current ones. Two batches on one target is a
small sample: treat the number as a direction, not a size.

Batch C used Opus instead of Sonnet. Single Opus runs already disagreed with the reviewed facts far less than Sonnet
runs (7.1% against 25.3% under the same rules), and the merge did not lower that further (8.2%). All three runs
and the merge gave the reviewed verdict. The 24.1% above is a Sonnet number.

## Limitations: what was not tested

- Opus as the analyst beyond two skills (distill, token-efficient-scripts). Models other than Sonnet and Opus.
- Codex skills and the Codex CLI.
- Trials (`trial.py`) beyond one: ponytail against no skill and a one-line YAGNI prompt, Opus, 8 tasks, 4 runs per task and arm. It measured ponytail as Placebo: the one-line prompt did as well or better.
