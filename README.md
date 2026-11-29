# Routing Algorithm Simulator

## Link-State vs Distance-Vector: Validated Against OSPF and RIP

**Course:** Computer Networks (CS-3001)
**Project:** 18

**Team Members:**
- Marium Imran (24K-0906)
- Armeen Azam (24K-0654)

---

## 1. Project Overview

This project implements a discrete-event network routing simulator to compare two fundamental routing approaches: Link-State (LS) and Distance-Vector (DV).

The project also validates simulated routing behavior against real routing-protocol implementations using FRRouting (FRR), Docker, and Containerlab.

The project consists of two major components.

### Part 1 — Python Discrete-Event Simulator

The simulator models routers as independent agents that exchange routing messages over network links with configurable delays.

It implements four routing algorithms:

- **Link-State (LS):** Link-State Advertisement (LSA) flooding, sequence numbers, database exchange on link-up, two-way checks, and Dijkstra's shortest-path algorithm.
- **Distance-Vector (DV):** Bellman-Ford-based routing with triggered updates.
- **Split Horizon:** Prevents a router from advertising a route back through the interface from which it was learned.
- **Poisoned Reverse:** Advertises a route learned through a neighbour back to that neighbour with an infinite metric.

The simulator supports network events such as link-cost changes, link failures, and link recovery.

It measures convergence time, quiescence time, message rounds, message count, communication overhead, route changes, routing loops, and path-cost agreement.

### Part 2 — FRRouting Validation Lab

The second component uses FRRouting and Containerlab to create a virtual network containing:

- Six routers (R1–R6).
- Two end hosts (H1 and H2).
- OSPFv2 and RIPv2 routing configurations.
- Multiple interconnected network links.

The same six-router topology is used as the basis for both the Python simulator and the FRR validation environment.

This allows simulated routing results to be compared against routing tables produced by real routing-protocol implementations.

---

## 2. System Architecture

The project follows two complementary approaches:

1. The Python simulator models routing algorithms and message exchanges in a controlled, discrete-event environment.
2. The FRR lab runs actual OSPF and RIP implementations inside virtual routers.

The simulator uses NetworkX Dijkstra calculations as a reference for checking shortest-path costs and next-hop correctness.

The FRR comparison tool maps routing-table information from the virtual routers to the simulator's topology and compares path costs and next hops.

### Routing algorithms

| Algorithm | Routing approach |
|---|---|
| LS | LSA flooding and Dijkstra |
| DV | Bellman-Ford with triggered updates |
| DV + Split Horizon | Prevents advertising a learned route back through its incoming interface |
| DV + Poisoned Reverse | Advertises an infinite metric back to the neighbour from which a route was learned |

---

## 3. Six-Router Network Topology

The project uses the following six-router topology for the simulator and FRR validation.

```mermaid
graph TD
    H1[H1] --- R1[R1]
    R1 ---|Cost 1| R2[R2]
    R2 ---|Cost 1| R3[R3]
    R1 ---|Cost 2| R4[R4]
    R2 ---|Cost 2| R5[R5]
    R3 ---|Cost 2| R6[R6]
    R4 ---|Cost 1| R5
    R5 ---|Cost 1| R6
    R3 --- H2[H2]
```

### 3.1 Inter-Router Links

The following links and costs are defined in `examples/six_router.json`.

| Link | Network | Cost | Delay |
|---|---|---:|---:|
| R1–R2 | 10.0.0.0/30 | 1 | 5 ms |
| R2–R3 | 10.0.0.4/30 | 1 | 5 ms |
| R1–R4 | 10.0.0.8/30 | 2 | 5 ms |
| R2–R5 | 10.0.0.12/30 | 2 | 5 ms |
| R3–R6 | 10.0.0.16/30 | 2 | 5 ms |
| R4–R5 | 10.0.0.20/30 | 1 | 5 ms |
| R5–R6 | 10.0.0.24/30 | 1 | 5 ms |

### 3.2 Host Connections

| Host | Connected Router | Host Address | Default Gateway |
|---|---|---|---|
| H1 | R1 | 192.168.1.10/24 | 192.168.1.1 |
| H2 | R3 | 192.168.2.10/24 | 192.168.2.1 |

### 3.3 Router Loopbacks

Each router has a loopback address using the following pattern:

`10.255.0.n/32`

For example:

- R1: `10.255.0.1/32`
- R2: `10.255.0.2/32`
- R3: `10.255.0.3/32`

