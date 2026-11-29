# AI-use disclosure

| Item | Detail |
|---|---|
| Tool(s) | Claude (Anthropic), used for code drafting/extension, the FRR lab generator, tests, the architecture diagram and the report draft |
| What AI did | Drafted/extended the simulator, experiment scripts, FRR lab generator and unit tests; produced the README, the architecture diagram and a draft of the report |
| What the team did | **[Edit to match what you really did]** Reviewed and ran all code, deployed the FRR lab, saved routing tables, captured packets, took Wireshark screenshots, checked every number in the report against results/ |
| Verification | 22 unit tests pass; every simulator run is validated against NetworkX Dijkstra; simulator vs FRR routing tables agree 30/30 for OSPF (stable and R1-R2 failure) and RIP (stable) |
| Parts not independently verified | **[Edit]** e.g. FRR timed reconvergence if not run by the team |
