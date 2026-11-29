"""Create report figures from results/*.csv (run experiments.py and count_to_infinity.py first).

    python plots.py --results results --output results/figures
"""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx

from simulator.topology import Topology

COLORS = {"ls": "#0072B2", "dv": "#D55E00", "dv-split-horizon": "#009E73", "dv-poison-reverse": "#CC79A7"}
MARKERS = {"ls": "o", "dv": "s", "dv-split-horizon": "^", "dv-poison-reverse": "D"}
CONDITIONS = ["stable", "cost_change", "link_failure"]
LABELS = {"convergence_ms": "Convergence time (simulated ms)", "rounds": "Update rounds",
          "messages": "Routing messages", "bytes": "Routing bytes"}


def read(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def scalability(summary: list[dict], out: Path) -> None:
    rows = [r for r in summary if r["suite"] == "random"]
    if not rows:
        return
    for metric, label in LABELS.items():
        fig, axes = plt.subplots(1, 3, figsize=(13, 3.8), sharey=False)
        for ax, condition in zip(axes, CONDITIONS):
            for algorithm, color in COLORS.items():
                pts = sorted((int(r["nodes"]), float(r[f"{metric}_mean"]), float(r[f"{metric}_std"]))
                             for r in rows if r["algorithm"] == algorithm and r["condition"] == condition)
                if not pts:
                    continue
                x, y, e = zip(*pts)
                ax.errorbar(x, y, yerr=e, label=algorithm, color=color, marker=MARKERS[algorithm], capsize=3)
            ax.set_xscale("log")
            if metric in ("messages", "bytes"):
                ax.set_yscale("log")
            ax.set_xticks(sorted({int(r["nodes"]) for r in rows}))
            ax.get_xaxis().set_major_formatter(matplotlib.ticker.ScalarFormatter())
            ax.set_title(condition.replace("_", " "))
            ax.set_xlabel("Nodes")
            ax.grid(alpha=0.3)
        axes[0].set_ylabel(label)
        axes[0].legend(fontsize=8)
        fig.suptitle(f"{label} vs network size (mean ± std, 3 seeds)")
        fig.tight_layout()
        fig.savefig(out / f"scalability_{metric}.png", dpi=150)
        plt.close(fig)


def count_to_infinity(trace: list[dict], out: Path) -> None:
    scenarios = list(dict.fromkeys(r["scenario"] for r in trace))
    if not scenarios:
        return
    fig, axes = plt.subplots(1, len(scenarios), figsize=(5.2 * len(scenarios), 3.8))
    axes = [axes] if len(scenarios) == 1 else list(axes)
    for ax, scenario in zip(axes, scenarios):
        series = defaultdict(list)
        for r in trace:
            if r["scenario"] == scenario:
                series[(r["algorithm"], r["node"])].append((int(r["time_ms"]), int(r["cost"])))
        for (algorithm, node), pts in sorted(series.items()):
            if algorithm == "ls":
                continue
            pts.sort()
            ax.step([t for t, _ in pts], [c for _, c in pts], where="post", color=COLORS[algorithm],
                    linestyle={"X": "-", "Y": "--", "Z": ":", "A": "-", "B": "--", "C": ":"}.get(node, "-"),
                    label=f"{algorithm} @ {node}")
        ax.set_title(scenario.replace("_", " "))
        ax.set_xlabel("Time after event (ms)")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=7)
    axes[0].set_ylabel("Advertised cost to destination")
    fig.suptitle("Count-to-infinity: cost of the affected route over time")
    fig.tight_layout()
    fig.savefig(out / "count_to_infinity.png", dpi=150)
    plt.close(fig)


def delay_figure(summary: list[dict], out: Path) -> None:
    rows = [r for r in summary if r["suite"] == "delay" and r["condition"] == "link_failure"]
    if not rows:
        return
    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    for algorithm, color in COLORS.items():
        pts = sorted(
            (int(r["topology"].replace("six_delay", "").replace("ms", "")),
             float(r["convergence_ms_mean"]), float(r["convergence_ms_std"]))
            for r in rows if r["algorithm"] == algorithm
        )
        if not pts:
            continue
        x, y, e = zip(*pts)
        ax.errorbar(x, y, yerr=e, label=algorithm, color=color, marker=MARKERS[algorithm], capsize=3)
    ax.set_xlabel("One-way link delay (ms)")
    ax.set_ylabel("Convergence time after R1–R2 failure (ms)")
    ax.set_title("Link-failure convergence vs propagation delay")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "delay_convergence.png", dpi=150)
    plt.close(fig)