The remaining routers follow the same pattern.

The topology and addressing are generated using `frr/lab_model.py` and `frr/generate_lab.py`.

---

## 4. Repository Structure

```text
Routing-Algorithm-Simulator/
│
├── main.py
├── experiments.py
├── count_to_infinity.py
├── plots.py
├── requirements.txt
├── README.md
├── AI_USE_DISCLOSURE.md
│
├── simulator/
│   ├── engine.py
│   ├── topology.py
│   ├── protocols.py
│   ├── runner.py
│   └── validate.py
│
├── examples/
│   ├── six_router.json
│   ├── link_cost_change.json
│   ├── link_failure.json
│   ├── count_to_infinity.json
│   ├── count_to_infinity_failure.json
│   └── other topology and event files
│
├── frr/
│   ├── frrctl.py
│   ├── lab_model.py
│   ├── generate_lab.py
│   ├── measure_reconvergence.py
│   ├── compare_with_simulator.py
│   └── lab/
│       ├── ospf/
│       └── rip/
│
├── report/
│   ├── Project18_Report.docx
│   └── Project18_Report.pdf
│
├── screenshots/              # Wireshark and terminal screenshots (OSPF and RIP)
│
├── tests/
│   ├── test_simulator.py
│   └── test_frr_tools.py
│
├── captures/
│   ├── ospf_r1_eth1.pcapng
│   ├── rip_r1_eth1.pcapng
│   └── ANNOTATED.md
│
└── results/
    ├── raw.csv
    ├── summary.csv
    ├── summary.md
    ├── count_to_infinity.csv
    ├── count_to_infinity_trace.csv
    ├── figures/
    └── frr/
        ├── ospf/
        ├── rip/
        ├── ospf_stable_compare.csv
        └── rip_stable_compare.csv
```

Some directories and configuration files are generated when the corresponding experiments or FRR labs are run.

---

## 5. Requirements

### 5.1 Python Simulator

- Python 3.10 or newer
- Git
- pip

The Python simulator can run on Windows, Linux, or macOS.

### 5.2 FRR Validation Environment

- Ubuntu 24.04 (WSL2 on Windows 11 or a Linux installation)
- Docker Engine
- Containerlab
- Python and pip
- `tcpdump`
- `iproute2`
- `traceroute` or BusyBox
- Wireshark for packet inspection on the host

### 5.3 Python Dependencies

The `requirements.txt` file contains:

```text
networkx>=3.2
matplotlib>=3.8
```

NetworkX is used for graph operations and shortest-path validation.

Matplotlib is used to generate experimental figures.

**Important:** Docker and Containerlab are required only for running the real OSPF/RIP validation labs. They are not required for the Python simulator.

---

## 6. Installation and Setup

### 6.1 Clone the Repository

```bash
git clone https://github.com/Marium-pixel/Routing-Algorithm-Simulator.git

cd Routing-Algorithm-Simulator
```

### 6.2 Create a Python Virtual Environment

**Ubuntu/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 6.3 Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 6.4 Run Automated Tests

```bash
python -m unittest discover -s tests -v
```

The project includes automated tests covering simulator functionality and FRR tooling.

These tests do not require Docker containers.

### 6.5 Install WSL2 and Ubuntu (Windows 11)

The FRR validation environment can be run using Ubuntu on WSL2.

Open PowerShell as Administrator:

```powershell
wsl --install -d Ubuntu-24.04
```

After installation, restart the computer if requested and launch Ubuntu.

Check the WSL version:

```powershell
wsl --list --verbose
```

Ubuntu should use WSL version 2.

### 6.6 Install Required Ubuntu Packages

Inside Ubuntu:

```bash
sudo apt update

sudo apt install -y \
    git \
    python3 \
    python3-venv \
    python3-pip \
    curl \
    ca-certificates \
    tcpdump \
    iproute2 \
    traceroute
```

### 6.7 Install Docker Engine

Follow the official Docker Engine installation instructions for Ubuntu:

https://docs.docker.com/engine/install/ubuntu/

After installation, verify Docker:

```bash
sudo docker run hello-world
```

To allow the current user to run Docker commands without prefixing every command with `sudo`:

```bash
sudo usermod -aG docker $USER
```

Refresh the group membership:

```bash
newgrp docker
```

Verify:

```bash
docker ps
```

If permission errors continue, close and reopen the Ubuntu terminal or restart the WSL distribution.

