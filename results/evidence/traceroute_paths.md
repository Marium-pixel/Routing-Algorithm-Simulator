# Traceroute-style paths (simulator, Link-State / Dijkstra)

The FRR lab equivalent of `busybox traceroute -n 192.168.2.10` from H1 is the
router path R1 → … → R3, then the H2 LAN. Costs are OSPF interface costs.

## Stable network

- R1 to R3: R1 → R2 → R3 (cost 2)
- R1 to R6: R1 → R2 → R3 → R6 (cost 4)
- End-to-end host path: H1 (192.168.1.10) → R1 (192.168.1.1) → R2 → R3 → H2 (192.168.2.10)

## After R1–R2 link failure

- R1 to R3: R1 → R4 → R5 → R6 → R3 (cost 6)
- End-to-end host path: H1 → R1 → R4 → R5 → R6 → R3 → H2
- Matches the recorded FRR OSPF table: `O>* 192.168.2.0/24 via 10.0.0.10` (R4).
