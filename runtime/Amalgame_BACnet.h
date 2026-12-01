/* Amalgame_BACnet.h — runtime header for the amalgame-bacnet package.
 * Forward declarations only : the implementation lives in the @c block
 * of facade.am (with runtime/bacnet.c, the bacnet-stack amalgamation),
 * compiled into libamalgame-pkg-BACnet.a.
 *
 *   import Amalgame.BACnet
 *
 * Return codes : >= 0 ok, -1 timeout or I/O error, -2 refused by the
 * device, -3 malformed answer, -4 bad argument. BACnet.LastError(h). */

#ifndef AMALGAME_BACNET_H
#define AMALGAME_BACNET_H

#include "_runtime.h"
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

int64_t     Amalgame_BACnet_BACnet_Connect(code_string host, int64_t port, int64_t device, int64_t timeoutMs);
void        Amalgame_BACnet_BACnet_Close(int64_t h);
int64_t     Amalgame_BACnet_BACnet_Device(int64_t h);
code_string Amalgame_BACnet_BACnet_LastError(int64_t h);
int64_t     Amalgame_BACnet_BACnet_ReadMany(int64_t h, code_string spec);
double      Amalgame_BACnet_BACnet_Value(int64_t h, int64_t i);
int64_t     Amalgame_BACnet_BACnet_Status(int64_t h, int64_t i);
code_string Amalgame_BACnet_BACnet_ItemError(int64_t h, int64_t i);
int64_t     Amalgame_BACnet_BACnet_Write(int64_t h, int64_t type, int64_t instance, int64_t property, double value, code_string kind, int64_t priority);
code_string Amalgame_BACnet_BACnet_Browse(int64_t h);
code_string Amalgame_BACnet_BACnet_Discover(int64_t localPort, code_string broadcast, int64_t timeoutMs);

code_bool   Amalgame_BACnet_BACnet_ServerStart(code_string host, int64_t port, int64_t device, code_string name);
code_string Amalgame_BACnet_BACnet_ServerLastError(void);
code_bool   Amalgame_BACnet_BACnet_ServerAdd(int64_t type, int64_t instance, code_string name, int64_t units, double value);
void        Amalgame_BACnet_BACnet_ServerSet(int64_t type, int64_t instance, double value);
double      Amalgame_BACnet_BACnet_ServerGet(int64_t type, int64_t instance);
int64_t     Amalgame_BACnet_BACnet_ServerPriority(int64_t type, int64_t instance);
int64_t     Amalgame_BACnet_BACnet_ServerRequestCount(void);

#ifdef __cplusplus
}
#endif

#endif /* AMALGAME_BACNET_H */
