#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
exe=$(mktemp "${TMPDIR:-/tmp}/yard-engine.XXXXXX")
trap 'unlink "$exe"' EXIT
clang -O2 -fsanitize=undefined -fno-sanitize-recover=undefined -Itools/checks -Iplugins/yard/engine/src/core tools/checks/engine.c -o "$exe"
"$exe"
