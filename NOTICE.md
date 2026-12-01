# NOTICE — amalgame-bacnet

## Authorship

Copyright 2026 Bastien Mouget. Part of the
[Amalgame](https://github.com/amalgame-lang/Amalgame) ecosystem.
External contributions are paused at the ecosystem level; see the
main repo's `CONTRIBUTING.md` for the policy.

AI tools (Anthropic Claude) were used during development. Per the
project's authorship policy, AI is treated as a tool, not a
co-author at law.

## Licences

This package has two parts, under two licences.

- **The package's own code** — `facade.am`, `runtime/Amalgame_BACnet.h`,
  `tools/`, `tests/` — Apache License 2.0 (`LICENSE`).
- **`runtime/bacnet.c`** — an amalgamation of parts of **bacnet-stack 1.7.0**
  (https://github.com/bacnet-stack/bacnet-stack, tag `bacnet-stack-1.7.0`,
  commit `03acade`), © Steve Karg and the bacnet-stack contributors.
  - Its sources are under **GPL-2.0-or-later WITH GCC-exception-2.0**
    (`LICENSES/GPL-2.0`, `LICENSES/GCC-exception-2.0`).
  - `basic/sys/days.c` is under CC-PDDC (public domain).
  - Each part keeps its own licence header in the file.

  The GCC exception lets the compiled code be linked into programs under
  any licence, without the GPL applying to those programs. Changes to
  these sources, when distributed, fall under the GPL.

## What `runtime/bacnet.c` holds

It holds the BACnet codecs of bacnet-stack, and nothing else :

| Part | Files |
|---|---|
| Primitive encoding | `bacdcode`, `bacint`, `bacreal`, `bacstr`, `bacapp` (BACAPP_MINIMAL) |
| Network layer | `npdu`, BACnet/IP `datalink/bvlc` |
| Services | `rp`, `rpm`, `wp`, `whois`, `iam` |
| Errors | `bacerror`, `abort`, `reject` |
| Their dependencies | `bacaddr`, `bactext`, `datetime`, `hostnport`, `proplist`, `indtext`, `basic/sys/days` |

- **Generated** by `tools/gen-amalgamation.py` from the tag above : the
  headers are inlined and the sources concatenated.
- **Unchanged sources**. One header is left out : `datalink/datalink.h`, the data link selection ; `npdu.c` uses it only in its routing code, compiled out here. Two settings are added at the top : `BACAPP_MINIMAL`,
  and `MAX_APDU 1476` (the BACnet/IP data link).
- **SHA-256** of the generated file : `17a22168cf14ca34ef4c4524a49dfe7878d0f911a5c983a3384a8509fbcdd2db`.

The UDP transport, the request / answer handling (invoke ids, retries,
errors), the ReadPropertyMultiple answer walk, discovery and the device
simulator are this package's code.

## Tests

BACpypes3 (https://github.com/JoelBender/BACpypes3, MIT) is used by the
tests only, as an independent implementation to check against. It is
not distributed.

## Trademarks

"BACnet" is a registered trademark of ASHRAE. This package is not
affiliated with or endorsed by ASHRAE.