**Security note:** Membership in the Docker group grants privileges equivalent to root access. Only add trusted users to this group.

### 6.8 Install Containerlab

Follow the official Containerlab installation instructions:

https://containerlab.dev/install/

For the supported Ubuntu setup, the installation script can be used:

```bash
export SETUP_SSHD=false

curl -sL https://containerlab.dev/setup | sudo -E bash -s "all"
```

Verify the installation:

```bash
containerlab version
```

The deployment and destruction commands in `frr/frrctl.py` invoke Containerlab using `sudo`.

---

## 7. Running the Python Simulator

All commands should be executed from the project root with the Python virtual environment activated.

### 7.1 Run the Six-Router Topology

```bash
python main.py examples/six_router.json
```

This runs the six-router network using all four routing algorithms by default.

### 7.2 Link-Cost Change

```bash
python main.py examples/six_router.json \
    --events examples/link_cost_change.json \
    --quiet
```

This experiment evaluates how the routing algorithms respond when a link cost changes.

### 7.3 Link Failure

```bash
python main.py examples/six_router.json \
    --events examples/link_failure.json \
    --quiet \
    --output results/six_failure
```

This experiment evaluates route recalculation and convergence after a link failure.

### 7.4 Count-to-Infinity Experiment

```bash
python main.py examples/count_to_infinity.json \
    --events examples/count_to_infinity_failure.json \
    --quiet
```

To execute all configured count-to-infinity scenarios:

```bash
python count_to_infinity.py
```

The experiment generates:

- `results/count_to_infinity.csv`
- `results/count_to_infinity_trace.csv`

### 7.5 Run the Experiment Suite

```bash
python experiments.py --suite all --jobs 2 --output results
```

The experiment suite evaluates:

- Random connected topologies with 10, 50, and 200 routers.
- The six-router weighted topology.
- The six-router unit-cost topology.
- Uniform one-way delays of 5, 20 and 50 ms (`--suite delay`).
- Stable routing.
- Link-cost changes.
- Link failures.

The random-topology experiments use three seeds: 1, 2, and 3.

The suite generates:

- `results/raw.csv`
- `results/summary.csv`
- `results/summary.md`

The summary contains the mean and sample standard deviation of the measured metrics.

### 7.6 Generate Figures

```bash
python plots.py --results results --output results/figures
```

The plotting script generates the topology diagram, count-to-infinity visualization, and scalability figures when the corresponding result files are available.

Generated figure names include:

```text
results/figures/
├── six_router_topology.png
├── architecture_addressing.png
├── count_to_infinity.png
├── delay_convergence.png
├── scalability_convergence_ms.png
├── scalability_rounds.png
├── scalability_messages.png
└── scalability_bytes.png
```

---

## 8. Simulator Command-Line Options

The main simulator is executed using:

```bash
python main.py <topology.json> [options]
```

| Option | Description |
|---|---|
| `--algorithm` | Select `ls`, `dv`, `dv-split-horizon`, `dv-poison-reverse`, or `all` |
| `--events` | Load a scheduled-events JSON file |
| `--infinity` | Set the unreachable routing metric; default is 16 |
| `--unit-costs` | Set every link cost to 1 (hop-count routing) |
| `--output` | Save metrics, routes, and event logs |
| `--quiet` | Suppress routing-table printing |

The default algorithm selection is `all`.

### 8.1 Example: Run Only Link-State

```bash
python main.py examples/six_router.json --algorithm ls
```

### 8.2 Example: Run Distance-Vector with Unit Costs

```bash
python main.py examples/six_router.json \
    --algorithm dv \
    --unit-costs
```

### 8.3 Example: Save Results

```bash
python main.py examples/six_router.json \
    --output results/six_router_run
```

When `--output` is supplied, the simulator creates files for each selected algorithm:

```text
<algorithm>.events.json
<algorithm>.routes.json
<algorithm>.metrics.csv
```

The metrics CSV contains the algorithm, phase, start time, convergence time, quiescence time, rounds, messages, bytes, and route changes.

### 8.4 Simulator Output

The simulator prints:

- Algorithm name and convergence status.
- Path-cost agreement with NetworkX Dijkstra.
- Detected routing loops.
- Per-phase convergence and quiescence measurements.
- Message rounds, messages, bytes, and route changes.
- Routing tables unless `--quiet` is specified.

A routing table contains:

