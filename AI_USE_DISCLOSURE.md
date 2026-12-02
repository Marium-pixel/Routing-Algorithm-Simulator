# AI-use disclosure (CS-3001 Project 18)

Team: Marium Imran (24K-0906), Armeen Azam (24K-0654)

| Item | Detail |
|---|---|
| Tool(s) | Claude (Anthropic) and ChatGPT |
| What AI did | Drafted and extended the Python simulator (LS/DV protocols, runner, experiments, plots), the unit tests, and the FRR/containerlab lab generator and helper scripts. In this final stage Claude also patched `frr/measure_reconvergence.py` (longer wait, partial-result saving, monotonic timer to survive WSL clock jumps), produced the architecture diagram, regenerated `captures/ANNOTATED.md`, and drafted the technical report text, tables and figure captions. |
| What the team did | Ran the containerlab/FRR labs on WSL2 (OSPF and RIP), saved routing tables, ran ping/traceroute, recorded the OSPF and RIP packet captures, took the Wireshark and terminal screenshots, ran `measure_reconvergence.py` (3 runs per scenario) and pushed the results to GitHub. |
| Verification | 23 unit tests pass (`python -m unittest discover -s tests`); every simulator run is checked against NetworkX Dijkstra; simulator vs FRR routing tables agree 30/30 for OSPF (stable and R1-R2 failure) and RIP (stable); report numbers were taken from `results/summary.md` and `results/frr/*_reconvergence_default.csv`. |
| Parts not independently verified | The explanation of RIP outage variation in relation to its 30-second periodic update cycle is an interpretation of the observed results rather than a separately isolated measurement. The approximately 930-second WSL clock jump was inferred from timestamps and was not investigated further. Each FRR reconvergence scenario was repeated only three times, so the reported standard deviations are based on a limited number of observations. |

 
