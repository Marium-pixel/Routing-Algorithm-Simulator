# Technical Report: Routing Algorithm Simulator

**CS-3001 Computer Networks, Fall 2026 — Project 18**  
**Link-State vs Distance-Vector, Validated Against OSPF**

Marium Imran (24K-0906) · Armeen Azam (24K-0654)

---

## 1. Problem statement and objectives

Intra-AS routing is taught as two algorithms with the same goal (shortest paths) and very different failure modes. Link-state flooding plus Dijkstra converges from a consistent map of the topology. Distance-vector Bellman-Ford only exchanges neighbour vectors, so a cost increase or a failed link can create a routing loop that *counts to infinity*.

This project implements both algorithms as **distributed protocols**, not as offline graph functions, and then checks the resulting tables against **real OSPFv2 and RIPv2** on FRRouting.

Objectives:

1. Build a discrete-event simulator in which each router is an agent that sends messages over delayed links.
2. Implement LS (LSA flooding + Dijkstra) and DV (triggered Bellman-Ford with split horizon and poisoned reverse).
3. Inject link-cost changes and link failures; record convergence time, rounds, messages, bytes, loops, and path-cost agreement.
4. Reproduce count-to-infinity on textbook topologies.
5. Deploy the same six-router topology in Containerlab/FRR and compare OSPF and RIP tables with the simulator.

Course alignment: Kurose & Ross §§5.2–5.3 (LS, DV, OSPF, RIP). Evaluation metrics from the project brief: convergence rounds/time, messages, count-to-infinity duration, path cost, scalability with node count.

---

## 2. Architecture and addressing plan

The system has two layers that share one topology (`examples/six_router.json` → `frr/lab_model.py`).

```
H1 192.168.1.10/24
    |
R1 192.168.1.1     R2               R3 192.168.2.1 ---- H2 192.168.2.10/24
 lo 10.255.0.1     lo 10.255.0.2    lo 10.255.0.3
    |  \              |  \              |
    |   \             |   \             |
R4                 R5               R6
 lo 10.255.0.4     lo 10.255.0.5    lo 10.255.0.6
```

| Link | Subnet | OSPF cost | Delay |
|---|---|---:|---:|
| R1–R2 | 10.0.0.0/30 | 1 | 5 ms |
| R2–R3 | 10.0.0.4/30 | 1 | 5 ms |
| R1–R4 | 10.0.0.8/30 | 2 | 5 ms |
| R2–R5 | 10.0.0.12/30 | 2 | 5 ms |
| R3–R6 | 10.0.0.16/30 | 2 | 5 ms |
| R4–R5 | 10.0.0.20/30 | 1 | 5 ms |
| R5–R6 | 10.0.0.24/30 | 1 | 5 ms |

Loopbacks `10.255.0.n/32` are the identifiers compared between FRR `show ip route json` and the simulator. Host LANs are `192.168.1.0/24` (H1–R1) and `192.168.2.0/24` (H2–R3). Point-to-point router ports are `/30`s. This is the CLO-3 routed baseline: six routers, three or more IP subnets, OSPF or RIP, traceroute equivalent H1→H2.

Generated figure: `results/figures/architecture_addressing.png`.

**Control-plane flows**

- LS: each node originates a sequence-numbered LSA listing up neighbours, floods it, and runs Dijkstra on its own LSDB after a two-way connectivity check.
- DV: each node advertises a vector of (destination, metric). Split horizon omits routes learned via that neighbour; poisoned reverse advertises them with metric ∞ (16, RIP-compatible).
- FRR: OSPFv2 Hellos and LSAs on IP proto 89; RIPv2 UDP/520 Responses. Captures are in `captures/`.

---

## 3. Simulator design

The core is a deterministic event queue (`simulator/engine.py`). `Simulation.send` delivers a JSON-encoded message after the link’s `delay_ms`. Agents never read another agent’s table.

**Link-state.** `LinkStateAgent` originates an LSA on start and on every local link event. Newer LSAs are installed and re-flooded to all neighbours except the incoming interface. A `link_up` triggers a full LSDB exchange so partitions resynchronise. Dijkstra uses an edge only if both ends advertise it.

**Distance-vector.** `DistanceVectorAgent` stores the last vector from each neighbour and recomputes Bellman-Ford. Updates are *triggered*: only destinations whose route changed are advertised. That is why plain split horizon can leave a stale entry (the omitted destination is never overwritten) while poisoned reverse overwrites it with ∞.

**Events.** JSON files schedule `cost_change`, `link_down`, and `link_up`. Event times are relative to the end of initial convergence so experiments isolate the disturbance.

**Metrics.** For each phase (initial / events):

| Metric | Definition |
|---|---|
| Convergence time | Simulated ms from phase start to last routing-table change |
| Quiescence time | Time until the last message is delivered |
| Rounds | Longest causal chain of messages |
| Messages / bytes | Count and JSON size of protocol messages |
| Path-cost agreement | Fraction of (src, dst) pairs matching NetworkX Dijkstra |
| Loops | Next-hop chains that revisit a router |