| Field | Meaning |
|---|---|
| Destination | Router or destination network |
| Cost | Calculated path cost |
| Next hop | Neighbour used to reach the destination |

Unreachable destinations are displayed as `inf`.

---

## 9. Simulation Metrics and Conventions

The simulator records the following performance metrics.

| Metric | Description |
|---|---|
| Convergence time | Simulated time from an event until the last routing-table change |
| Quiescence time | Time until the last outstanding message is delivered |
| Rounds | Longest causal chain of routing messages |
| Messages | Total number of routing messages exchanged |
| Bytes | Size of the JSON encoding of routing messages |
| Route changes | Number of routing-table changes |
| Loop count | Number of detected routing loops |
| Path-cost agreement | Agreement between simulated routes and reference shortest paths |

Event `time_ms` values are relative to the end of initial convergence.

Random graph experiments use link costs from 1–10 and link delays from 1–10 ms.

The random-graph experiments use an infinity value calculated as:

`2 × weighted diameter + 20`

The six-router and RIP-compatible experiments use an infinity value of 16.

Reference path costs are checked using NetworkX Dijkstra.

---

## 10. FRRouting Validation Environment

The FRR lab uses Docker containers and Containerlab to create the virtual network.

### 10.1 Software Images

The lab generator uses:

| Component | Image |
|---|---|
| FRRouting routers | `frrouting/frr:v8.4.1` |
| End-host containers | `ghcr.io/hellt/network-multitool` |

The images are specified in `frr/generate_lab.py`.

### 10.2 Generate Lab Configurations

To generate both protocol configurations:

```bash
python frr/generate_lab.py --protocol both
```

To generate only OSPF:

```bash
python frr/generate_lab.py --protocol ospf
```

To generate only RIP:

```bash
python frr/generate_lab.py --protocol rip
```

The generator creates the Containerlab YAML file and router configuration files under:

```text
frr/lab/ospf/
frr/lab/rip/
```

### 10.3 Generator Options

| Option | Description |
|---|---|
| `--protocol` | `ospf`, `rip`, or `both` |
| `--topology` | Select a topology JSON file |
| `--tuned` | Use more aggressive protocol timers |
| `--rip-split-horizon` | Select `simple`, `poisoned`, or `none` |
| `--image` | Override the FRR Docker image |
| `--unit-ospf-cost` | Set OSPF cost to 1 on every link |

The tuned configuration uses:

- OSPF hello/dead intervals: 1/4 seconds.
- RIP timers: 5/15/10 seconds.

These settings are experimental alternatives to the default timers.

### 10.4 Deploy OSPF

Make sure Docker is running and execute:

```bash
python frr/frrctl.py deploy ospf
```

The command generates the OSPF configuration and deploys the Containerlab topology.

Wait for routing convergence before collecting routing tables.

For the default OSPF configuration, the deployment utility indicates approximately 40 seconds for convergence. In the recorded stable validation procedure, a 45-second wait was used as a conservative settling period:

```bash
sleep 45
```

### 10.5 Inspect OSPF Routing Tables

```bash
python frr/frrctl.py tables ospf --tag stable --print
```

The tool saves text and JSON routing-table snapshots for R1–R6 under:

```text
results/frr/ospf/stable/
```

The saved text files also include OSPF neighbour and database information.

### 10.6 Test Connectivity

```bash
python frr/frrctl.py ping ospf
```

The default test sends five ping requests from H1 to H2.

To inspect the path from H1 to H2, use the available host utility:

```bash
docker exec clab-frr-ospf-H1 \
    busybox traceroute -n 192.168.2.10
```

### 10.7 OSPF Link-Failure Experiment

To simulate a failure between R1 and R2:

```bash
python frr/frrctl.py link ospf down R1 R2
```

Wait for the routing protocol to reconverge:

```bash
sleep 45
```

Save the routing tables after the failure:

```bash
python frr/frrctl.py tables ospf --tag fail_r1_r2 --print
```

The resulting evidence is stored under:

```text
results/frr/ospf/fail_r1_r2/
```

The recorded experiment showed that R1 changed its route toward the H2 LAN from the R1–R2 path to an alternative path through R4 and the remaining network.

Connectivity was maintained in the recorded post-failure test.

### 10.8 Restore the OSPF Link

Restore the failed link:

```bash
python frr/frrctl.py link ospf up R1 R2
```

Allow OSPF to reconverge before taking another stable routing-table snapshot.

