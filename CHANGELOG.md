# Changelog

## v0.1.0 — 2026-12-01

First version. BACnet/IP over the codecs of bacnet-stack 1.7.0 (vendored amalgamation, `tools/gen-amalgamation.py`).

- Client :
  - `Connect` (device instance given, or asked with a unicast Who-Is), `Device`, `Close` ;
  - `ReadMany` with ReadPropertyMultiple (20 items per request), falling back to ReadProperty, a status per item ;
  - `Value`, `Status`, `ItemError` ;
  - `Write` with priority and relinquish ;
  - `Browse` (object list, names, units, values) ;
  - `Discover` (global Who-Is) ;
  - `LastError` in words (the error class and code, reject and abort reasons named).
- Simulator : `ServerStart`, `ServerAdd`, `ServerSet`, `ServerGet`, `ServerPriority`, `ServerRequestCount`. It answers Who-Is, RP, RPM and WP, with the priority array.
- Tests :
  - `tests/bacnet_smoke.am` 24/24, on Linux and Windows 11 ;
  - `tests/interop.sh` 17/17 against BACpypes3, in both directions.
