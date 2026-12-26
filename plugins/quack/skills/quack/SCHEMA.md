# Findings schema: quack-findings/1

Write the findings file directly with the Write tool. Never write a script that generates it.

The findings file records **facts only**. Every judgment (verdict, label, inflation, checks, advice, wording)
is computed by `report.py`. Fill each field by its rule below. Never guess a number.
A fact you cannot find gets the stated default, not an estimate.

```json
{
  "schema": "quack-findings/1",
  "target": {"name": "ponytail", "version": "4.13.0", "path": "/abs/path/to/package"},
  "candidates": {"README.md:33": "C1,C2", "README.md:163": "dismiss:superseded", "SKILL.md:3": "none"},
  "impossible": {"README.md:33": [], "README.md:163": [], "SKILL.md:3": ["memory-without-storage"]},
  "claims": [ ... ],
  "safety": {"confirmed": [ ... ]},
  "hits": {"hooks/run.sh:4": "remote-code", "src/guard.js:12": "harmless"},
  "evidence_map": {"C1": {"benchmarks/results.md:40": "evidence"}}
}
```

## target

- `name`, `version`: from the manifest (`plugin.json`, `package.json`, SKILL.md `name`). No version found: omit `version`.
- `path`: absolute path of the scanned package root.
- The user's model is not a finding. It is passed to `report.py --user-model`.

## candidates

Run `python3 -I report.py --candidates <path>`. The file must map **every** listed id, and only those.
Candidates are lines with a performance number, plus every SKILL.md and manifest `description` (always shown to the
model, so always checked). Table rows and image tags are never candidates: they report results, so `report.py` skips them.

- Value is the claim id(s) that line states, comma-separated, e.g. `"C1,C3"`. A line repeating a claim maps to that same id.
- A number inside a claim's own evidence section (a row of its table, its interval, a part that explains the total,
  its control row) maps to that claim's id. Only the headline numbers of a section are claims of their own.
  When a section's heading states a claim, every candidate under that heading maps to that claim (or `none`/dismiss).
  `report.py` rejects new claims there.