### 10.9 Destroy OSPF

When the OSPF experiment is complete:

```bash
python frr/frrctl.py destroy ospf
```

---

## 11. RIP Validation

### 11.1 Deploy RIP

```bash
python frr/frrctl.py deploy rip
```

For the default RIP timers, the deployment utility indicates that convergence may take approximately 30 seconds.

The recorded stable validation procedure used a 45-second settling period:

```bash
sleep 45
```

### 11.2 Inspect RIP Routing Tables

```bash
python frr/frrctl.py tables rip --tag stable --print
```

The collected tables are stored under:

```text
results/frr/rip/stable/
```

The saved text files also include RIP information.

### 11.3 Test Connectivity

```bash
python frr/frrctl.py ping rip
```

### 11.4 Compare RIP Against the Simulator

```bash
python frr/compare_with_simulator.py \
    --protocol rip \
    --frr-dir results/frr/rip/stable \
    --csv results/frr/rip_stable_compare.csv
```

The comparison accounts for the FRR RIP metric convention, where the displayed metric is one greater than the simulator's corresponding hop-count cost.

### 11.5 RIP Link-Failure and Recovery

The FRR controller also supports link failure and recovery for RIP.

To simulate a failure between R1 and R2:

```bash
python frr/frrctl.py link rip down R1 R2
```

After the routing protocol has converged, collect the routing tables:

```bash
sleep 45

python frr/frrctl.py tables rip --tag fail_r1_r2 --print
```

Restore the link:

```bash
python frr/frrctl.py link rip up R1 R2
```

Allow RIP to return to its stable state before collecting another snapshot.

**Note:** The stable RIP comparison (section 13) checks routing tables only. RIP failure behaviour was measured separately with `frr/measure_reconvergence.py` (sections 12 and 14.4).

### 11.6 Destroy RIP

```bash
python frr/frrctl.py destroy rip
```

**Important:** Destroy the currently deployed topology before deploying the other protocol.

---

## 12. FRR Reconvergence Measurements

The project includes `frr/measure_reconvergence.py` to measure real-router behavior during network events.

Unlike the simulator's discrete-event measurements, this script uses timestamped ping traffic and actual routing-table changes.

It records:

| Metric | Description |
|---|---|
| Outage | Longest measured gap between ping replies around the event |
| First reply | Time from the event until the first successful reply |
| Lost packets | Number of ping requests without a reply |
| Route change | Time until R1's route to the H2 LAN changes |

The script supports these scenarios:

- `fail_r1_r2`: Failure of the R1–R2 link.
- `fail_r2_r3`: Failure of the R2–R3 link.
- `cost_r2_r3`: Increase of the OSPF cost on the R2–R3 link to 10.

The cost-change scenario is OSPF-only.

### 12.1 OSPF Reconvergence

After deploying and converging the OSPF lab:

```bash
python frr/measure_reconvergence.py \
    --protocol ospf \
    --runs 3 \
    --duration 70 \
    --label default
```

### 12.2 RIP Reconvergence

After deploying and converging the RIP lab:

```bash
python frr/measure_reconvergence.py \
    --protocol rip \
    --runs 3 \
    --duration 70 \
    --scenarios fail_r1_r2 fail_r2_r3 \
    --label default
```

### 12.3 Output

The script writes the results to:

```text
results/frr/ospf_reconvergence_default.csv
results/frr/rip_reconvergence_default.csv
```

It also prints mean and standard deviation values for each scenario.

The script restores each event after its run and waits for the baseline route to return.

**Measurement note:** Real-router convergence includes protocol timers, SPF scheduling, kernel updates, and forwarding-table programming. These measurements are not directly equivalent to the simulator's rounds or simulated milliseconds. Compare trends and behavior rather than treating the two time scales as identical.

The measured results are reported in section 14.4. The script uses a monotonic timer, because the WSL wall clock stepped by about 930 s during early runs; `first_reply_s` values that were corrupted by such a step are recorded as missing.

---

## 13. Simulator-versus-FRR Comparison

The project compares the simulator's stable routing results with the routing tables collected from FRR.

### 13.1 OSPF Comparison

```bash
python frr/compare_with_simulator.py \
    --protocol ospf \
    --frr-dir results/frr/ospf/stable \
    --csv results/frr/ospf_stable_compare.csv
```

### 13.2 RIP Comparison

