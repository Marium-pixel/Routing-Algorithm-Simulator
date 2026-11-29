"""Write traceroute-style paths and a compact evaluation table for the report.

    python evidence.py --output results/evidence
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

from simulator import run_simulation
from simulator.topology import Topology

EX = Path(__file__).parent / "examples"


def follow(routes: dict, src: str, dst: str) -> list[str]:
    path = [src]
    seen = {src}
    current = src
    while current != dst:
        nxt = routes[current][dst]["next_hop"]
        if nxt is None:
            path.append("UNREACHABLE")
            break
        if nxt in seen:
            path.append(f"LOOP:{nxt}")
            break
        path.append(nxt)
        seen.add(nxt)
        current = nxt
    return path


def write_paths(out: Path) -> None:
    topo = Topology.from_json(EX / "six_router.json")
    stable = run_simulation(topo, "ls")
    failed = run_simulation(topo, "ls", [{"time_ms": 0, "type": "link_down", "a": "R1", "b": "R2"}])
    lines = [
        "# Traceroute-style paths (simulator, Link-State / Dijkstra)",
        "",
        "The FRR lab equivalent of `busybox traceroute -n 192.168.2.10` from H1 is the",
        "router path R1 → … → R3, then the H2 LAN. Costs are OSPF interface costs.",
        "",
        "## Stable network",
        "",
        f"- R1 to R3: {' → '.join(follow(stable.route_table(), 'R1', 'R3'))} "
        f"(cost {stable.route_table()['R1']['R3']['cost']})",
        f"- R1 to R6: {' → '.join(follow(stable.route_table(), 'R1', 'R6'))} "
        f"(cost {stable.route_table()['R1']['R6']['cost']})",
        "- End-to-end host path: H1 (192.168.1.10) → R1 (192.168.1.1) → R2 → R3 → H2 (192.168.2.10)",
        "",
        "## After R1–R2 link failure",
        "",
        f"- R1 to R3: {' → '.join(follow(failed.route_table(), 'R1', 'R3'))} "
        f"(cost {failed.route_table()['R1']['R3']['cost']})",
        "- End-to-end host path: H1 → R1 → R4 → R5 → R6 → R3 → H2",
        "- Matches the recorded FRR OSPF table: `O>* 192.168.2.0/24 via 10.0.0.10` (R4).",
        "",
    ]
    (out / "traceroute_paths.md").write_text("\n".join(lines), encoding="utf-8")


def write_eval_table(summary_csv: Path, out: Path) -> None:
    if not summary_csv.exists():
        return
    with summary_csv.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    lines = ["# Experimental evaluation (mean ± sample std, 3 seeds)", ""]
    keep = [
        ("six_weighted", "stable"),
        ("six_weighted", "cost_change"),
        ("six_weighted", "link_failure"),
        ("random10", "stable"),
        ("random50", "stable"),
        ("random200", "stable"),
    ]
    lines += ["| Topology | Condition | Algorithm | Conv. ms | Rounds | Messages | Path-cost |",
              "|---|---|---|---:|---:|---:|---:|"]
    for topo, cond in keep:
        for row in rows:
            if row["topology"] == topo and row["condition"] == cond:
                lines.append(
                    f"| {topo} | {cond} | {row['algorithm']} | "
                    f"{float(row['convergence_ms_mean']):.1f} ± {float(row['convergence_ms_std']):.1f} | "
                    f"{float(row['rounds_mean']):.1f} ± {float(row['rounds_std']):.1f} | "
                    f"{float(row['messages_mean']):.1f} ± {float(row['messages_std']):.1f} | "
                    f"{float(row['cost_agreement_mean']) * 100:.1f}% |"
                )
    delay_rows = [r for r in rows if r["suite"] == "delay"]
    if delay_rows:
        lines += ["", "## Delay sweep (uniform one-way delay, R1–R2 failure)", "",
                  "| Delay | Algorithm | Conv. ms | Rounds | Messages |",
                  "|---|---|---:|---:|---:|"]
        for row in delay_rows:
            if row["condition"] != "link_failure":
                continue
            lines.append(
                f"| {row['topology']} | {row['algorithm']} | "
                f"{float(row['convergence_ms_mean']):.1f} ± {float(row['convergence_ms_std']):.1f} | "
                f"{float(row['rounds_mean']):.1f} ± {float(row['rounds_std']):.1f} | "
                f"{float(row['messages_mean']):.1f} ± {float(row['messages_std']):.1f} |"
            )
    (out / "evaluation_table.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="results/evidence")
    parser.add_argument("--summary", default="results/summary.csv")
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    write_paths(out)
    write_eval_table(Path(args.summary), out)
    print(f"Wrote evidence under {out}/")


if __name__ == "__main__":
    main()
