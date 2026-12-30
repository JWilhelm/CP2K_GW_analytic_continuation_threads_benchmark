#!/usr/bin/env python3
"""Table and figure (times.png) from results/: total time, time of the analytic continuation, band gaps, memory."""
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from pathlib import Path

HERE = Path(__file__).parent
SYSTEMS = [("GW_MoS2_aug-SZV_k16", "Monolayer MoS$_2$, 16×16 $k$-points", 10, 5),
           ("GW_Si_aug-TZVP_k8", "Silicon, 8×8×8 $k$-points", 100, 50)]
VERSIONS = [("current_master", "Current CP2K master", "#b0b0b0"), ("pull_request", "This pull request", "#1f77b4")]


def read(folder):
    text = (folder / "run.out").read_text()
    time = {name: float(re.search(rf"^ {name} .* ([0-9]+[.][0-9]+)$", text, re.M).group(1)) for name in ("CP2K", "analyt_conti_and_print")}
    gaps = re.findall(r"G0W0 (?:indirect|direct) band gap \(eV\): +([0-9.]+)", text)
    memory = re.search(r"Estimated peak process memory.*?([0-9]+)\s*$", text, re.M)
    return time["CP2K"], time["analyt_conti_and_print"], gaps, memory and memory.group(1)


plt.rcParams.update({"font.family": "Liberation Sans", "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic",
                     "mathtext.rm": "Liberation Sans", "font.size": 10})
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.1), constrained_layout=True)
print("| System | Nodes | Version | Run | Total time (s) | Analytic continuation (s) | G₀W₀ band gaps (eV) | Highest memory of a process (MiB) |")
print("|---|---|---|---|---|---|---|---|")
for axis, (test, name, major, minor), label in zip(axes, SYSTEMS, "ab"):
    highest = 0
    for i_node, nodes in enumerate(("1_node", "4_nodes")):
        for i_version, (version, version_name, color) in enumerate(VERSIONS):
            runs = [read(p / test) for p in sorted((HERE / "results").glob(f"{version}_{nodes}_run*")) if (p / test / "run.out").exists()]
            for i, (total, continuation, gaps, memory) in enumerate(runs, 1):
                print(f"| {test} | {nodes[0]} | {version_name} | {i} | {total:.1f} | {continuation:.1f} | {', '.join(gaps)} | {memory} |")
            total, continuation = (sum(r[k] for r in runs)/len(runs) for k in (0, 1))
            x = i_node + (i_version - 0.5)*0.38
            axis.bar(x, total - continuation, 0.34, color=color, edgecolor="black", linewidth=0.6,
                     label=version_name if i_node == 0 else None)
            axis.bar(x, continuation, 0.34, bottom=total - continuation, color="#d62728", edgecolor="black", linewidth=0.6,
                     label="of which analytic continuation" if i_node == 0 and i_version == 1 else None)
            axis.text(x, total, f"{total:.0f} s", ha="center", va="bottom")
            highest = max(highest, total)
    axis.set_title(f"({label}) {name}", loc="left", fontsize=10)
    axis.set_xticks([0, 1], ["1 node", "4 nodes"])
    axis.set_ylim(0, 1.45*highest)
    axis.set_ylabel("Total time (s)")
    axis.yaxis.set_major_locator(MultipleLocator(major))
    axis.yaxis.set_minor_locator(MultipleLocator(minor))
    axis.grid(True, color="0.85", linewidth=0.5)
    axis.set_axisbelow(True)
    axis.legend(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1, loc="upper right", fontsize=9)
fig.savefig(HERE / "times.png", dpi=250)
