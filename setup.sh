#!/usr/bin/env bash
# Preserve the original install invocation. Direct Python usage defaults to preview.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
if command -v python3 >/dev/null; then
    exec python3 -B scripts/install.py --apply "$@"
elif command -v py >/dev/null; then
    exec py -3 -B scripts/install.py --apply "$@"
fi
echo "Python 3.9+ required for setup" >&2
exit 2