def addressing_figure(out: Path) -> None:
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    pos = {
        "H1": (-1.2, 1.0), "R1": (0, 1.0), "R2": (1.6, 1.0), "R3": (3.2, 1.0), "H2": (4.4, 1.0),
        "R4": (0, 0.0), "R5": (1.6, 0.0), "R6": (3.2, 0.0),
    }
    edges = [
        ("H1", "R1", "192.168.1.0/24"),
        ("R1", "R2", "10.0.0.0/30  c=1"),
        ("R2", "R3", "10.0.0.4/30  c=1"),
        ("R3", "H2", "192.168.2.0/24"),
        ("R1", "R4", "10.0.0.8/30  c=2"),
        ("R2", "R5", "10.0.0.12/30 c=2"),
        ("R3", "R6", "10.0.0.16/30 c=2"),
        ("R4", "R5", "10.0.0.20/30 c=1"),
        ("R5", "R6", "10.0.0.24/30 c=1"),
    ]
    for a, b, _ in edges:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="#6b7c8a", lw=1.6, zorder=1)
    for a, b, label in edges:
        mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
        ax.text(mx, my + 0.12, label, ha="center", va="bottom", fontsize=7, color="#334")
    loopbacks = {"R1": "10.255.0.1/32", "R2": "10.255.0.2/32", "R3": "10.255.0.3/32",
                 "R4": "10.255.0.4/32", "R5": "10.255.0.5/32", "R6": "10.255.0.6/32"}
    hosts = {"H1": "192.168.1.10", "H2": "192.168.2.10"}
    for name, (x, y) in pos.items():
        color = "#f4d35e" if name.startswith("H") else "#cfe3f5"
        ax.scatter([x], [y], s=1400, c=color, edgecolors="#0072B2", zorder=2)
        ax.text(x, y + 0.02, name, ha="center", va="center", fontsize=10, fontweight="bold", zorder=3)
        extra = hosts.get(name, loopbacks.get(name, ""))
        ax.text(x, y - 0.22, extra, ha="center", va="top", fontsize=7)
    ax.set_xlim(-1.8, 5.0)
    ax.set_ylim(-0.55, 1.55)
    ax.set_title("Architecture and addressing plan (FRR lab = simulator topology)")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "architecture_addressing.png", dpi=150)
    plt.close(fig)


def topology_figure(out: Path) -> None:
    path = Path(__file__).parent / "examples" / "six_router.json"
    topo = Topology.from_json(path)
    graph = topo.to_networkx()
    pos = {"R1": (0, 1), "R2": (1, 1), "R3": (2, 1), "R4": (0, 0), "R5": (1, 0), "R6": (2, 0)}
    fig, ax = plt.subplots(figsize=(5, 3.2))
    nx.draw_networkx(graph, pos, ax=ax, node_color="#cfe3f5", node_size=900, edgecolors="#0072B2")
    nx.draw_networkx_edge_labels(graph, pos, ax=ax, edge_labels={(l.a, l.b): l.cost for l in topo.links})
    ax.set_title("Six-router topology (edge labels = OSPF cost)")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(out / "six_router_topology.png", dpi=150)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", default="results")
    parser.add_argument("--output", default="results/figures")
    args = parser.parse_args()
    results, out = Path(args.results), Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    if (results / "summary.csv").exists():
        rows = read(results / "summary.csv")
        scalability(rows, out)
        delay_figure(rows, out)
    if (results / "count_to_infinity_trace.csv").exists():
        count_to_infinity(read(results / "count_to_infinity_trace.csv"), out)
    topology_figure(out)
    addressing_figure(out)
    print(f"Figures written to {out}/")


if __name__ == "__main__":
    main()
