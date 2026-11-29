# Project 18: finishing checklist (run on your Ubuntu VM with Docker + containerlab)

From the repo root. Total time: about 30-40 minutes.

## 1. OSPF: tables, traceroute, captures, timing
```bash
python frr/frrctl.py deploy ospf && sleep 60
python frr/frrctl.py tables ospf --tag stable --print     # screenshot: show ip route on R1
python frr/frrctl.py ping ospf
python frr/frrctl.py traceroute ospf                      # screenshot: H1 -> H2 via R1,R2,R3
# IMPORTANT: your saved OSPF capture has only Hello packets. Capture the adjacency forming:
python frr/frrctl.py capture ospf R1 eth1 --seconds 90 --out captures/ospf_r1_eth1.pcapng --filter "ip proto 89" &
sleep 2; python frr/frrctl.py link ospf down R1 R2; sleep 3; python frr/frrctl.py link ospf up R1 R2; wait
#   -> contains Hello, DB Description, LS Request, LS Update, LS Ack
python frr/measure_reconvergence.py --protocol ospf --runs 3
python frr/frrctl.py deploy ospf --tuned && python frr/measure_reconvergence.py --protocol ospf --runs 3 --label tuned
python frr/frrctl.py destroy ospf
```
## 2. RIP
```bash
python frr/frrctl.py deploy rip && sleep 40
python frr/frrctl.py tables rip --tag stable --print
python frr/frrctl.py traceroute rip
python frr/frrctl.py capture rip R1 eth1 --seconds 60 --out captures/rip_r1_eth1.pcapng --filter "udp port 520"
python frr/measure_reconvergence.py --protocol rip --runs 3
python frr/frrctl.py destroy rip
```
## 3. Wireshark screenshots to take (annotate with arrows/boxes)
- OSPF Hello: router ID, area 0.0.0.0, hello 10 / dead 40, neighbour list, dest 224.0.0.5, IP proto 89
- OSPF DB Description and LS Update (Router-LSA with its links/costs)
- RIPv2 Response: UDP 520 -> 224.0.0.9, command 2, version 2, entries with metric
- Count-to-infinity is simulator-only, so use results/figures/count_to_infinity.png

## 4. Put results into the report
Replace the two red [TO COMPLETE BY TEAM] notes with the reconvergence table
(results/frr/<proto>_reconvergence_*.csv: mean and std) and the screenshots.
