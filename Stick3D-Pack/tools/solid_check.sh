#!/usr/bin/env bash
# usage: bash tools/solid_check.sh <CompositionId> [everyNth=10] [fromFrame-toFrame]
# Fails if any character cuts through a table/desk/other solid prop. Must pass before the final render.
set -e; D="$(cd "$(dirname "$0")/.." && pwd)"; cd "$D/engine"
node scripts/solid_check.mjs "$D/engine" "$1" "${2:-10}" $3
