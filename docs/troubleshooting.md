# Troubleshooting log

Problems hit while building the lab on real hardware, and what fixed or explained them.

| Symptom | Cause or finding | Action |
|---|---|---|
| macOS console session failed to connect | Terminal type not handled by the session | Set a compatible `TERM` value |
| IOS rejected some commands | Syntax differs by IOS version and platform | Used `?` help and the supported equivalents |
| R1–R2–R3 interfaces all in one broadcast domain | All three switch ports were in VLAN 10 from an earlier ARP lab | Moved them to VLAN 12 and VLAN 23; trunked both to R2 |
| IS-IS adjacency missing through SW1 | Path depends on correct VLAN membership and the trunk to R2 | Checked access VLANs, dot1Q tags and `show interfaces trunk` |
| Old OSPF settings on R1 and SW1 | Previous lab configuration still present | Backed up running config and the VLAN database before changes |
| `Bad VLAN allowed list. You have to include all default vlans` | The HWIC-4ESW requires default VLANs in the allowed list, unlike the Catalyst | Left all VLANs allowed; restricted list still to verify |
| VRF routing table empty | Checked before the SVI came up | Rechecked after the interface initialized |
| First ping in CUSTOMER-B timed out (9/10) | ARP was still resolving; debug showed request then reply | Treated as ARP warm-up, not packet loss; warm-cache repeat pending |
| Same IP and same peer MAC in two customers | Expected: VRF and VLAN keep them apart | Confirmed separate ARP entries on Vlan100 and Vlan200 |
| SSH unavailable on R1 | No RSA host key | Generated keys and enabled SSHv2 |
| Concern about weak secret hashing | Older secret types are easier to crack | Moved to Type 9 (scrypt) |
