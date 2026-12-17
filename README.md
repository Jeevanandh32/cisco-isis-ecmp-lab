# IS-IS and ECMP on physical Cisco routers

[Jeevanandh Ravi](https://github.com/Jeevanandh32) · 3 Cisco 1921 routers · Catalyst 3560-8PC-S · IOS 15.5(3)M5 on R1

Can a two-hop route through R2 share traffic with a direct link? I set the direct cost to 20 and designed the alternate path with two links costing 10 each. The first test establishes a single-path baseline before adding R2.

**Measured on R3** — R1 formed a Level 2 adjacency on Gi0/1. R3 learned 10.255.0.1/32 at cost 20 through 10.0.13.1. Five pings to that next hop returned in 1 ms each. [Console excerpts](evidence/r3-baseline.txt)

**Still to verify** — R2 adjacencies, two installed next hops, traffic distribution and failure recovery. The ping above tested the direct interface only.

## Physical wiring

```mermaid
flowchart TD
 R2["R2"] ---|"Gi0/0 to Fa0/2 · trunk 12, 23"| SW["SW1 · Catalyst 3560"]
 SW ---|"Fa0/1 to Gi0/0 · VLAN 12"| R1["R1"]
 SW ---|"Fa0/3 to Gi0/0 · VLAN 23"| R3["R3"]
 R1 ---|"Gi0/1 to Gi0/1 · direct"| R3
```

## Logical design

| Segment | Endpoint A | Endpoint B | Cost each way |
|---|---|---|---:|
| VLAN 12 | R1 Gi0/0 · 10.0.12.1/30 | R2 Gi0/0.12 · 10.0.12.2/30 | 10 |
| VLAN 23 | R2 Gi0/0.23 · 10.0.23.1/30 | R3 Gi0/0 · 10.0.23.2/30 | 10 |
| Direct | R1 Gi0/1 · 10.0.13.1/30 | R3 Gi0/1 · 10.0.13.2/30 | 20 |

Each router uses Loopback1 at 10.255.0.N/32, where N is the router number. Process CORE runs Level 2 only with wide metrics and point-to-point circuits. R2 separates the two VLANs on one physical port. Both alternate-path segments therefore depend on the same switch and trunk.

## Reproduce the experiment

1. Review [R1](configs/R1.cfg), [R2](configs/R2.cfg), [R3](configs/R3.cfg) and [SW1](configs/SW1.cfg). These are reconstructed target snippets. Back up existing configurations and check IOS support, VLAN assignments and conflicting addresses first.
2. Capture the direct path with R2 isolated. Compare the cost of R1’s loopback (20) with its VLAN 12 prefix (30). The latter includes R1’s additional interface cost of 10.
3. Bring up the switch links and follow the [verification procedure](verification.md). Save sanitized results under evidence/.

The lab uses one USB serial cable moved between devices. Router-generated pings provide reachability checks without a Mac Ethernet adapter. Equal routing costs do not imply equal link capacity.

Future experiments include congestion and QoS, followed by HSRP, VRRP and GLBP on a separate shared LAN.
