#!/usr/bin/env python3
"""Blind-ish A/B trial of a skill/plugin with headless Claude Code. The user runs this, not the agent.

  python3 trial.py SPEC.json [--model sonnet] [--n 3] [-j 3] [--out DIR] [--dry-run]
  python3 trial.py --report DIR          # re-summarize finished runs, no API spend
  python3 trial.py --selftest            # no API spend

SPEC.json:
  {"arms":  {"baseline": {}, "x": {"plugin_dir": "..."}, "y": {"skill_dir": "..."}, "z": {"append": "one-line prompt"}},
   "tasks": [{"id": "t1", "prompt": "...", "files": {"a.py": "..."}, "check": "check_t1.py"}]}
"check" is a script next to SPEC.json, run as `python3 -I check WORKSPACE`. Exit 0 = task done.
Each cell gets a fresh git workspace. Arms are isolated from the user's own plugins and hooks
(--setting-sources project,local --strict-mcp-config), so the baseline is not secretly treated.
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # no __pycache__ inside the skill folder
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import change, rate  # noqa: E402

CACHE = os.path.expanduser("~/.cache/quack/trial")


def git(ws, *a):
    return subprocess.run(["git", "-C", ws, *a], capture_output=True, text=True, check=True).stdout


def setup(ws, task, arm):
    os.makedirs(ws)
    for rel, text in task.get("files", {}).items():
        os.makedirs(os.path.dirname(os.path.join(ws, rel)) or ws, exist_ok=True)
        with open(os.path.join(ws, rel), "w") as f:
            f.write(text)
    if arm.get("skill_dir"):  # a standalone skill loads as a project skill
        src = os.path.expanduser(arm["skill_dir"])
        shutil.copytree(src, os.path.join(ws, ".claude/skills", os.path.basename(src.rstrip("/"))))
    with open(os.path.join(ws, ".gitignore"), "w") as f:
        f.write(".claude/\n__pycache__/\n")
    git(ws, "init", "-q")
    git(ws, "add", "-A")
    git(ws, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "start", "--allow-empty")


def command(task, arm, model):
    cmd = ["claude", "-p", task["prompt"], "--model", model, "--output-format", "json",
           "--setting-sources", "project,local", "--strict-mcp-config", "--no-session-persistence",
           "--permission-mode", "acceptEdits"]
    if arm.get("plugin_dir"):
        cmd += ["--plugin-dir", os.path.expanduser(arm["plugin_dir"])]
    if arm.get("append"):
        cmd += ["--append-system-prompt", arm["append"]]
    return cmd


TEST_FILE = re.compile(r"(^|/)(tests?/|test_[^/]*$|[^/]*_test\.\w+$)")
MAIN = re.compile(r"\s*if __name__ == ['\"]__main__['\"]\s*:")


def split_lines(diff):
    """Unified diff -> (code lines, test lines) added, blank lines not counted. Tests are test files and
    `__main__` blocks that assert. Tests inside ordinary functions count as code."""
    files, cur = {}, None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            cur = files.setdefault(line[6:] if line.startswith("+++ b/") else line[4:], [])
        elif line.startswith("+") and cur is not None and line[1:].strip():
            cur.append(line[1:])
    code = test = 0
    for name, lines in files.items():
        if TEST_FILE.search(name):
            test += len(lines)
            continue
        cut = next((i for i, x in enumerate(lines) if MAIN.match(x)), len(lines))
        tail = lines[cut:]
        if any(re.match(r"\s*assert\b", x) for x in tail):
            code, test = code + cut, test + len(tail)
        else:
            code += len(lines)
    return code, test


def added_lines(ws):
    git(ws, "add", "-A")
    return split_lines(git(ws, "diff", "--cached", "--no-color", "--no-ext-diff", "-U0", "HEAD"))


def run_cell(spec_dir, out, task, arm_name, arm, r, model):
    cell = f"{task['id']}__{arm_name}__{r}"
    res_path = os.path.join(out, "cells", cell + ".json")
    if os.path.exists(res_path):  # resume: finished cells are not re-run
        return json.load(open(res_path))
    ws = os.path.join(out, "ws", cell)
    shutil.rmtree(ws, ignore_errors=True)
    setup(ws, task, arm)
    t0 = time.time()
    p = subprocess.run(command(task, arm, model), cwd=ws, capture_output=True, text=True, timeout=900)
    try:
        j = json.loads(p.stdout)
    except json.JSONDecodeError:
        j = {"is_error": True, "result": (p.stdout + p.stderr)[-500:]}
    u = j.get("usage") or {}
    loc, test_loc = added_lines(ws)
    res = {"task": task["id"], "arm": arm_name, "rep": r, "model": model, "loc": loc, "test_loc": test_loc,
           "cost": j.get("total_cost_usd"), "time_s": (j.get("duration_ms") or 1000 * (time.time() - t0)) / 1000,
           "turns": j.get("num_turns"), "error": bool(j.get("is_error")),
           "tokens": sum(u.get(k) or 0 for k in ("input_tokens", "output_tokens",
                                                 "cache_read_input_tokens", "cache_creation_input_tokens"))}
    if task.get("check"):
        c = subprocess.run([sys.executable, "-I", os.path.join(spec_dir, task["check"]), ws],
                           capture_output=True, text=True, timeout=120)
        res["pass"], res["check_log"] = c.returncode == 0, (c.stdout + c.stderr)[-300:]
    os.makedirs(os.path.dirname(res_path), exist_ok=True)
    json.dump(res, open(res_path, "w"), indent=1)
    print(f"{cell}: loc={res['loc']} pass={res.get('pass')} cost={res['cost']} t={res['time_s']:.0f}s", flush=True)
    return res


def report(cells):
    """Per arm vs baseline: pooled/median change of per-task means, and completion rate."""
    arms = sorted({c["arm"] for c in cells}, key=lambda a: (a != "baseline", a))
    tasks = sorted({c["task"] for c in cells})

    def mean(task, arm, key):
        v = [c[key] for c in cells if c["task"] == task and c["arm"] == arm and c.get(key) is not None]
        return sum(v) / len(v) if v else None

    for arm in arms:
        done = [c for c in cells if c["arm"] == arm and "pass" in c]
        k = sum(c["pass"] for c in done)
        line = f"\n### {arm}: {len([c for c in cells if c['arm'] == arm])} cells"
        if done:
            r = rate(k, len(done))
            line += f", tasks completed {k}/{len(done)} ({r['rate %']:.0f}%, 95% CI {r['95% CI %'][0]:.0f}-{r['95% CI %'][1]:.0f}%)"
        tl = [c["test_loc"] for c in cells if c["arm"] == arm and "test_loc" in c]
        if tl:
            line += f"; test lines {sum(tl) / len(tl):.1f}/cell in {sum(1 for x in tl if x)} cells (not in loc)"
        print(line)
        if arm == "baseline":
            continue
        for key in ("loc", "tokens", "cost", "time_s"):
            pairs = [(b, t) for b, t in ((mean(x, "baseline", key), mean(x, arm, key)) for x in tasks)
                     if b and t is not None]
            if len(pairs) >= 2:
                d = change(pairs)
                ci = d["pooled 95% CI (task bootstrap)"]
                print(f"  {key:7s} pooled {d['pooled (sum T / sum B)']:+6.1f}%  median task {d['median per-task %']:+6.1f}%  "
                      f"CI {ci[0]:+.0f}..{ci[1]:+.0f}%  (n tasks={len(pairs)})")
    print("\nPer task, completed/cells:")
    for x in tasks:
        print(f"  {x:14s} " + "  ".join(
            f"{a}={sum(c.get('pass', False) for c in cells if c['task'] == x and c['arm'] == a)}/"
            f"{sum(1 for c in cells if c['task'] == x and c['arm'] == a)}" for a in arms))


def load_cells(out):
    d = os.path.join(out, "cells")
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d))] if os.path.isdir(d) else []


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory(dir=os.path.expanduser("~")) as t:
        ws = os.path.join(t, "ws")
        setup(ws, {"files": {"a.py": "x = 1\n"}}, {})
        with open(os.path.join(ws, "a.py"), "a") as f:
            f.write("y = 2\nz = 3\n")
        assert added_lines(ws) == (2, 0)
    d = ("+++ b/a.py\n+def f():\n+    return 1\n+\n+if __name__ == \"__main__\":\n+    assert f() == 1\n"
         "+++ b/b.py\n+x = 1\n+if __name__ == '__main__':\n+    print(x)\n+++ b/tests/t.py\n+assert 1\n")
    assert split_lines(d) == (5, 3), split_lines(d)  # a.py: 2 code + 2 test, b.py: 3 code, tests/: 1 test
    cmd = command({"prompt": "hi"}, {"plugin_dir": "/p", "append": "be lazy"}, "sonnet")
    assert "--setting-sources" in cmd and cmd[cmd.index("--plugin-dir") + 1] == "/p"
    cells = [{"task": t, "arm": a, "loc": l, "tokens": 1, "cost": 1, "time_s": 1, "pass": True}
             for t, a, l in [("t1", "baseline", 100), ("t1", "x", 50), ("t2", "baseline", 10), ("t2", "x", 10)]]
    report(cells)
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec", nargs="?")
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("-j", type=int, default=3)
    ap.add_argument("--out")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--report")
    ap.add_argument("--recount", help="recount loc/test_loc of an existing trial dir from its workspaces")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.recount:
        d = os.path.join(a.recount, "cells")
        for name in sorted(os.listdir(d)):
            c = json.load(open(os.path.join(d, name)))
            c["loc"], c["test_loc"] = added_lines(os.path.join(a.recount, "ws", name[:-5]))
            json.dump(c, open(os.path.join(d, name), "w"), indent=1)
        return report(load_cells(a.recount))
    if a.report:
        return report(load_cells(a.report))
    spec = json.load(open(a.spec))
    out = a.out or os.path.join(CACHE, time.strftime("%Y%m%d-%H%M%S"))
    jobs = [(t, an, arm, r) for r in range(a.n) for t in spec["tasks"] for an, arm in spec["arms"].items()]
    print(f"{len(jobs)} cells, model={a.model}, out={out}")
    if a.dry_run:
        for t, an, arm, r in jobs[:len(spec["tasks"]) * len(spec["arms"])]:
            print(an, t["id"], " ".join(command(t, arm, a.model)[:2]), "...", " ".join(command(t, arm, a.model)[3:]))
        return
    spec_dir = os.path.dirname(os.path.abspath(a.spec))
    with cf.ThreadPoolExecutor(a.j) as ex:
        futs = [ex.submit(run_cell, spec_dir, out, t, an, arm, r, a.model) for t, an, arm, r in jobs]
        for f in cf.as_completed(futs):
            if f.exception():
                print("cell failed:", f.exception(), flush=True)
    report(load_cells(out))
    print(f"\nraw cells and workspaces: {out}")


if __name__ == "__main__":
    main()
