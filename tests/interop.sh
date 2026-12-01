#!/usr/bin/env bash
# BACnet/IP against another implementation : BACpypes3 (pure Python, written
# independently of this package).
#
# Usage : ./tests/interop.sh [amc-binary]       (Linux, macOS)
# Env   : PY, a Python with BACpypes3 (default python3).
#
# Checks :
#   1. the package's client against a BACpypes3 device : Who-Is / I-Am,
#      ReadPropertyMultiple of every kind of value with an unknown object
#      among them, writes with priority read back, relinquish, a write to
#      an input refused, the object list with names and units
#   2. BACpypes3's client against the package's simulator : Who-Is,
#      ReadProperty, ReadPropertyMultiple, the object list, writes with
#      priority and relinquish, a write to an input refused ; the
#      simulator holds its writes

set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
AMC="${1:-$(command -v amc)}"
PY="${PY:-python3}"
if ! "$PY" -c "import bacpypes3.app" 2>/dev/null; then echo "SKIP : $PY has no BACpypes3"; exit 0; fi

DEV_TAG="v0.0.0-dev"; DEV_REV="localdev"
DEV_DIR="$HOME/.amalgame/packages/github.com/amalgame-lang/amalgame-bacnet/${DEV_TAG}_${DEV_REV}"
rm -rf "$DEV_DIR" /tmp/amc-pkg-BACnet*
mkdir -p "$DEV_DIR"
cp "$ROOT/facade.am" "$ROOT/amalgame.toml" "$DEV_DIR/"
cp -r "$ROOT/runtime" "$DEV_DIR/runtime"
WORK="$(mktemp -d)"
trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$WORK" "$DEV_DIR"' EXIT
cd "$WORK"
printf '\n[dependencies.bacnet]\ngit = "github.com/amalgame-lang/amalgame-bacnet"\ntag = "%s"\n' "$DEV_TAG" > amalgame.toml
printf '\n[[package]]\nname = "bacnet"\ngit  = "github.com/amalgame-lang/amalgame-bacnet"\ntag  = "%s"\nrev  = "%s"\n' "$DEV_TAG" "$DEV_REV" > amalgame.lock
cp "$ROOT/tests/interop/bn_tool.am" .
if ! "$AMC" build bn_tool.am -o bn_tool > build.log 2>&1; then grep -iE "error|undefined" build.log | head; echo "FAIL build"; exit 1; fi

PASS=0; FAIL=0
count() { PASS=$((PASS + $(grep -c '^\[PASS\]' "$1"))); FAIL=$((FAIL + $(grep -c '^\[FAIL\]' "$1"))); grep -E '^\[(PASS|FAIL)\]' "$1" | sed 's/^/  /'; }
PORT=47911

echo "── the package's client, BACpypes3's server"
"$PY" "$ROOT/tests/interop/peer.py" server $PORT > peer.log 2>&1 & P=$!
for i in $(seq 50); do grep -q ready peer.log && break; sleep 0.1; done
timeout 60 ./bn_tool client $PORT > out.log 2>&1
kill $P 2>/dev/null; wait $P 2>/dev/null
count out.log

echo "── BACpypes3's client, the package's simulator"
PORT=47913
./bn_tool server $PORT > out.log 2>&1 & T=$!
for i in $(seq 50); do grep -q ready out.log && break; sleep 0.1; done
timeout 60 "$PY" "$ROOT/tests/interop/peer.py" client $PORT > peer.log 2>&1
wait $T
count peer.log
count out.log
grep -E "Traceback|Error" peer.log | head -5

echo ""
echo "PASS: $PASS | FAIL: $FAIL"
[ $FAIL -eq 0 ] && [ $PASS -gt 0 ]
