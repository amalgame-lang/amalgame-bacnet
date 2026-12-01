# amalgame-bacnet

BACnet/IP for [Amalgame](https://github.com/amalgame-lang/Amalgame) (ASHRAE 135, UDP 47808), over the codecs of [bacnet-stack](https://github.com/bacnet-stack/bacnet-stack) 1.7.0.

- **Client** : finds BACnet devices, reads and writes their objects, and lists them with their names and units.
- **Device** : a simulator, for tests and demos.

It runs on Linux, macOS / BSD and Windows (MinGW-w64).

```
[dependencies.bacnet]
git = "github.com/amalgame-lang/amalgame-bacnet"
tag = "v0.1.0"
```

## Client

```
import Amalgame.BACnet

let h: int = BACnet.Connect("192.168.1.40", 47808, -1, 1000)   // device -1 : asked with Who-Is
let n: int = BACnet.ReadMany(h, "0:1,2:3,3:1,19:1")            // type:instance[:property], ...
if (n < 0) { Console.WriteLine(BACnet.LastError(h)) }
let t: float = BACnet.Value(h, 0)                              // analog-input 1, present-value
if (BACnet.Status(h, 1) != 0) { Console.WriteLine(BACnet.ItemError(h, 1)) }
BACnet.Write(h, 1, 2, 85, 21.5, "real", 8)                     // analog-output 2, priority 8
BACnet.Write(h, 1, 2, 85, 0.0, "null", 8)                      // relinquish priority 8
let objs: string = BACnet.Browse(h)                            // JSON : objects, names, units, values
let found: string = BACnet.Discover(47808, "192.168.1.255", 2000)
```

### Reading

`ReadMany` sends ReadPropertyMultiple, 20 items per request. If a device does not serve it, the handle remembers it and reads with ReadProperty, item by item.

Each item has a status :
- **0** : read ;
- **2** : refused by the device ;
- **3** : malformed answer ;
- **4** : null ;
- **5** : not a number.

An item that is refused does not stop the others. Its reason is given in words, for example `object : unknown-object`.

Numbers come from these types : REAL, Unsigned, Signed, ENUMERATED (binary values 0 / 1), BOOLEAN.

### Writing

`Write` sends WriteProperty. The value is encoded as the type given :

| Kind | Encoded as |
|---|---|
| `"real"` | REAL |
| `"unsigned"` | Unsigned |
| `"signed"` | Signed |
| `"enumerated"` | ENUMERATED |
| `"boolean"` | BOOLEAN |
| `"null"` | relinquishes the priority |

The priority runs from 1 to 16 ; 0 sends none.

If the device refuses, `LastError` gives its error in words, for example `error property : write-access-denied`.

### Discovering

- `Connect(…, -1, …)` asks the device its instance with a unicast Who-Is.
- `Discover` sends a global Who-Is to `address[:port]` and lists the I-Am answers. Devices answer by broadcast on port 47808, so use local port 47808 to hear them all ; port 0 picks a free port, but then you only hear the devices that answer the sender.
- `Browse` reads the device's object list one element at a time, then each object's name, units (for analog objects) and present value.

### Codes and objects

**Return codes** :
- `>= 0` : ok ;
- `-1` : timeout or I/O error (each request is sent twice) ;
- `-2` : refused by the device (error, reject, abort) ;
- `-3` : malformed answer ;
- `-4` : bad argument.

**Object types** :

| Code | Type |
|---|---|
| 0 | analog-input |
| 1 | analog-output |
| 2 | analog-value |
| 3 | binary-input |
| 4 | binary-output |
| 5 | binary-value |
| 8 | device |
| 13 | multi-state-input |
| 14 | multi-state-output |
| 19 | multi-state-value |

**Properties** : 85 present-value, 77 object-name, 117 units.

### Limits

- **No segmentation** : an answer that would need it is refused by the device. Ask fewer items at once.
- **No COV subscriptions** in this version : values are read by polling.

## Simulator

```
BACnet.ServerStart("127.0.0.1", 47808, 1234, "Centrale CTA")
BACnet.ServerAdd(0, 1, "Température soufflage", 62, 18.5)   // units 62 : degrees-celsius
BACnet.ServerSet(0, 1, 19.0)
let sp: float = BACnet.ServerGet(2, 1)                      // what a client wrote
let p: int = BACnet.ServerPriority(2, 1)                    // at which priority
```

- One simulator per process : a device object and up to 256 objects.
- It answers Who-Is, ReadProperty, ReadPropertyMultiple and WriteProperty.
- Writes go to the present value of outputs and values, with the 16-level priority array and relinquish.
- Errors are answered as a device answers them : unknown-object, unknown-property, write-access-denied, invalid-data-type.

## Tests

- `tests/bacnet_smoke.am` : 24 checks, the client against the simulator. It runs on Linux and on Windows 11. Run it with `./tests/run_am_tests.sh [amc]`.
- `tests/interop.sh` : 17 checks against **BACpypes3**, an independent implementation, in both directions :
  - the package's client against a BACpypes3 device ;
  - BACpypes3's client against the package's simulator.

  It needs `PY`, a Python with BACpypes3.

## Licence

This package has two licences :
- its own code is under Apache 2.0 ;
- `runtime/bacnet.c`, the bacnet-stack code it carries, is under GPL-2.0-or-later WITH GCC-exception-2.0. The exception lets you link it into programs under any licence.

See `NOTICE.md`.