---

## 4. Experimental methodology

All Python experiments used seeds 1, 2 and 3. The simulator is deterministic, so seeds change generated graphs or per-link delays, not RNG inside the protocol.

| Suite | Topology | Conditions (3+) | Runs |
|---|---|---|---|
| `six` | Weighted (OSPF costs) and unit-cost (RIP hops) | stable, cost +10 on R2–R3, fail R1–R2, fail R2–R3 | 3 delay seeds |
| `random` | Connected graphs of 10, 50, 200 nodes | stable, cost increase, non-bridge link failure | 3 graph seeds |
| `delay` | Six-router, uniform delay 5 / 20 / 50 ms (one-way; RTT 10 / 40 / 100 ms) | stable, cost change, R1–R2 failure | 3 identical protocol runs |
| Count-to-infinity | Line X–Y–Z; textbook triangle; three-node loop | destination-link failure or cost increase | all four algorithms |

Commands (from the repository root, venv active):

```text
python -m unittest discover -s tests -v
python experiments.py --suite all --jobs 2 --output results
python count_to_infinity.py
python plots.py
python evidence.py
python frr/compare_with_simulator.py --protocol ospf --frr-dir results/frr/ospf/stable
python frr/compare_with_simulator.py --protocol rip --frr-dir results/frr/rip/stable
python frr/compare_with_simulator.py --protocol ospf --frr-dir results/frr/ospf/fail_r1_r2 --down R1-R2 --csv results/frr/ospf_fail_r1_r2_compare.csv
```

FRR measurements need Docker + Containerlab on Ubuntu 24.04 (or WSL2). Impairments on real links would use `tc netem`; the simulator varies `delay_ms` instead so the same three delay conditions are repeatable without a lab.

---

## 5. Results

Full mean ± sample standard deviation tables are in `results/summary.md`. Figures are under `results/figures/`.

### 5.1 Six-router stable and failure (weighted costs)

| Condition | Algorithm | Conv. time (ms) | Rounds | Messages | Path-cost |
|---|---|---:|---:|---:|---:|
| stable | LS | 15.7 ± 7.5 | 4.3 ± 0.6 | 54.0 ± 0.0 | 100% |
| stable | DV | 16.3 ± 6.5 | 4.3 ± 0.6 | 78.0 ± 3.0 | 100% |
| stable | Split horizon | 16.3 ± 6.5 | 4.3 ± 0.6 | 58.3 ± 1.5 | 100% |
| stable | Poisoned reverse | 16.3 ± 6.5 | 4.3 ± 0.6 | 78.0 ± 3.0 | 100% |
| R1–R2 fail | LS | 7.3 ± 4.6 | 5.0 ± 0.0 | 14.0 ± 0.0 | 100% |
| R1–R2 fail | DV | 29.3 ± 18.5 | 5.0 ± 0.0 | 18.0 ± 0.0 | 100% |
| R1–R2 fail | Split horizon | 18.7 ± 4.2 | 4.7 ± 0.6 | 11.0 ± 2.6 | 100% |
| R1–R2 fail | Poisoned reverse | 17.3 ± 3.1 | 4.3 ± 0.6 | 19.0 ± 2.0 | 100% |

LS uses fewer messages than plain DV at start-up (54 vs 78). After R1–R2 fails, LS reconverges faster than plain DV (7.3 vs 29.3 ms) because every node gets a consistent LSA rather than iterating neighbour estimates. Split horizon sends fewer DV messages but can leave stale entries (loop counts in larger graphs).

Stable traceroute (LS): **H1 → R1 → R2 → R3 → H2**, cost R1→R3 = 2. After R1–R2 failure: **H1 → R1 → R4 → R5 → R6 → R3 → H2**, cost 6. FRR OSPF after the same cut shows `192.168.2.0/24 via 10.0.0.10` (R4) with metric 16 including the LAN cost of 10, i.e. 10 + 6.

### 5.2 Scalability (random 10 / 50 / 200)

Stable start-up, mean messages:

| Nodes | LS | DV | Split horizon | Poisoned reverse |
|---:|---:|---:|---:|---:|
| 10 | 190 | 329 | 238 | 329 |
| 50 | 4 950 | 13 434 | 8 979 | 13 434 |
| 200 | 79 800 | 267 323 | 178 725 | 267 323 |

LS message count is essentially the flood of one LSA per router across the edges and is tightly repeatable (std 0 on message count). DV message volume grows faster because each triggered change can advertise many destinations. Path-cost agreement for LS, plain DV and poisoned reverse is 100% on these graphs. Split horizon drops below 100% after failures (stale routes, no timeout), which is a documented limitation, not a Dijkstra bug.

### 5.3 Count-to-infinity

