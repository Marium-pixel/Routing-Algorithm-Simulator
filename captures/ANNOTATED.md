# Annotated packet captures

These notes identify protocol, addresses and message types in the FRR lab traces.
Open the `.pcap` / `.pcapng` files in Wireshark and apply display filters `ospf` or `rip`.

## ospf_r1_eth1.pcap

Packets: **6**

| No. | Time | Bytes | Src | Dst | Protocol | Type | Fields |
|---:|---|---:|---|---|---|---|---|
| 1 | 1795279203.229322 | 82 | `10.0.0.1` | `224.0.0.5` | OSPF | Hello | router-id 10.255.0.1, area 0.0.0.0, IP proto 89 |
| 2 | 1795279203.229330 | 82 | `10.0.0.2` | `224.0.0.5` | OSPF | Hello | router-id 10.255.0.2, area 0.0.0.0, IP proto 89 |
| 3 | 1795279213.230309 | 82 | `10.0.0.2` | `224.0.0.5` | OSPF | Hello | router-id 10.255.0.2, area 0.0.0.0, IP proto 89 |
| 4 | 1795279213.230419 | 82 | `10.0.0.1` | `224.0.0.5` | OSPF | Hello | router-id 10.255.0.1, area 0.0.0.0, IP proto 89 |
| 5 | 1795279223.261130 | 82 | `10.0.0.2` | `224.0.0.5` | OSPF | Hello | router-id 10.255.0.2, area 0.0.0.0, IP proto 89 |
| 6 | 1795279223.262137 | 82 | `10.0.0.1` | `224.0.0.5` | OSPF | Hello | router-id 10.255.0.1, area 0.0.0.0, IP proto 89 |

**Packet 1 annotation.** Source `10.0.0.1` → destination `224.0.0.5` is OSPF Hello. router-id 10.255.0.1, area 0.0.0.0, IP proto 89.

## rip_r1_eth1.pcap

Packets: **5**

| No. | Time | Bytes | Src | Dst | Protocol | Type | Fields |
|---:|---|---:|---|---|---|---|---|
| 1 | 1795253132.511622 | 146 | `10.0.0.1` | `224.0.0.9` | RIP | v2 Response | UDP 520->520, 5 RTE(s), length 112 |
| 2 | 1795253132.825487 | 246 | `10.0.0.2` | `224.0.0.9` | RIP | v2 Response | UDP 520->520, 10 RTE(s), length 212 |
| 3 | 1795253132.870598 | 66 | `10.0.0.1` | `224.0.0.9` | RIP | v2 Request | UDP 520->520, 1 RTE(s), length 32 |
| 4 | 1795253132.870861 | 246 | `10.0.0.2` | `10.0.0.1` | RIP | v2 Response | UDP 520->520, 10 RTE(s), length 212 |
| 5 | 1795253155.753274 | 246 | `10.0.0.2` | `224.0.0.9` | RIP | v2 Response | UDP 520->520, 10 RTE(s), length 212 |

**Packet 1 annotation.** Source `10.0.0.1` → destination `224.0.0.9` is RIP v2 Response. UDP 520->520, 5 RTE(s), length 112.
