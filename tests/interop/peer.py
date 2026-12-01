"""The other side of tests/interop.sh : BACpypes3, an independent BACnet
implementation (its device, or its client).

  peer.py server PORT   a BACpypes3 device (instance 999) at 127.0.0.1:PORT
  peer.py client PORT   BACpypes3 as a client of the package's simulator
                        (device 1234 at 127.0.0.1:PORT)
"""
import asyncio
import sys

from bacpypes3.app import Application
from bacpypes3.argparse import SimpleArgumentParser
from bacpypes3.local.analog import AnalogInputObject, AnalogOutputObject, AnalogValueObject
from bacpypes3.local.binary import BinaryInputObject, BinaryOutputObject
from bacpypes3.local.multistate import MultiStateValueObject
from bacpypes3.pdu import Address
from bacpypes3.primitivedata import Real, Null, Unsigned, ObjectIdentifier
from bacpypes3.basetypes import BinaryPV


def check(ok, what):
    print(('[PASS] ' if ok else '[FAIL] ') + what, flush=True)


def app_at(port, instance, name):
    args = SimpleArgumentParser().parse_args(['--address', '127.0.0.1/8:%d' % port, '--instance', str(instance), '--name', name])
    return Application.from_args(args)


async def server(port):
    app = app_at(port, 999, 'BACpypes3 device')
    sf = [0, 0, 0, 0]
    app.add_object(AnalogInputObject(objectIdentifier=('analog-input', 1), objectName='Temperature exterieure', presentValue=12.5, units='degreesCelsius', statusFlags=sf, eventState='normal', outOfService=False))
    app.add_object(AnalogOutputObject(objectIdentifier=('analog-output', 1), objectName='Registre air neuf', presentValue=20.0, units='percent', statusFlags=sf, eventState='normal', outOfService=False, relinquishDefault=20.0))
    app.add_object(AnalogValueObject(objectIdentifier=('analog-value', 1), objectName='Consigne ambiance', presentValue=21.0, units='degreesCelsius', statusFlags=sf, eventState='normal', outOfService=False))
    app.add_object(BinaryInputObject(objectIdentifier=('binary-input', 1), objectName='Filtre colmate', presentValue='active', statusFlags=sf, eventState='normal', outOfService=False, polarity='normal'))
    app.add_object(BinaryOutputObject(objectIdentifier=('binary-output', 1), objectName='Marche CTA', presentValue='inactive', statusFlags=sf, eventState='normal', outOfService=False, polarity='normal', relinquishDefault='inactive'))
    app.add_object(MultiStateValueObject(objectIdentifier=('multi-state-value', 1), objectName='Mode', presentValue=2, numberOfStates=4, statusFlags=sf, eventState='normal', outOfService=False))
    print('ready', flush=True)
    await asyncio.Future()


async def client(port):
    app = app_at(port + 1, 998, 'BACpypes3 client')
    dev = Address('127.0.0.1:%d' % port)
    try:
        iams = await asyncio.wait_for(app.who_is(1234, 1234, dev), 3)
        check(len(iams) == 1 and iams[0].iAmDeviceIdentifier[1] == 1234, 'BACpypes3 : Who-Is to the simulator, I-Am of device 1234')
        v = await app.read_property(dev, 'analog-input,1', 'present-value')
        name = await app.read_property(dev, 'analog-input,1', 'object-name')
        units = await app.read_property(dev, 'analog-input,1', 'units')
        check(abs(v - 18.5) < 1e-6 and str(name) == 'Temperature soufflage' and str(units) == 'degrees-celsius', 'BACpypes3 reads the simulator : %r, %r, %r' % (v, str(name), str(units)))
        res = await app.read_property_multiple(dev, [('analog-input,1', ['present-value', 'object-name']), ('binary-output,1', ['present-value']), ('multi-state-value,1', ['present-value']), ('analog-input,99', ['present-value'])])
        vals = [r[3] for r in res]
        check(abs(vals[0] - 18.5) < 1e-6 and str(vals[2]) in ('active', '1') and vals[3] == 2 and str(getattr(vals[4], 'errorCode', '')) == 'unknown-object', 'BACpypes3 ReadPropertyMultiple, with an unknown object : %r' % ([str(getattr(x, 'errorCode', x)) for x in vals],))
        olist = await app.read_property(dev, 'device,1234', 'object-list')
        check(len(olist) == 8, 'BACpypes3 reads the object list : %d objects' % len(olist))
        await app.write_property(dev, 'analog-value,1', 'present-value', Real(22.5), priority=8)
        await app.write_property(dev, 'binary-output,1', 'present-value', BinaryPV('inactive'), priority=8)
        await app.write_property(dev, 'multi-state-value,1', 'present-value', Unsigned(3), priority=8)
        check(abs(await app.read_property(dev, 'analog-value,1', 'present-value') - 22.5) < 1e-6, 'BACpypes3 writes REAL at priority 8, read back')
        await app.write_property(dev, 'analog-value,1', 'present-value', Null(()), priority=8)
        check(abs(await app.read_property(dev, 'analog-value,1', 'present-value') - 19.0) < 1e-6, 'BACpypes3 relinquishes priority 8 : the default comes back')
        # The error comes back as the result (or raised, depending on the version).
        try:
            r = await app.write_property(dev, 'analog-input,1', 'present-value', Real(5.0), priority=8)
        except BaseException as e:      # bacpypes3's Error is not an Exception
            r = e
        check('write-access-denied' in str(getattr(r, 'errorCode', r)), 'BACpypes3 : write to an input refused (%s)' % getattr(r, 'errorCode', r))
        print('done', flush=True)
    except Exception as e:
        check(False, 'BACpypes3 client : %r' % e)
    finally:
        app.close()


if __name__ == '__main__':
    mode, port = sys.argv[1], int(sys.argv[2])
    asyncio.run(server(port) if mode == 'server' else client(port))
