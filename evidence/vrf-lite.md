# Reusing the same /30 in two VRFs

R1 reached 172.16.0.2 in two separate routing contexts. Each context resolved the peer on a different VLAN. The global ping provided a control.

## Step 1: a VRF on one router

Before using the HWIC trunk, R1 got a VRF named TEST with Loopback100 at 192.168.100.1/32. The connected route appeared in the TEST table and not in the global table, and a ping inside the VRF succeeded. This confirmed that the installed IOS image and license support VRF-Lite.

## Step 2: two customers across R1 and R2

Configs: [R1](../configs/R1-vrf.cfg) and [R2](../configs/R2-vrf.cfg).

## Observed on R1

| Test | Replies | Min / avg / max RTT |
|---|---:|---|
| Global table | 0/5 | — |
| TEST via Vlan100 | 10/10 | 1 / 1 / 1 ms |
| CUSTOMER-B via Vlan200 | 9/10 | 1 / 1 / 4 ms |
| TEST with Vlan100 administratively down | 0/5 | — |
| TEST after recovery | 10/10 | 1 / 1 / 1 ms |

The first CUSTOMER-B probe timed out while the console recorded an ARP request and reply on Vlan200. The next nine succeeded. A repeat with a warm ARP cache remains pending.

## ARP observations

| VRF | Peer IP | Interface | Age at capture |
|---|---|---|---|
| TEST | 172.16.0.2 | Vlan100 | 6 min |
| CUSTOMER-B | 172.16.0.2 | Vlan200 | 0 min |

Both entries had the same peer MAC. VRF and interface distinguish these mappings. Hardware addresses are omitted.

## Troubleshooting note

R2 rejected an allowed list containing only VLANs 100 and 200. Its HWIC-4ESW requested default VLANs as well. The observed trunk was operational with all VLANs allowed and 1, 100 and 200 active. The final allowed list still needs verification.

## Remaining isolation check

Repeat the Vlan100 outage while testing CUSTOMER-B. Record both results before restoring Vlan100. The global ping failure alone cannot establish isolation between customers.
