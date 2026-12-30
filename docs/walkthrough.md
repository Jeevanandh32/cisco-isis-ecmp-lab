# Walkthrough: what I built, step by step

This page explains the lab from the cables up: what each piece does, why I configured it that way, and what the routers showed. Each step links to the console output in [`evidence/`](../evidence/). The animations play inline on GitHub.

**Contents**
1. [The hardware and the cabling](#1-the-hardware-and-the-cabling)
2. [Layer 2: VLANs and router-on-a-stick](#2-layer-2-vlans-and-router-on-a-stick)
3. [IS-IS: building the routing protocol](#3-is-is-building-the-routing-protocol)
4. [Making two different paths cost the same](#4-making-two-different-paths-cost-the-same)
5. [ECMP and CEF: what the router actually does](#5-ecmp-and-cef-what-the-router-actually-does)
6. [VRF-Lite: two customers with the same addresses](#6-vrf-lite-two-customers-with-the-same-addresses)
7. [What is proven and what is not yet](#7-what-is-proven-and-what-is-not-yet)

---

## 1. The hardware and the cabling

![Rack view: SW1, R1, R2, R3 and a planned FortiGate, with the five cables between them and one console cable moved between devices](anim-rack.svg)

| Device | Hardware | Software |
|---|---|---|
| R1, R2 | Cisco 1921 with an HWIC-4ESW switch module | IOS 15.5(3)M5, C1900-UNIVERSALK9-M |
| R3 | Cisco 1921 | not recorded yet |
| SW1 | Catalyst 3560-8PC | 12.2(55)SE12 in flash |

Five cables make the lab:

| Cable | Purpose |
|---|---|
| R1 Gi0/0 ↔ SW1 Fa0/1 | R1's leg of the path through R2 (VLAN 12) |
| R2 Gi0/0 ↔ SW1 Fa0/2 | R2's only routed port: an 802.1Q trunk carrying VLANs 12 and 23 |
| R3 Gi0/0 ↔ SW1 Fa0/3 | R3's leg of the path through R2 (VLAN 23) |
| R1 Gi0/1 ↔ R3 Gi0/1 | The direct link |
| R1 Fa0/0/0 ↔ R2 Fa0/0/0 | A separate trunk between the switch modules, for the VRF-Lite customers |

I configured everything over **one USB console cable**, moving it from device to device. Before changing anything, I backed up the running configuration on R1 and SW1, plus SW1's VLAN database (`vlan.dat`), which is stored separately from the configuration.

## 2. Layer 2: VLANs and router-on-a-stick

**The problem.** At the start, all three router ports on SW1 were in VLAN 10, left over from an earlier ARP lab. That put R1, R2 and R3 in one broadcast domain. I wanted two separate point-to-point networks, R1–R2 and R2–R3, through a single switch.

**The fix.** One VLAN per link: VLAN 12 for R1–R2 and VLAN 23 for R2–R3. R1 and R3 sit on access ports. R2 has only one cable to the switch, so it uses **router-on-a-stick**: the port is an 802.1Q trunk, and R2 has one logical subinterface per VLAN.

![Animation: a packet from R1 to R3 through R2, with the 802.1Q tag changing from untagged to 12, routed to 23, then untagged](anim-dot1q.svg)

```text
interface GigabitEthernet0/0.12
 encapsulation dot1Q 12
 ip address 10.0.12.2 255.255.255.252
interface GigabitEthernet0/0.23
 encapsulation dot1Q 23
 ip address 10.0.23.1 255.255.255.252
```

**The trade-off.** Both VLANs share R2's single port and SW1's single trunk. That is one bandwidth bottleneck and one point of failure for the whole path through R2. The switch ports are FastEthernet (100 Mb/s), while the direct R1–R3 link is Gigabit. This matters in step 4.

## 3. IS-IS: building the routing protocol

All three routers run IS-IS process `CORE` with these choices:

| Setting | Value | Why |
|---|---|---|
| Level | `is-type level-2-only` | One flat backbone; no Level 1 areas needed for three routers |
| Area / NET | `49.0001.0000.0000.000N.00` | Same area, system ID based on the router number |
| Metrics | `metric-style wide` | Allows metrics above 63 and the modern TLVs |
| Circuits | `isis network point-to-point` | Each link has two routers, so skip the DIS election and pseudonode |
| Loopback1 | `passive-interface` | Advertise 10.255.0.N/32 without sending hellos on it |

**Baseline first.** Before adding R2, I brought up only the direct link and checked R3 ([console output](../evidence/r3-baseline.txt)):

- R1 was a Level 2 neighbor, **UP**, on Gi0/1.
- The link-state database held two LSPs: R1 and R3.
- R3 learned R1's loopback `10.255.0.1/32` at cost **20**, and R1's VLAN 12 network `10.0.12.0/30` at cost **30** (20 for the direct link plus R1's cost of 10 on Gi0/0).
- 5 of 5 pings to R1 at 1 ms.

Then I connected R2. R1's neighbor table showed **R2 on Gi0/0 and R3 on Gi0/1, both UP** at Level 2.

## 4. Making two different paths cost the same

With default metrics (10 on every link), the direct path costs 10 and the path through R2 costs 20. IS-IS would only use the direct link, and R2 would sit idle until a failure.

I set the direct link to **20** on both ends and left the R2 links at **10**. Now both paths cost exactly 20:

![Animation: IS-IS adjacency, link-state database, SPF, routing table and CEF, then default metrics against my metrics](anim-control-plane.svg)

Two details worth knowing:
- **IS-IS metrics are per interface and per direction.** R1's cost to R3 depends on R1's outgoing interfaces, so I set the metric on both ends of each link.
- **Equal cost is not equal capacity.** IS-IS now treats a 100 Mb/s path that shares one trunk the same as a 1 Gb/s direct link. That's fine for a lab about route selection; in production you would choose metrics to match capacity.

## 5. ECMP and CEF: what the router actually does

**Routing table.** R1 installed `10.255.0.3/32` (R3's loopback) through IS-IS Level 2 with administrative distance 115 and **two routes**, both at metric 20 with traffic share count 1:

| Next hop | Interface | Path |
|---|---|---|
| 10.0.13.2 | Gi0/1 | direct |
| 10.0.12.2 | Gi0/0 | through R2 |

**Forwarding table.** The routing table chooses routes; CEF does the forwarding. CEF showed both next hops for the prefix with `per-destination sharing` ([console output](../evidence/r1-ecmp.md)):

```text
10.255.0.3/32, epoch 0, per-destination sharing
  nexthop 10.0.12.2 GigabitEthernet0/0
  nexthop 10.0.13.2 GigabitEthernet0/1
```

**Which path does a packet take?** Per-destination sharing hashes the source and destination addresses, so a given flow always takes the same path and its packets stay in order. I kept the destination fixed and asked CEF about three different sources:

![Animation: three CEF exact-route lookups on R1; source 10.255.0.1 exits Gi0/1 directly, sources 10.0.12.1 and 10.0.13.1 exit Gi0/0 through R2](anim-ecmp.svg)

| Source | Destination | CEF chose |
|---|---|---|
| 10.255.0.1 | 10.255.0.3 | Gi0/1, direct (same answer when repeated) |
| 10.0.12.1 | 10.255.0.3 | Gi0/0, through R2 |
| 10.0.13.1 | 10.255.0.3 | Gi0/0, through R2 |

What this shows:
- Both next hops are really in use for forwarding, not just listed.
- The choice depends on the address pair, and a repeated lookup gives the same answer.
- The source interface doesn't decide the exit: 10.0.13.1 is R1's own Gi0/1 address, yet that lookup left through Gi0/0.
- Three lookups say nothing about the overall split. With few flows, ECMP can be far from 50/50.

**Reachability.** R1 to R3's loopback: 10 of 10 replies (1/1/4 ms). An extended run of 10,000 pings: all replied, 1 ms average, 92 ms maximum.

## 6. VRF-Lite: two customers with the same addresses

**The scenario.** Two customers of the same provider both use `172.16.0.0/30`. Without separation, the router couldn't tell them apart. A VRF gives each customer its own routing table and its own ARP table on the same router.

**Step 1: one router.** I created VRF `TEST` on R1 with Loopback100 at 192.168.100.1/32. The connected route appeared in the TEST table and not in the global table, and a ping inside the VRF worked. That confirmed the IOS image and license support VRF-Lite.

**Step 2: two routers, two customers.** The HWIC-4ESW modules on R1 and R2 are joined by their own trunk. Each customer gets a VLAN, a switch virtual interface (SVI) and a VRF, with identical addresses ([R1 config](../configs/R1-vrf.cfg), [R2 config](../configs/R2-vrf.cfg)):

| Customer | VRF | VLAN | R1 | R2 |
|---|---|---|---|---|
| A | TEST | 100 | 172.16.0.1/30 | 172.16.0.2/30 |
| B | CUSTOMER-B | 200 | 172.16.0.1/30 | 172.16.0.2/30 |

![Animation: TEST and CUSTOMER-B both reach 172.16.0.2 over their own VLAN; CUSTOMER-B resolves ARP first; the global table cannot reach it](anim-vrf.svg)

**Results** ([console output](../evidence/vrf-lite.md)):

| Test | Replies |
|---|---|
| `ping 172.16.0.2` from the global table (control) | 0/5 |
| `ping vrf TEST 172.16.0.2` | 10/10 |
| `ping vrf CUSTOMER-B 172.16.0.2` | 9/10 |
| TEST with Vlan100 shut down | 0/5 |
| TEST after `no shutdown` | 10/10 |

**The missing reply.** The first CUSTOMER-B ping timed out. ARP debugging showed an incomplete entry, an ARP request and a reply, and the next nine pings succeeded. The first packet was waiting for ARP; it wasn't packet loss.

**Same IP, same MAC.** Both customers' ARP entries for 172.16.0.2 had the same peer MAC address, on different VLAN interfaces (Vlan100 and Vlan200). The VRF and VLAN keep them apart, not the addresses.

**An HWIC quirk.** On R2's HWIC-4ESW, `switchport trunk allowed vlan 100,200` was rejected: the module requires the default VLANs in the list. The trunk works with all VLANs allowed; a restricted list is still to be verified.

## 7. What is proven and what is not yet

| Claim | Status |
|---|---|
| IS-IS adjacencies and routes on real hardware | ✅ shown in console output |
| Two equal-cost next hops in R1's routing table and CEF | ✅ |
| CEF chooses the path per address pair | ✅ three exact-route lookups |
| Same /30 reused in two VRFs, global table can't reach it | ✅ |
| Shutting Vlan100 breaks and restores TEST | ✅ |
| Reverse ECMP on R3 | ⏳ not captured yet |
| Failover time when the direct link is unplugged | ⏳ the 10,000-ping run did not capture a link-down event |
| Actual traffic split across both paths | ⏳ needs many flows and interface counters |
| CUSTOMER-B unaffected while TEST is down | ⏳ needs a simultaneous test |

The test steps for the open items are in [`verification.md`](../verification.md), and the problems I hit along the way are in the [troubleshooting log](troubleshooting.md).