```bash
python frr/compare_with_simulator.py \
    --protocol rip \
    --frr-dir results/frr/rip/stable \
    --csv results/frr/rip_stable_compare.csv
```

The comparison evaluates directed router-to-router path costs and next hops.

The RIP comparison accounts for the metric convention difference between FRR and the simulator.

### 13.3 Recorded Stable Validation Results

The published stable comparison files contain 30 directed router-to-router comparisons for each protocol.

| Protocol | Path-cost agreement | Next-hop agreement |
|---|---:|---:|
| OSPF | 30/30 | 30/30 |
| RIP | 30/30 | 30/30 |

Both stable protocol comparisons achieved complete agreement in the recorded comparison results.

---

## 14. Experimental Results

The project includes generated simulation results and real FRR validation evidence.

### 14.1 Six-Router Stable Simulation Results

The following measurements are taken from the six-router weighted experiment in `results/summary.md`.

Values represent mean ± sample standard deviation over three seeds.

| Algorithm | Convergence time (ms) | Rounds | Messages | Path-cost agreement |
|---|---:|---:|---:|---:|
| Link-State | 15.7 ± 7.5 | 4.3 ± 0.6 | 54.0 ± 0.0 | 100% |
| Distance-Vector | 16.3 ± 6.5 | 4.3 ± 0.6 | 78.0 ± 3.0 | 100% |
| Split Horizon | 16.3 ± 6.5 | 4.3 ± 0.6 | 58.3 ± 1.5 | 100% |
| Poisoned Reverse | 16.3 ± 6.5 | 4.3 ± 0.6 | 78.0 ± 3.0 | 100% |

### 14.2 Six-Router Link-Failure Results

The following results are from the six-router weighted link-failure experiment.

| Algorithm | Convergence time (ms) | Rounds | Messages | Path-cost agreement |
|---|---:|---:|---:|---:|
| Link-State | 7.3 ± 4.6 | 5.0 ± 0.0 | 14.0 ± 0.0 | 100% |
| Distance-Vector | 29.3 ± 18.5 | 5.0 ± 0.0 | 18.0 ± 0.0 | 100% |
| Split Horizon | 18.7 ± 4.2 | 4.7 ± 0.6 | 11.0 ± 2.6 | 100% |
| Poisoned Reverse | 17.3 ± 3.1 | 4.3 ± 0.6 | 19.0 ± 2.0 | 100% |

These are simulated measurements. They should not be interpreted as real-router convergence times.

### 14.3 Scalability Experiments

The random-topology experiment suite evaluates networks containing:

- 10 routers.
- 50 routers.
- 200 routers.

It measures stable convergence, cost changes, and link failures across all four algorithms.

The generated `summary.md` contains the full measurements, including communication overhead, convergence behavior, and other recorded metrics for the tested configurations.

### 14.4 FRR Reconvergence Results (real routers)

Measured with `frr/measure_reconvergence.py`, 3 runs per scenario, default timers, ping every 0.2 s. Values are mean ± sample standard deviation.

| Protocol | Scenario | Outage (s) | Packets lost | Route change at R1 (s) |
|---|---|---:|---:|---:|
| OSPF | Link R1-R2 down | 0.000 ± 0.000 | 0 | 1.418 ± 0.028 |
| OSPF | Link R2-R3 down | 0.000 ± 0.000 | 0 | 0.617 ± 0.010 |
| OSPF | Cost R2-R3 set to 10 | 0.000 ± 0.000 | 0 | 0.682 ± 0.005 |
| RIP | Link R1-R2 down | 13.464 ± 9.493 | 65.0 ± 46.5 | 0.706 ± 0.092 |
| RIP | Link R2-R3 down | 21.081 ± 6.487 | 102.3 ± 31.8 | 0.601 ± 0.007 |

Failures were injected by taking the interface down, so OSPF detected them immediately and an alternate path existed; no ping was lost at the 0.2 s probe interval. RIP lost traffic for several seconds, with a large spread between runs, consistent with its periodic update cycle (an interpretation, not directly measured). With only 3 runs the standard deviations are rough estimates. Raw data: `results/frr/ospf_reconvergence_default.csv` and `results/frr/rip_reconvergence_default.csv`.

---

## 15. Count-to-Infinity Experiments

The project includes dedicated scenarios to examine the count-to-infinity problem in Distance-Vector routing.

