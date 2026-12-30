# Management-plane hardening (R1)

Work in progress. Only the first rows were checked on the console; the rest are configured targets or plans. Credentials, key material and usernames are omitted.

| Control | Status |
|---|---|
| SSH version 2 | ✅ Enabled; host keys generated |
| Enable and local user secrets | ✅ Type 9 (scrypt) hashing |
| Local administrative account | ✅ Configured |
| RSA modulus 2048 bits | ⏳ Configured target, size not yet checked |
| VTY lines accept SSH only | ⏳ Not yet verified |
| Login blocking after failed attempts | ⏳ Not yet verified |
| Login success and failure logging | ⏳ Not yet verified |
| Idle timeout | ⏳ Not yet verified |
| Management ACL on VTY lines | ⏳ Planned |
| Out-of-band management VLAN | ⏳ Planned, needs more Ethernet cabling |

## Planned management network (VLAN 99)

| Device | Address |
|---|---|
| SW1 | 192.168.99.1/24 |
| R1 / R2 / R3 | 192.168.99.11 / .12 / .13 |
| Management laptop | 192.168.99.100/24 |

## Verification to run

```text
show ip ssh
show crypto key mypubkey rsa
show running-config | section line vty
show login
show ssh
```
