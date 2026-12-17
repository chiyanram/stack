#!/usr/bin/env bash
# Fails when the committed OpenAPI spec breaks the one on a base ref.
#
# usage: api-diff.sh --repo <dir> --base <ref> --spec <path in repo> [--err-ignore <file>]
#
# Compares <base>:<spec> (git show) with <spec> in the working tree, using `oasdiff breaking --fail-on ERR`.
# Runs a local oasdiff when one is on PATH, else the pinned Docker image.
# --err-ignore: breaks the human approved, a file relative to --repo, one line per break (missing: none accepted):
#   <METHOD> <path> <oasdiff message>, for example: GET /orders/{id} api removed without deprecation
#
# exit 0  no breaking change, or the base ref has no spec yet ("new API, nothing to compare")
# exit 1  a breaking change (oasdiff's messages on stdout)
# exit 2  could not run: bad arguments, bad ref, missing spec, no oasdiff and no Docker,
#         Docker daemon down, or oasdiff failed (bad YAML)
set -euo pipefail

OASDIFF_IMAGE="tufin/oasdiff:v1.42.0"

usage() {
    echo "usage: api-diff.sh --repo <dir> --base <ref> --spec <path> [--err-ignore <file>]" >&2
    exit 2
}

repo="" base="" spec="" ignore=""
while [ $# -gt 0 ]; do
    case "$1" in
        --repo) repo="${2:-}"; shift 2 || usage ;;
        --base) base="${2:-}"; shift 2 || usage ;;
        --spec) spec="${2:-}"; shift 2 || usage ;;
        --err-ignore) ignore="${2:-}"; shift 2 || usage ;;
        *) usage ;;
    esac
done
[ -n "$repo" ] && [ -n "$base" ] && [ -n "$spec" ] || usage

cd "$repo" 2>/dev/null || { echo "api-diff: no such repo: $repo" >&2; exit 2; }
git rev-parse --verify --quiet "$base^{commit}" >/dev/null || { echo "api-diff: unknown base ref: $base" >&2; exit 2; }
[ -f "$spec" ] || { echo "api-diff: no spec in the working tree: $spec" >&2; exit 2; }
if [ -n "$ignore" ] && [ ! -f "$ignore" ]; then
    echo "api-diff: no $ignore yet: no break is accepted"
    ignore=""
fi
if ! git cat-file -e "$base:$spec" 2>/dev/null; then
    echo "api-diff: $base has no $spec: new API, nothing to compare"
    exit 0
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git show "$base:$spec" > "$work/base.yml"
cp "$spec" "$work/revision.yml"
args=(breaking --fail-on ERR)
if [ -n "$ignore" ]; then
    cp "$ignore" "$work/err-ignore.txt"
    args+=(--err-ignore err-ignore.txt)
fi

if command -v oasdiff >/dev/null 2>&1; then
    set +e
    (cd "$work" && oasdiff "${args[@]}" base.yml revision.yml)
    status=$?
    set -e
elif command -v docker >/dev/null 2>&1; then
    # docker exits 1 when its daemon is down: the same code as a break, so check the daemon first.
    if ! docker version --format '{{.Server.Version}}' >/dev/null 2>&1; then
        echo "api-diff: docker is on PATH but its daemon does not answer" >&2
        exit 2
    fi
    set +e
    docker run --rm -v "$work:/specs:ro" -w /specs "$OASDIFF_IMAGE" "${args[@]}" base.yml revision.yml
    status=$?
    set -e
else
    echo "api-diff: neither oasdiff nor docker is on PATH" >&2
    exit 2
fi

case "$status" in
    0) exit 0 ;;
    1) exit 1 ;;
    *) echo "api-diff: oasdiff could not run (exit $status)" >&2; exit 2 ;;
esac
