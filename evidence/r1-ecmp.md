# R1 forwarding to R3

R1 learned 10.255.0.3/32 via IS-IS Level 2 with administrative distance 115. Both routing descriptors showed metric 20 and traffic share count 1.

## Console excerpts

Spacing normalized. Neighbor IDs R2 and R3 both showed UP on R1.

```text
R1#show ip cef 10.255.0.3 detail
10.255.0.3/32, epoch 0, per-destination sharing
  nexthop 10.0.12.2 GigabitEthernet0/0
  nexthop 10.0.13.2 GigabitEthernet0/1

R1#show ip cef exact-route 10.255.0.1 10.255.0.3
10.255.0.1 -> 10.255.0.3 =>IP adj out of GigabitEthernet0/1, addr 10.0.13.2

R1#show ip cef exact-route 10.0.12.1 10.255.0.3
10.0.12.1 -> 10.255.0.3 =>IP adj out of GigabitEthernet0/0, addr 10.0.12.2

R1#show ip cef exact-route 10.0.13.1 10.255.0.3
10.0.13.1 -> 10.255.0.3 =>IP adj out of GigabitEthernet0/0, addr 10.0.12.2
```

The repeated loopback lookup returned Gi0/1 both times. These lookups predict forwarding for each address pair. Measuring the traffic split requires multiple flows and interface counters.

## Reachability and limits

| Sample | Replies | Min / avg / max RTT |
|---|---:|---|
| R1 Loopback1 to R3 Loopback1 | 10/10 | 1 / 1 / 4 ms |
| Extended ping summary | 10,000/10,000 | 1 / 1 / 92 ms |

Both next hops were visible after the extended run. Without a recorded link-down event and a single-path observation, the 92 ms peak cannot establish convergence time or prove lossless failover.