The experiments compare plain Distance-Vector, Distance-Vector with Split Horizon, and Distance-Vector with Poisoned Reverse. The tested scenarios include a line topology, the textbook triangle (link cost 4 to 60) and a three-router loop.

### Observations

- **Plain DV:** counts up to infinity in the tested scenarios (15 rounds on the line, 47 on the triangle).
- **Split Horizon:** converges quickly on the line topology, but without timers it can leave stale routes (2 routers with a wrong route in the triangle, 3 in the three-router loop).
- **Poisoned Reverse:** fixes the two-node bounce (3 rounds on the triangle) but does not stop the three-router loop (still 15 rounds).
- **Link-State:** never counts to infinity (1 to 2 rounds).

Split Horizon and Poisoned Reverse reduce certain routing problems but are not universal solutions to all Distance-Vector loops.

The detailed results and event traces are available in:

- `results/count_to_infinity.csv`
- `results/count_to_infinity_trace.csv`

---

## 16. Packet Captures

Packet captures were recorded in the FRR validation environment with `tcpdump` on R1 eth1 (toward R2).

| File | Protocol | Contents |
|---|---|---|
| `captures/ospf_r1_eth1.pcapng` | OSPF (IP protocol 89) | 38 packets: 16 Hello, 10 Database Description, 8 LS Update, 4 LS Ack; recorded while the R1-R2 link was taken down and restored |
| `captures/rip_r1_eth1.pcapng` | RIPv2 (UDP 520) | 5 packets: Request and Response messages, periodic updates about every 30 s |
| `captures/ANNOTATED.md` | both | per-packet addresses, ports and message types |

Both captures were recorded with zero packets dropped. Annotated Wireshark screenshots are in `screenshots/`.

### Open a capture in Wireshark

1. Launch Wireshark on the host machine.
2. Select File > Open and choose the `.pcapng` file from `captures/`.
3. Apply a display filter: `ospf` or `rip`.

## 17. Automated Testing

The project includes automated tests for the simulator and FRR tooling.

Run the complete test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

The test suite covers:

- Simulator functionality.
- Link-State and Distance-Vector behavior.
- Routing events and convergence.
- Routing-table validation.
- FRR lab generation and supporting utilities.

These tests do not require a running Docker or Containerlab environment.

---

## 18. Known Limitations

The project uses a controlled simulation model. Its results should be interpreted within the following limitations.

- The simulator uses triggered updates and does not implement periodic routing updates, hold-down timers, or route timeouts.
- Real RIP timers, including periodic updates and route expiration, are not fully modeled.
- Split Horizon may leave stale routing entries because the simulator does not implement route expiration.
- Poisoned Reverse does not eliminate every possible multi-router routing loop.
- The simulator does not model packet loss.
- Link-State flooding is assumed to be reliable.
- Simulated convergence time and message rounds are not directly comparable to real-router wall-clock convergence.
- FRR measurements depend on protocol timers, SPF scheduling, operating-system processing, and forwarding-table updates.

These limitations distinguish the simplified simulation environment from real routing-protocol implementations.

---

## 19. Project Deliverables and Evidence

The repository contains the main implementation and supporting experimental evidence:

- Python routing simulator.
- Link-State and Distance-Vector implementations.
- Split Horizon and Poisoned Reverse variants.
- Network topology and event configuration files.
- Count-to-infinity experiment results.
- Scalability and performance measurements.
- Generated experimental figures.
- FRRouting OSPF and RIP configurations.
- Stable routing-table snapshots.
- Simulator-versus-FRR comparison CSV files.
- OSPF link-failure evidence.
- OSPF and RIP packet captures.
- Automated tests.

Course deliverables in this repository:

- `report/Project18_Report.pdf` (and `.docx`) — technical report
- `results/figures/architecture_frr_lab.png` — topology + addressing plan
- `screenshots/` — annotated Wireshark and terminal screenshots
- `results/frr/*_reconvergence_default.csv` — real-router reconvergence measurements
- `captures/ANNOTATED.md` — annotated protocol fields for OSPF and RIP traces
- `AI_USE_DISCLOSURE.md`
- `results/evidence/` — traceroute-style paths and evaluation table

---

## 20. Team Information

**Course:** Computer Networks (CS-3001)
**Project:** 18

| Team Member | Student ID |
|---|---|
| Marium Imran | 24K-0906 |
| Armeen Azam | 24K-0654 |

---

## 21. AI Use Disclosure

See `AI_USE_DISCLOSURE.md`.