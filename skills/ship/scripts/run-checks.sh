#!/bin/bash
# Run a repo's full gate in a worktree and record each command's result.
#   run-checks.sh <worktree> <out.md> <spec.md> [--ticket <id>] -- "<cmd>" ["<cmd>" ...]
# Writes <out.md>: one row per command (exit code, last output line), then every AC-n in <spec.md>
# that no test or check cites (with --ticket, only the AC-n its entry under `## Tickets` lists): a file git tracks in the worktree, documents (*.md, *.mdx, *.txt, *.adoc, *.rst)
# left out, so a build output, an untracked file or a note in the docs does not count.
# Exit 0 only when every command passed and every AC-n is cited.
# Exit 2 (RESULT: BLOCKED) when a command could not run at all (exit 126 or 127: not executable or not found):
# a tool that did not run is never reported as clean or as a code failure. Exit 2 from the kit's own checks
# (gate-diff.py, house-style.py, api-diff.sh: "could not run") counts as BLOCKED too.
# Exit 2 (RESULT: BLOCKED) too when no command is given or the spec is missing. A pipeline fails when any
# command in it fails (pipefail).
# Exit 1 (RESULT: RED), before any command runs, when the worktree has uncommitted or untracked files: the
# result would be stamped with a commit that is not what ran, and the builder is the one who commits.
set -u
WT=$1; OUT=$2; SPEC=$3; shift 3
TICKET=""
[ "${1:-}" = "--ticket" ] && { TICKET=${2:?--ticket needs an id}; shift 2; }
[ "${1:-}" = "--" ] && shift
# Nothing to run, or no spec to read the AC-n from, is never GREEN: the gate did not run.
usage_blocked() {
  { echo 'RESULT: BLOCKED'; echo; echo "# Checks not run"; echo; echo "$1"; } > "$OUT"
  exit 2
}
[ $# -gt 0 ] || usage_blocked "No command was given: pass the lint and the full gate after --."
[ -f "$SPEC" ] || usage_blocked "No spec at $SPEC: pass the job's spec.md."
# The result goes on the first line. Written through a temp file: `sed -i` with a `\n` replacement is GNU only.
prepend() {
  { printf '%s\n\n' "$1"; cat "$OUT"; } > "$OUT.tmp" && mv "$OUT.tmp" "$OUT"
}
# The AC-n to cite: the ticket's own list under `## Tickets`, or every AC-n line of the spec.
spec_acs() {
  if [ -z "$TICKET" ]; then
    grep -oE '^AC-[0-9]+' "$SPEC"
  else
    awk -v t="$TICKET" '
      /^## / { in_tickets = ($0 ~ /^## Tickets/); mine = 0; next }
      in_tickets && /^[[:space:]#>*`-]*t[0-9]+([^0-9A-Za-z_]|$)/ {
        s = $0; sub(/^[[:space:]#>*`-]*/, "", s); match(s, /^t[0-9]+/); mine = (substr(s, 1, RLENGTH) == t)
      }
      in_tickets && mine { print }' "$SPEC" | grep -oE 'AC-[0-9]+'
  fi
}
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
  (cd "$WT" && bash -o pipefail -c "$cmd") > "$log" 2>&1
  code=$?
  last=$(grep -v '^[[:space:]]*$' "$log" | tail -n 1 | tr '|' '/' | cut -c1-160)
  case $code in 126|127) blocked=1; last="could not run: $last";; esac
  case $code:$cmd in 2:*gate-diff.py*|2:*house-style.py*|2:*api-diff.sh*) blocked=1; last="could not run: $last";; esac
  echo "| \`$cmd\` | $code | $last |" >> "$OUT"
  [ $code -ne 0 ] && fail=1 && { echo; echo "<details><summary>$cmd</summary>"; echo; echo '```'; tail -n 40 "$log"; echo '```'; echo "</details>"; } >> "$OUT.fail"
  rm -f "$log"
done
missing=""
acs=$(spec_acs | sort -u)
if [ -n "$TICKET" ] && [ -z "$acs" ]; then
  missing=" (the spec's ## Tickets lists no AC-n for $TICKET)"
fi
for ac in $acs; do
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
prepend "$result"
exit $status
