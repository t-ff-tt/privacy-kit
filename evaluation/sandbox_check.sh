#!/bin/bash
# Run one of the blind reserve's scripts as R did (the kit's decision 16, its note of
# 2026-11-21, 21:58): in the macOS sandbox of reserve-sandbox.sb (no network, no write
# under the reserve's folder), with a temporary folder of its own as TMPDIR, under the
# harness sandbox_watch.py. Only the verdict, the exit code, the exception's class and the
# harness's counts are printed: never the script's other output, a message or a traceback.
# The harness counts writes under the default reserve folder; a child process is counted,
# not watched. On this macOS the sandbox's denials do not reach the system log.
# Usage: sandbox_check.sh <script.py> [reserve_dir]
# Exit code: 0 only when the script printed exactly PASS.
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
SCRIPT=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")   # absolute, since the run happens in a temporary folder
RESERVE=${2:-$HOME/.local/share/privacy-kit/reserve}
T=$(mktemp -d "${TMPDIR:-/tmp}/reserve-check.XXXXXX") || exit 2
out=$(cd "$T" && TMPDIR="$T/" sandbox-exec -f "$HERE/reserve-sandbox.sb" -D RESERVE="$RESERVE" \
      python3 -I -B "$HERE/sandbox_watch.py" "$T/counts.json" "$SCRIPT" 2>/dev/null)
rc=$?
verdict="not PASS (other output, not shown)"
[ "$out" = "PASS" ] && verdict=PASS
[ "$out" = "FAIL" ] && verdict="not PASS (it printed FAIL)"
counts=$(python3 -I -c 'import json, sys
d = json.load(open(sys.argv[1]))
print("exception: %s; writes into the reserve: %d; network calls: %d; child processes: %d"
      % (d["exception"] or "none", d["reserve_write"], d["network"], d["subprocess"]))' "$T/counts.json" 2>/dev/null || echo "no counts file")
echo "$(basename "$SCRIPT"): $verdict; exit $rc; $counts"
rm -rf "$T"
[ "$verdict" = PASS ]
