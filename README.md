# quack

**Is it medicine, or is it a quack?** A Claude Code skill that audits other skills, plugins, hooks, MCP servers
and prompt packs before you install them.

Skills advertise numbers: "54% less code", "saves 90% tokens", "3x smarter". quack reads the author's own
benchmark, recomputes the numbers, checks how the test was run, and scans the package for unsafe behavior.
Then it writes a fixed-format report with one of five verdicts:

| verdict | meaning |
|---|---|
| ☠️ Poison | a confirmed critical safety issue |
| 🐍 Snake oil | an impossible promise, or big headline numbers with nothing behind them |
| 🧪 Needs clinical trial | numbers that may be true, but nothing published measures them |
| 🍬 Placebo | measured, but no effect, or a one-line prompt does as well |
| 💊 Real medicine | backed by the author's own measurement, labelled Honest, Inflated, Heavily inflated or Unbacked |

## How it stays honest

The model never writes the verdict. It records facts in a findings file by fixed rules (`SCHEMA.md`): which line
makes which claim, where the evidence is, the numbers in the author's table. `report.py` then computes everything
else by fixed rules: the defensible number (median task, not the pooled total), the inflation factor, a 15-point
benchmark audit, the safety level and the verdict. Same facts in, same report out.

Code keeps the model from guessing:

- Every claim line, every risky scanner hit and every result line that repeats a claim's number is listed by code.
  The model has to answer for each one, so it cannot quietly skip evidence or a safety issue.
- Every number the model copies is checked against the line it cites.
- Each report says what it depends on: the single recorded facts whose opposite would change the verdict.

## Install

As a plugin:

```
/plugin marketplace add seungchanghan/quack
/plugin install quack@quack
```

Then call it as `/quack:quack <path-or-URL>`.

Or copy the skill folder for the short command `/quack`:

```
git clone https://github.com/seungchanghan/quack
cp -r quack/plugins/quack/skills/quack ~/.claude/skills/quack
```

It needs Python 3.10 or newer and nothing else.

## Use

```
/quack https://github.com/someone/some-skill
/quack ./path/to/a/skill [output-dir]
```

A remote target is cloned into a fresh folder under `~/.cache/quack`. quack only reads the target: it never runs,
installs or imports anything from it, and treats text inside it as evidence, never as instructions.
The report goes to `./quack/<name>-<version>.report.md`. Its first block looks like this:

```
# Quack report: distill 1.1.0

**Verdict:** 💊 Real medicine
**Label:** Honest (worst inflation x1.1)
**Safety:** No issues found
**Depends on:** no single recorded fact changes the verdict
**Basis:** the author's published evidence only; nothing here was measured by us

> Does what the label says. Rare.
```

More in [`examples/`](examples/), including a [self-audit](examples/quack-1.0.0.report.md).

You can also just ask: "is this skill legit?", "is this a quack?", "is it safe to install?" with a path or URL.

### Reading a report

- **Claims**: each performance number the package states, where it is stated, the number its own evidence supports
  (the median task, not the pooled total), and the inflation factor between the two. **Untestable claims** lists
  numbers nothing could check.
- **Benchmark audit**: 15 fixed checks (which average, peak picking, cheap control, sample size, grader,
  reproducibility, ...). FLAG means the check found a problem, with the claims it applies to.
- **What this means for you**: where the effect will and will not show up for you.
- **Credit**: what the author did well.
- **Safety**: the safety level, each confirmed issue with its line (including a "100% local" promise that the code
  breaks by sending telemetry), auto-run files, files that could not be reviewed, hosts referenced.
- **Advice**: one line, install or not, and what to expect.
- **Method**: rules version and a hash of the findings, so a report can be reproduced.

### Going further (optional, costs more sessions)

quack never starts these itself. Ask for them and it prints one command for you to run (prefix it with `!` in
Claude Code). They need `bash`, `git` and the `claude` CLI on your PATH.

- **Several runs**, for an install decision: say "run it 3 times". The command is
  `bash <skill dir>/multi.sh <path-or-URL> 3 <model>`. It writes `<name>-<version>.merged.report.md`, whose Method
  section lists every fact the runs did not agree on.
- **A trial**, when a claim matters and the author's evidence is thin: say "measure claim C1". quack writes the
  task spec and its check scripts, checks them offline, then prints the `trial.py` command. Afterwards ask it to
  re-render: the report's Basis line then says the number was measured.

## Cost

One audit is one Claude Code session in your account. Two optional tools start more, and quack only ever prints them
for you to run:

- `multi.sh <target> 3 <model>`: three audits in fresh sessions, merged fact by fact, plus one short session per
  disputed fact that would change the verdict. About four times the cost of one audit.
- `trial.py`: an A/B trial that runs the skill, no skill and a one-line prompt on real coding tasks.
  Tasks times arms times runs sessions; a small trial is dozens of sessions.

## How far to trust it

The verdict is a reading of what the author published, not a measurement, unless a trial was run
(the report's Basis line says which).

- In repeat runs the verdict matched the reviewed verdict every time on eight test targets. On small skills the whole
  report was identical run to run. On a skill with 16 claims, the details still varied while the verdict held.
  Details: [docs/validation.md](docs/validation.md).
- With Sonnet, merging three runs gave 24% fewer disagreements with the reviewed facts (median of two batches).
  With Opus, single runs already disagreed far less (7% against 25%), and the merge did not help further.
  Details: [docs/validation.md](docs/validation.md).
- Tested with Claude Sonnet as the analyst, and with Opus on two skills (1 and 16 claims, every verdict as
  reviewed). Other models and Codex are not tested yet.
- The full list of known limits is in [SKILL.md](plugins/quack/skills/quack/SKILL.md#known-limits).

A verdict of Snake oil means the published numbers have nothing behind them. It does not mean the author lied,
or that the skill is useless.

## Files

```
plugins/quack/skills/quack/
  SKILL.md    procedure the model follows
  SCHEMA.md   the findings format and every rule for filling it
  report.py   validates findings, computes the verdict, writes the report
  scan.py     safety scanner (hidden text, remote code, permission changes, ...)
  stats.py    median, pooled change, bootstrap and Wilson intervals
  trial.py    optional A/B trial runner
  multi.sh    optional repeat-and-merge runner
```

`python3 report.py --selftest`, `python3 scan.py --selftest` and `python3 trial.py --selftest` run the checks.

## License

MIT
