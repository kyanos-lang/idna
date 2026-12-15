#!/usr/bin/env bash
# Offline smoke: curated cases + IdnaTestV2 gate (expects idna_smoke_ok + idna_uts46_ok).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ -z "${KYANOS_LIB:-}" ]]; then
  echo "build_smoke: set KYANOS_LIB to your kyanos lib/ directory" >&2
  exit 1
fi

KYANOS="${KYANOS:-kyanos}"
mkdir -p "$ROOT/target"
"$KYANOS" check --manifest-path "$ROOT/kyanos.toml"
"$KYANOS" check --manifest-path "$ROOT/kyanos.smoke.toml"
"$KYANOS" build --manifest-path "$ROOT/kyanos.smoke.toml" -o "$ROOT/target/idna_smoke"
set +e
out="$("$ROOT/target/idna_smoke")"
rc=$?
set -e
echo "$out"
if [[ $rc -ne 0 ]] || ! grep -q "idna_smoke_ok" <<<"$out"; then
  echo "build_smoke: curated FAILED" >&2
  exit 1
fi

"$KYANOS" build --manifest-path "$ROOT/kyanos.linecheck.toml" -o "$ROOT/target/idna_linecheck"
python3 "$ROOT/scripts/run_idnatest_v2.py"
