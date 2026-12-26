#!/usr/bin/env bash
# Run /quack N times (odd, default 3) in fresh headless sessions, merge the findings
# fact by fact, and write the merged report. Spawns paid Claude sessions: the user runs this.
# Usage: multi.sh <target path or git URL> [n=3] [model=sonnet] [out-dir=./quack/<name>-<time>]
set -u
TARGET=$1 N=${2:-3} MODEL=${3:-sonnet}
SKILL=$(cd "$(dirname "$0")" && pwd)
# The skill's command: /quack when copied to ~/.claude/skills, /quack:quack when installed as a plugin.
CMD=${QUACK_CMD:-$([ -f "$HOME/.claude/skills/quack/SKILL.md" ] && echo /quack || echo /quack:quack)}
case "$TARGET" in  # the sessions may not run git, so a remote target is cloned once here
  http://*|https://*|git@*)
    D=$(mkdir -p "$HOME/.cache/quack" && mktemp -d -p "$HOME/.cache/quack") &&
      git clone -q --depth 1 -- "$TARGET" "$D/t" || exit 1
    TARGET=$D/t ;;
esac
OUT=${4:-$PWD/quack/$(basename "$TARGET")-$(date +%Y%m%d-%H%M%S)}
mkdir -p "$OUT"
for i in $(seq 1 "$N"); do
  mkdir -p "$OUT/run$i"
  # Writes only inside its own run folder (Edit rules cover Write); Bash only for the three quack tools.
  ( cd "$OUT/run$i" && claude -p --model "$MODEL" --no-session-persistence \
      --allowedTools Read Grep Glob "Edit(./**)" "Bash(python3 -I $SKILL/scan.py:*)" "Bash(python3 -I $SKILL/report.py:*)" \
        "Bash(python3 -I $SKILL/stats.py:*)" "Bash(ls:*)" "Bash(mkdir:*)" \
      -- "$CMD $TARGET $OUT/run$i" > "$OUT/run$i/chat.md" 2> "$OUT/run$i/err.log"
    echo "run $i exit=$?" ) &
done
wait
shopt -s nullglob
F=("$OUT"/run*/*.findings.json)
if [ ${#F[@]} -eq 0 ]; then
  echo "no findings written. Last error:"; tail -c 300 "$OUT"/run1/err.log "$OUT"/run1/chat.md 2>/dev/null
  exit 1
fi
M=$OUT/$(basename "${F[0]}" .findings.json).merged
python3 -I "$SKILL/report.py" --merge "${F[@]}" -o "$M.findings.json" || exit 1
# A split that changes the verdict gets one focused question in a fresh session, not another full run:
# the same blind spot that split the runs is less likely to repeat on a narrow question with the places named.
mkdir -p "$OUT/disputes"
CHOOSE=""
for D in $(python3 -I "$SKILL/report.py" --disputes "$M.findings.json" "$OUT/disputes"); do
  ( cd "$OUT/disputes" && claude -p --model "$MODEL" --no-session-persistence --allowedTools Read Grep Glob \
      -- "$(cat "$D.prompt")" > "$D.answer" 2> "$D.err" ) &
done
wait
for A in "$OUT"/disputes/*.answer; do
  [ -f "$A" ] || continue
  L=$(grep -E '^[[:space:]*]*[AB][[:space:]*.]*$' "$A" | tail -1 | tr -cd 'AB')
  [ -n "$L" ] && CHOOSE="$CHOOSE$(basename "$A" .answer)=$L,"
done
if [ -n "$CHOOSE" ]; then
  echo "disputes settled: $CHOOSE"
  python3 -I "$SKILL/report.py" --merge "${F[@]}" -o "$M.findings.json" --choose "$CHOOSE" || exit 1
fi
python3 -I "$SKILL/report.py" "$M.findings.json" -o "$M.report.md" --user-model "$MODEL"
echo "OUT=$OUT"
