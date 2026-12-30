# Verification procedure

Use privileged EXEC mode on each device. Keep the console on R3 during the failure test.

## 1. Check VLANs on SW1

```text
show vlan brief
show interfaces trunk
show interfaces status
```

Expect Fa0/1 in VLAN 12, Fa0/3 in VLAN 23 and both VLANs forwarding on Fa0/2. If neither R2 adjacency forms, check the shared trunk and R2 parent interface first.

## 2. Check each router

```text
show isis neighbors
show isis database
show isis topology
show ip route isis
```

Expect two UP Level 2 neighbors per router and LSPs from all three routers. For a missing adjacency, compare VLAN tags, point-to-point settings and circuit levels on both ends.

## R1 ECMP and VRF checks

Run on R1 in privileged EXEC mode. Compare the results with [R1 forwarding](evidence/r1-ecmp.md) and [VRF-Lite](evidence/vrf-lite.md).

```text
show ip route 10.255.0.3
show ip cef 10.255.0.3 detail
show ip cef exact-route 10.255.0.1 10.255.0.3
show ip cef exact-route 10.0.12.1 10.255.0.3
show ip cef exact-route 10.0.13.1 10.255.0.3
show vrf
show ip arp vrf TEST
show ip arp vrf CUSTOMER-B
ping vrf TEST 172.16.0.2 repeat 10
ping vrf CUSTOMER-B 172.16.0.2 repeat 10
```

## 3. Compare R3 routes and forwarding

```text
ping 10.255.0.1 source Loopback1
show ip route 10.255.0.1
show ip cef 10.255.0.1
show ip cef exact-route 10.255.0.3 10.255.0.1
show ip cef exact-route 10.0.23.2 10.255.0.1
```

Look for both 10.0.13.1 and 10.0.23.1 at cost 20 in the route and both next hops in CEF. Two sample address pairs may hash to the same path. Record the selected paths separately from throughput measurements. On R1 check 10.255.0.3 for next hops 10.0.13.2 and 10.0.12.2.

## 4. Test recovery

Only after confirming both paths, unplug the direct Gi0/1 cable during a repeated R3 loopback probe. Recheck the route and CEF while disconnected. Reconnect the cable and confirm both next hops return.

```text
ping 10.255.0.1 source Loopback1 repeat 1000
```

| R3 observation | Expected next hop(s) | Observed | Probe loss |
|---|---|---|---|
| Both paths | 10.0.13.1 and 10.0.23.1 | Pending | Pending |
| Direct link down | 10.0.23.1 | Pending | Pending |
| Restored | Both | Pending | Pending |

A probe already using R2 may show no loss. Use timestamped probes with a known interval before reporting convergence time. Remove serial numbers, credentials and unrelated configuration from captures.