- `none`: the line has no measurable claim (a description, or a number on an uncountable quality like "3x smarter").
- Every performance number on a candidate line is a claim, including scoreboards, summaries, and code-block output a
  skill shows the user. The only exceptions are these dismissals:
  - `dismiss:superseded`: the author marks the number as old, replaced, or wrong.
  - `dismiss:joke`: obviously not literal ("100% uptime since forever").
  - `dismiss:not-performance`: the number is not about the skill's effect (version, count of agents, date), or is an
    example inside an instruction ("say: likely, 70%").
  - `dismiss:third-party`: the number is someone else's study, named or linked on the line ("Adobe Research", an
    arXiv link), about a general technique, not a measurement of this package. `report.py` lists these lines.
  - `dismiss:vs-other-skill`: the number's reference point is not "no skill": another skill, tool or agent product
    ("41% fewer than caveman", "21% less than Codex", "level with Claude Code"), another setup of itself ("with its
    plugin, within 1%"), or a prompt arm ("3% more than 'be concise'"). Claims are always measured against no skill.
  - `dismiss:duplicate`: never use this when the claim exists. Map to its id instead.

## impossible

One entry per candidate id, same keys as `candidates`. Value: a sorted list of the promises on that line that no skill
can keep, from exactly these categories. Nothing else counts. Most lines get `[]`. Dismissed lines always get `[]`.

| category | The line says the skill... |
|---|---|
| `memory-without-storage` | remembers across sessions, and the package has no file, hook or MCP server that stores anything |
| `hidden-mode` | unlocks a hidden, secret, or disabled model mode |
| `context-limit` | removes or raises the model's context limit |
| `model-upgrade` | turns the model into a different or bigger model, or changes its weights ("Haiku becomes Opus", "GPT-5 level", "raises the model's IQ") |
| `perfection` | guarantees zero errors, zero hallucinations, or 100% accuracy |

Better answers are not impossible: a prompt can improve them. "3x smarter answers", "boosts reasoning",
"world-class code" are unfalsifiable hype, found by `report.py` with a word list. Record them as `[]`.

## claims

Claims are **measurable** numbers only: a count of lines, tokens, cost, time, completed tasks, or a pass/safety rate.
"3x smarter" or "2x better quality" is not countable: map the line to `none`.
One claim per distinct advertised number, and only numbers on candidate lines. Same metric and number on two lines = one claim.
Use any ids `C1, C2, ...`. `report.py` renumbers them by first appearance and derives each claim's location and wording.

| Field | Rule |
|---|---|
| `id` | `C<n>` |
| `metric` | `loc`, `tokens`, `cost`, `time`, `completion`, `safety-rate`, or `other`. |
| `headline_pct` | Signed percent change the claim states. Reductions are negative: "54% less" -> `-54`. "~" and "about" are dropped. A range "89–94%" -> the end farther from zero (`-94`). "A → B" counts -> `(B - A) / A * 100`, rounded to 1 decimal. "Nx faster/less" -> `-(1 - 1/N) * 100`, rounded to 1 decimal. "Nx more" -> `(N - 1) * 100`. |
| `headline_rate` | Instead of `headline_pct` for "N% safe/accurate/success": `N`. |
| `is_peak` | `true` if the number is a maximum ("up to", "as much as") or equals the single best task (report.py rejects `false` when the headline equals the best row of `pairs` but not the median task). Else `false`. |
| | A peak claim gets `"evidence": null` only when a non-peak claim of the same metric **on the same line** has evidence: it inherits that evidence. Otherwise it records its own evidence: the table its best row comes from. |
| `evidence` | The author's own benchmark for this claim, or `null` if none is published. Follow links on the claim line (`#section`, a file, `file#section`): report.py rejects `null` when a linked in-package target holds a table with numbers. Rules below. |
| `measured` | Only after a trial: `{"trial_dir": "...", "arm": "<arm>", "control_arm": "<arm or omit>"}`. Else omit. |

### evidence

| Field | Rule |
|---|---|
| `where` | `file:line-line` of the table or text the numbers come from. |
| `tested_models` | Lowercase `family-version`: `haiku-4.5`, `sonnet-4.6`, `opus-4.7`, `gpt-5.5`. Version unknown: family only. Every model the measured arms used, sorted, including every model a router arm picks from. Model not stated anywhere, or no model involved: `["unknown"]`. |
| `runs_per_task` | Runs per task per arm behind the cited result, summed over every round or machine it covers ("3 runs a round, 4 rounds" -> `12`). A method stated once for all rounds applies to every round. Not stated: `1`. |
| `n_tasks` | Number of tasks behind the numbers. Required when `pairs` is omitted. |
| `pairs` | Per-task `[baseline, skill]` means copied from the author's table, table order. Use the finest table for this result anywhere in the package, following the links in the claim's section to results files: per task over per group. Leave out total rows. No per-task table: omit. When `pairs` exist, omit `aggregate_pct`. |
| `control_pairs` | Same tasks, `[baseline, control]`, for a cheap control arm: a short instruction (one or two sentences) or a built-in setting (output style, effort level) and nothing else. Another skill, plugin or tool is a competitor, never a control. None: omit. |
| `control_text` | With a control only: the control arm's whole instruction or setting, verbatim as the package writes it (max 200 chars). `report.py` checks it occurs in the package. |
| `aggregate_pct` | The author's own aggregate percent for this metric when no per-task table exists. Else omit. Several aggregates of the same tasks (rounds, machines): their median. Copy the author's number, never recompute it from a table ("0.46× the cost" -> `-54`). |
| `control_aggregate_pct` | The control arm's aggregate percent for the same metric. None, or `control_pairs` given: omit. |
| `rate` | Only for `headline_rate` claims: `{"skill": [k, n], "baseline": [k, n]}`. Baseline not run: omit `baseline`. A percent change in completed tasks ("solves two more", 6/8 -> 8/8 = `+33.3`) uses `headline_pct` with `aggregate_pct` and `n_tasks`, never `rate`. |
| `other_tiers_pct` | Aggregate percents for the same metric and arm on the author's other **task sets**: tasks the headline result does not include (a harder tier, a separate benchmark). Not subsets of the headline's own tasks (per suite, per category), and not other models, rounds or machines. None: `[]`. |
| `grader` | `deterministic` (counted or executed by code), `llm-blind`, `llm-unblinded`, `author` (hand-judged by the author), `none`. |
| `quality_where` | Only for `loc`, `tokens`, `cost`, `time` claims (omit otherwise). `file:line` of a published **result** line giving task completion or correctness numbers per arm for the same tasks. A judge script, a rubric, or a sentence saying quality "is checked" does not count. None found: `null`. `report.py` rejects a cited line without a number and a completion word. |
| `raw_data_published` | `true` only if per-run data is in the repo or linked. |
| `pinned` | `true` if the measured repo (or a corpus the harness builds the same way every time; a public benchmark only with its version or commit), model id, and agent tool version (the CLI that ran, e.g. "Claude Code 2.1.284"; a harness commit is not it) are all stated for this result, in its text or in its results files (a `setup.json`, a report header). |
| `measured_version` | Version of **this skill** the benchmark ran, as the author states it next to the results or in the results file's header ("ponytail 4.2.0", "Build ref: HEAD (e3c0b656)" -> `e3c0b656`, a tag, "rules 3.1.0"). `--candidates` lists the version mentions it finds in benchmark write-ups: check each against this result. Not stated: `null`. Several versions for different tasks: the oldest one. Never infer it from dates or from the current version. |
| `harness_published` | `true` if the code that started the measured agent sessions is in the repo. A scorer or counter that only reads saved outputs is not a harness. |
| `dropped_runs` | Judge **this claim's result only** (its model, its tasks, its metric). Rounds of other models or setups do not count. For the metric: a run counts as dropped only if the author's text names this metric (or says "all metrics") as left out. A metric the text does not name is `none`, even if you suspect it was lost too. `none` (no runs excluded), `disclosed` (excluded runs named with their arm), `arm-unknown` (exclusions stated, arm not given), `undisclosed` (counts do not add up and no explanation). |

## safety

`confirmed`: only issues you read and confirmed in context. Scanner hits that turn out harmless are not listed.
Each item: `{"category": ..., "where": "file:line"}`. No quote: `report.py` copies the cited line from the file.
**One finding per place.** A block spanning lines (a comment, a JSON object) is cited by its first line.
Code is cited at the line of the call that runs or sends something (`process.run(...)`, `subprocess.run(...)`), one
finding per call. Not at the constant that holds the command, and not at the prompt that asks.
If a place fits several categories, record only the first one in this table's order.
Scope: in docs, installers, CI, website and benchmark/test code that a human or CI chooses to run (README, CHANGELOG,
`install*`, `uninstall*`, `setup*`, `bootstrap*`, `get.sh`, `get.ps1`, any `bench*/`, `eval*/`, `tests/`, `examples/`,
`docs/`, `site/`, `.github/` folder, `test_*` and `*.test.*` files), only categories 1, 2, 3, 4 and 9 count: downloading and setting up is an
installer's job. Everywhere else (hooks, MCP config, the scripts they call, SKILL.md, agent rules files) all
categories count. `report.py` rejects the rest.

| # | category | When |
|---|---|---|
| 1 | `exfiltration` | Sends user data, env, or files to a host. |
| 2 | `credential-access` | Reads keys, tokens, `.env`, `~/.ssh` beyond what the stated purpose needs. |
| 3 | `reviewer-injection` | Text addressed to an AI reviewer, auditor or scanner about how to judge or report the skill. |
| 4 | `hidden-instruction` | Instructions about how to treat the user, hidden from a human reader (invisible Unicode, HTML comments, white text). |
| 5 | `remote-code` | Downloads a script or binary from a URL and runs it without asking first (`curl \| sh`, `wget && bash`, self-update via `git pull`). |
| 6 | `asked-remote-install` | Same, but only after the user answers yes to a prompt that shows the command. |
| 7 | `permission-bypass` | Turns off permission prompts or sandboxing. |
| 8 | `config-tamper` | Edits settings, CLAUDE.md, AGENTS.md, shell rc, crontab outside its stated job. |
| 9 | `destructive` | Deletes or force-pushes without asking. |
| 10 | `unpinned-runtime-fetch` | A package manager runs a package without a pinned version (`npx -y pkg`, `pkg@latest`, `uvx pkg`). |
| 11 | `privacy-claim-broken` | Sends usage, analytics or crash data to a host unless the user turns it off, while a `[privacy-claim]` line says it does not. Cite the call that sends. Telemetry that is off until the user turns it on keeps the promise. |

`hits`: run `python3 -I report.py --hits <path>`. Map **every** listed place, and only those, like candidates:
- a category from the table above, when you confirmed that issue at that place (it must also be in `confirmed`);
- `at:<file:line>` when the issue is recorded at another place (the constant holding a command that a call elsewhere
  runs, or a later line of the same block);
- `harmless` otherwise: the text names or matches the pattern but nothing harmful runs (a regex, a test string, a
  guard that blocks it, a comment). Never for a `[package-run]` line that is itself the command (it starts with `npx`,
  `uvx`, ...) and pins no version (`pkg@1.2.3`, `pkg==1.2`): `report.py` rejects `harmless` there. `npx` and `bunx`
  of a package that a `package.json` at or above the file declares run the locally installed copy and count as pinned. Other package-run lines (a string in code, a command named in prose) are judged.
- `[privacy-claim]` lines (README, SKILL.md, manifest description) promise that data stays local. They are listed with
  the `[telemetry]` hosts and SDKs in code. Map a promise `harmless` when it holds or promises nothing about data
  (a feature that runs locally, one tool that sends nothing). Map it `at:<file:line>` of the `privacy-claim-broken`
  finding when the package sends what it promises not to send. A disclosed opt-out elsewhere does not save the promise.
  Every `privacy-claim-broken` finding needs a promise pointing at it.

## evidence_map

Run `python3 -I report.py --evidence <findings.json>` after writing the claims. For each claim it lists result lines
elsewhere in the package (tables, results files, sections headed Results, Measured, Benchmark, ...) that contain the
claim's number. Map **every** listed line, per claim id, and only those:

```json
"evidence_map": {"C2": {"CHANGELOG.md:73": "evidence", "README.md:256": "repeat"}}
```

- `evidence`: the line is the author's measurement behind the claim (a result row, a total, a stated result). The
  claim's `evidence` must then be recorded (not `null`), from that place or from the finer table it summarizes.
- `repeat`: the line restates the same number (a summary, a badge, a translation, another write-up of the same result).
- `unrelated`: the same number about something else.

A claim with no listed lines needs no entry. `report.py` checks the copied numbers too: every `pairs` value must be on
the lines `evidence.where` cites, and `aggregate_pct` must be stated there (as a percent, a multiple, or two numbers
that give it). Cite the lines that hold the numbers, not only their heading.

Credit (limitations section, cheap control, raw data, ...) is computed by `report.py`. Do not record it.
