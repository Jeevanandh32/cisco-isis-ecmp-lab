# IS-IS and ECMP on physical Cisco routers

![IS-IS ECMP on three Cisco 1921 routers and a Catalyst 3560: R1 holds two equal-cost next hops to R3 (direct at cost 20, via R2 at 10 + 10), the source IP selects the CEF path, and one /30 is reused in two VRFs](docs/cover.png)

[Jeevanandh Ravi](https://github.com/Jeevanandh32) · [portfolio](https://jeevanandh32.github.io/) · 3 Cisco 1921 routers · Catalyst 3560-8PC-S · IOS 15.5(3)M5 (C1900-UNIVERSALK9-M) on R1 and R2 · 12.2(55)SE12 on SW1

**R1 installed two paths to R3’s loopback at cost 20.** The direct link costs 20 and the two links through R2 cost 10 each. Changing only the source IP selected a different next hop in CEF. A separate VRF-Lite test reached the same address in two customer networks.

## How it works

📖 **[Full walkthrough](docs/walkthrough.md)**: the build step by step, from cables to CEF, with four animations.

![Rack view: SW1, R1, R2, R3 and a planned FortiGate, with the five cables between them](docs/anim-rack.svg)

![Animation: three CEF lookups on R1 with the same destination and different sources take different paths](docs/anim-ecmp.svg)

## At a glance

| Stage | What | Result |
|---|---|---|
| 1. Baseline | R1–R3 direct link only, R2 isolated | ✅ Level 2 adjacency UP on Gi0/1. R3 learned 10.255.0.1/32 at cost 20 via 10.0.13.1. 5 of 5 pings at 1 ms. [Console excerpts](evidence/r3-baseline.txt) |
| 2. Add R2 | R1 neighbor table | ✅ R2 and R3 both UP at Level 2 |
| 3. ECMP | R1 route and forwarding tables | ✅ [Two next hops at cost 20, traffic share 1 each](evidence/r1-ecmp.md). CEF sent the loopback-sourced lookup out Gi0/1 and the 10.0.12.1-sourced lookup out Gi0/0. |
| 4. VRF-Lite | Identical /30 on two VLANs | ✅ [Both VRFs reached R2](evidence/vrf-lite.md) (TEST 10/10, CUSTOMER-B 9/10 with a cold ARP cache). The global-table control got no replies. |
| 5. Failover | Direct link loss | ⏳ Inconclusive. No link-down event was captured during the 10,000-probe run. |

## Physical wiring

```mermaid
flowchart TD
 R2["R2"] ---|"Gi0/0 to Fa0/2 · trunk 12, 23"| SW["SW1 · Catalyst 3560"]
 SW ---|"Fa0/1 to Gi0/0 · VLAN 12"| R1["R1"]
 SW ---|"Fa0/3 to Gi0/0 · VLAN 23"| R3["R3"]
 R1 ---|"Fa0/0/0 to Fa0/0/0 · VRF trunk 100, 200"| R2
 R1 ---|"Gi0/1 to Gi0/1 · direct"| R3
```

## Logical design

| Segment | Endpoint A | Endpoint B | Cost each way |
|---|---|---|---:|
| VLAN 12 | R1 Gi0/0 · 10.0.12.1/30 | R2 Gi0/0.12 · 10.0.12.2/30 | 10 |
| VLAN 23 | R2 Gi0/0.23 · 10.0.23.1/30 | R3 Gi0/0 · 10.0.23.2/30 | 10 |
| Direct | R1 Gi0/1 · 10.0.13.1/30 | R3 Gi0/1 · 10.0.13.2/30 | 20 |

Each router uses Loopback1 at 10.255.0.N/32, where N is the router number. Process CORE runs Level 2 only with wide metrics and point-to-point circuits. R2 separates the two VLANs on one physical port. Both alternate-path segments therefore depend on the same switch and trunk.

**Equal cost is not equal capacity.** The direct path is Gigabit end to end. The path through R2 crosses FastEthernet switch ports, and both of its hops share R2’s single trunk port to SW1. IS-IS treats them as equal at cost 20; a congestion test is planned to show what that means for real traffic.

## Customer networks

The HWIC-4ESW modules on R1 and R2 carry a separate trunk. Each customer uses the same addresses on its own switch virtual interface (SVI).

| VRF | VLAN | R1 | R2 |
|---|---:|---|---|
| TEST | 100 | 172.16.0.1/30 | 172.16.0.2/30 |
| CUSTOMER-B | 200 | 172.16.0.1/30 | 172.16.0.2/30 |

Configs: [R1](configs/R1-vrf.cfg) and [R2](configs/R2-vrf.cfg). Shutting down Vlan100 interrupted TEST (0/5). It recovered to 10/10 replies. Customer B still needs a simultaneous check during the outage.

## Reproduce the experiment

1. Review [R1](configs/R1.cfg), [R2](configs/R2.cfg), [R3](configs/R3.cfg) and [SW1](configs/SW1.cfg). These are reconstructed target snippets. Back up existing configurations and check IOS support, VLAN assignments and conflicting addresses first.
2. Capture the direct path with R2 isolated. Compare the cost of R1’s loopback (20) with its VLAN 12 prefix (30). The latter includes R1’s additional interface cost of 10.
3. Bring up the switch links and follow the [verification procedure](verification.md). Save sanitized results under `evidence/`.

The lab uses one USB serial cable moved between devices. Router-generated pings provide reachability checks without a Mac Ethernet adapter. Equal routing costs do not imply equal link capacity.

## Files

| Path | Contents |
|---|---|
| [`configs/`](configs/) | IOS snippets for R1, R2, R3 and SW1, plus VRF-Lite for R1 and R2 (global configuration mode) |
| [`verification.md`](verification.md) | Step-by-step checks: VLANs, adjacencies, routes and CEF, failover |
| [`evidence/`](evidence/) | R3 baseline, R1 ECMP lookups, VRF-Lite tests and [management-plane status](evidence/management-plane.md) |
| [`docs/troubleshooting.md`](docs/troubleshooting.md) | 11 real problems from the build and how each was resolved |
| [`docs/walkthrough.md`](docs/walkthrough.md) | Detailed explanation of every step, with animations |
| [`docs/`](docs/) | Cover and animations, with their generators (`python3 cover.py`, `python3 animations.py`) |

## Skills

IS-IS (Level 2, wide metrics, point-to-point circuits), ECMP and CEF load sharing, metric-based path design, 802.1Q subinterfaces (router-on-a-stick), VLANs and trunking on Catalyst, VRF-Lite, per-VRF ARP, SSHv2 and Type 9 secrets, configuration backup and rollback, Cisco IOS console work on physical hardware.

## Next

| Test | Why |
|---|---|
| Unplug the direct link during timestamped probes | Show the adjacency drop, the single surviving next hop in RIB and CEF, convergence time and ECMP restoration |
| Shut Vlan100 while pinging CUSTOMER-B | Prove one customer's outage does not touch the other |
| Many flows with interface counters | Measure the real split across the two paths |
| Congest the FastEthernet path | Show equal cost with unequal capacity |
| Management VLAN 99, VTY ACL, SSH-only lines | Finish the [management-plane hardening](evidence/management-plane.md) |
| HSRP / VRRP, QoS, FortiGate 40F | Gateway redundancy, traffic priority and a firewall edge |
