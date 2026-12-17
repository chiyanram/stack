#!/bin/bash
# Run a repo's full gate in a worktree and record each command's result.
#   run-checks.sh <worktree> <out.md> <spec.md> -- "<cmd>" ["<cmd>" ...]
# Writes <out.md>: one row per command (exit code, last output line), then every AC-n in <spec.md>
# that no test or check cites: a file git tracks in the worktree, documents (*.md, *.mdx, *.txt, *.adoc, *.rst)
# left out, so a build output, an untracked file or a note in the docs does not count.
# Exit 0 only when every command passed and every AC-n is cited.
# Exit 2 (RESULT: BLOCKED) when a command could not run at all (exit 126 or 127: not executable or not found):
# a tool that did not run is never reported as clean or as a code failure.
# Exit 1 (RESULT: RED), before any command runs, when the worktree has uncommitted or untracked files: the
# result would be stamped with a commit that is not what ran, and the builder is the one who commits.
set -u
WT=$1; OUT=$2; SPEC=$3; shift 3
[ "${1:-}" = "--" ] && shift
fail=0
blocked=0
SHA=$(git -C "$WT" rev-parse --short HEAD)
dirty=$(git -C "$WT" status --porcelain | head -n 5)
if [ -n "$dirty" ]; then
  { echo 'RESULT: RED'; echo; echo "# Checks at $SHA"; echo
    echo "The worktree has uncommitted or untracked files, so the checks would not test this commit. Commit or remove them:"
    echo; echo '```'; echo "$dirty"; echo '```'; } > "$OUT"
  exit 1
fi
{
  echo "# Checks at $SHA"
  echo
  echo "| command | exit | last line |"
  echo "|---|---|---|"
} > "$OUT"
for cmd in "$@"; do
  log=$(mktemp)
  (cd "$WT" && bash -c "$cmd") > "$log" 2>&1
  code=$?
  last=$(grep -v '^[[:space:]]*$' "$log" | tail -n 1 | tr '|' '/' | cut -c1-160)
  case $code in 126|127) blocked=1; last="could not run: $last";; esac
  echo "| \`$cmd\` | $code | $last |" >> "$OUT"
  [ $code -ne 0 ] && fail=1 && { echo; echo "<details><summary>$cmd</summary>"; echo; echo '```'; tail -n 40 "$log"; echo '```'; echo "</details>"; } >> "$OUT.fail"
  rm -f "$log"
done
missing=""
for ac in $(grep -oE '^AC-[0-9]+' "$SPEC" | sort -u); do
  git -C "$WT" grep -qIE "(^|[^0-9A-Za-z-])$ac( |—|:|-|$)" -- . ':(exclude)*.md' ':(exclude)*.mdx' ':(exclude)*.txt' ':(exclude)*.adoc' ':(exclude)*.rst' || missing="$missing $ac"
done
echo >> "$OUT"
if [ -n "$missing" ]; then
  echo "AC-n that no test or check cites:$missing" >> "$OUT"; fail=1
else
  echo "Every AC-n is cited by a test or check." >> "$OUT"
fi
[ -f "$OUT.fail" ] && { cat "$OUT.fail" >> "$OUT"; rm -f "$OUT.fail"; }
if [ $blocked -eq 1 ]; then result='RESULT: BLOCKED'; status=2
elif [ $fail -eq 0 ]; then result='RESULT: GREEN'; status=0
else result='RESULT: RED'; status=1; fi
sed -i.bak '1s/^/'"$result"'\n\n/' "$OUT" && rm -f "$OUT.bak"
exit $status
