# IS-IS and ECMP on physical Cisco routers

![IS-IS ECMP: a direct R1–R3 link at cost 20 against a two-hop path through R2 at 10 + 10, on three Cisco 1921 routers and a Catalyst 3560](docs/cover.png)

[Jeevanandh Ravi](https://github.com/Jeevanandh32) · [portfolio](https://jeevanandh32.github.io/) · 3 Cisco 1921 routers · Catalyst 3560-8PC-S · IOS 15.5(3)M5 on R1

*Can a two-hop route through R2 share traffic with a direct link?* I set the direct cost to 20 and designed the alternate path with two links costing 10 each. The first test establishes a single-path baseline before adding R2.

> **Status:** in progress. The R1–R3 single-path baseline is built and measured on real hardware. R2 adjacencies, ECMP and failure recovery are next. The [verification procedure](verification.md) lists every check still to run.

## At a glance

| Stage | What | Result |
|---|---|---|
| 1. Baseline | R1–R3 direct link only, R2 isolated | ✅ Level 2 adjacency UP on Gi0/1. R3 learned 10.255.0.1/32 at cost 20 via 10.0.13.1. 5 of 5 pings at 1 ms. [Console excerpts](evidence/r3-baseline.txt) |
| 2. Add R2 | Two VLANs through SW1, trunked to R2 | ⏳ Pending: two UP neighbors per router, LSPs from all three |
| 3. ECMP | Both next hops installed at cost 20 | ⏳ Pending: route table and CEF show 10.0.13.1 and 10.0.23.1 |
| 4. Failover | Direct cable pulled during a 1,000-probe ping | ⏳ Pending: next hop, probe loss, recovery |

The baseline ping tested the direct interface only.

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
3. Bring up the switch links and follow the [verification procedure](verification.md). Save sanitized results under `evidence/`.

The lab uses one USB serial cable moved between devices. Router-generated pings provide reachability checks without a Mac Ethernet adapter. Equal routing costs do not imply equal link capacity.

## Files

| Path | Contents |
|---|---|
| [`configs/`](configs/) | IOS snippets for R1, R2, R3 and SW1 (global configuration mode) |
| [`verification.md`](verification.md) | Step-by-step checks: VLANs, adjacencies, routes and CEF, failover |
| [`evidence/`](evidence/) | Sanitized console captures ([R3 baseline](evidence/r3-baseline.txt)) |
| [`docs/`](docs/) | Cover image and its generator (`python3 cover.py && rsvg-convert cover.svg -o cover.png`) |

## Skills

IS-IS (Level 2, wide metrics, point-to-point circuits), ECMP and CEF load sharing, metric-based path design, 802.1Q subinterfaces (router-on-a-stick), VLANs and trunking on Catalyst, Cisco IOS console work on physical hardware.

## Next

Congestion and QoS, followed by HSRP, VRRP and GLBP on a separate shared LAN.