| Scenario | Algorithm | Rounds | Duration (ms) | Peak finite cost | Loops |
|---|---|---:|---:|---:|---:|
| Line X–Y–Z, Y–Z down | LS | 1 | 5 | 2 | 0 |
| | DV | 15 | 70 | 15 | 0 |
| | Split horizon | 2 | 5 | 2 | 0 |
| | Poisoned reverse | 2 | 5 | 0 | 0 |
| Textbook triangle, X–Y 4→60 | DV | 47 | 230 | 51 | 0 |
| | Poisoned reverse | 3 | 10 | 60 | 0 |
| Three-node loop + stub D | DV | 15 | 70 | 15 | 0 |
| | Poisoned reverse | 15 | 70 | 15 | 0 |

On the line, split horizon and poisoned reverse stop the bounce between X and Y; LS never loops. On the textbook cost increase, poisoned reverse cuts 47 rounds to 3. On the three-router loop, poisoned reverse cannot break a cycle of three, matching the textbook: **poisoned reverse is not a complete solution**. Duration of count-to-infinity for plain DV on the line is 70 simulated ms (15 rounds to metric 16).

### 5.4 FRR validation

| Protocol | Snapshot | Path-cost | Next hop |
|---|---|---:|---:|
| OSPF | stable | 30/30 | 30/30 |
| RIP | stable | 30/30 | 30/30 |
| OSPF | R1–R2 down | 30/30 | 30/30 |

RIP metrics are hops+1 relative to the unit-cost simulator (FRR advertises a connected prefix with metric 1). OSPF metrics match the JSON costs on loopbacks. Packet evidence: `captures/ospf_r1_eth1.pcap(.pcapng)` and `captures/rip_r1_eth1.pcap(.pcapng)`, annotated in `captures/ANNOTATED.md`. Wireshark filters: `ospf`, `rip`.

After the R1–R2 cut, both FRR and the simulator move R1→R3 from cost 2 via R2 to cost 6 via R4.

### 5.5 Delay sweep (three network conditions)

Uniform one-way delay 5 / 20 / 50 ms (RTT 10 / 40 / 100 ms), R1–R2 failure, three runs (deterministic, std = 0):

| Delay | LS conv. | DV conv. | Split-horizon | Poisoned reverse |
|---:|---:|---:|---:|---:|
| 5 ms | 5 ms | 20 ms | 15 ms | 15 ms |
| 20 ms | 20 ms | 80 ms | 60 ms | 60 ms |
| 50 ms | 50 ms | 200 ms | 150 ms | 150 ms |

Convergence time scales linearly with propagation delay. Message counts stay constant (LS 14, DV 18); only the clock changes. That is the routing analogue of the brief’s “three RTT conditions” table.

Wall-clock reconvergence (`frr/measure_reconvergence.py`, 3 ping runs) is **not** numerically interchangeable with simulated milliseconds; it includes Hello/dead timers and SPF delay. Run it on the lab host to fill `results/frr/ospf_reconvergence_default.csv`.

---

## 6. Discussion

LS and DV compute the same shortest paths when they converge, which is why NetworkX agreement is 100% for LS, plain DV and poisoned reverse on the six-router and random graphs. They differ in **how much they say** and **how they fail**. Flooding is verbose at start-up on large graphs but cheap after a local failure (one new LSA). DV is cheap per message but can iterate to ∞.

Split horizon looks better on message count and worse on correctness without route timeouts. That is an honest simulator limitation (README §18): real RIP expires stale routes; this code does not.

Validation against FRR shows that the *stable* map of the six-router lab is the Dijkstra map. That is the project’s required “validated against OSPF” result. Failure evidence for OSPF is the R1 table change from via R2 (`10.0.0.2`) to via R4 (`10.0.0.10`).

---

## 7. Reproducibility

Python 3.10+, `pip install -r requirements.txt`. No Docker is required for the simulator, tests, plots, or annotations. FRR needs Ubuntu 24.04, Docker Engine, Containerlab, image `frrouting/frr:v8.4.1`. Step-by-step commands are in `README.md`. AI use is recorded in `AI_USE_DISCLOSURE.md`.

---

## 8. Conclusions

1. A discrete-event LS/DV simulator reproduces textbook convergence and count-to-infinity.
2. Poisoned reverse fixes two-node loops and the classic cost-increase example; it does not fix three-node loops.
3. Message overhead of DV grows faster than LS with node count (10 → 200).
4. FRR OSPF and RIP stable tables agree with the simulator on all 30 directed router pairs.
5. Remaining live-lab items are RIP failure snapshots and ping-based reconvergence CSVs; the commands are ready.

---

## References

- Kurose, J. & Ross, K. *Computer Networking: A Top-Down Approach*, 9e, Chapter 5.
- RFC 2328 (OSPF Version 2); RFC 2453 (RIP Version 2).
- FRRouting documentation; Containerlab.
