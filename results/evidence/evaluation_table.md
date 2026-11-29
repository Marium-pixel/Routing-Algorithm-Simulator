# Experimental evaluation (mean ± sample std, 3 seeds)

| Topology | Condition | Algorithm | Conv. ms | Rounds | Messages | Path-cost |
|---|---|---|---:|---:|---:|---:|
| six_weighted | stable | ls | 15.7 ± 7.5 | 4.3 ± 0.6 | 54.0 ± 0.0 | 100.0% |
| six_weighted | stable | dv | 16.3 ± 6.5 | 4.3 ± 0.6 | 78.0 ± 3.0 | 100.0% |
| six_weighted | stable | dv-split-horizon | 16.3 ± 6.5 | 4.3 ± 0.6 | 58.3 ± 1.5 | 100.0% |
| six_weighted | stable | dv-poison-reverse | 16.3 ± 6.5 | 4.3 ± 0.6 | 78.0 ± 3.0 | 100.0% |
| six_weighted | cost_change | ls | 2.7 ± 1.5 | 4.0 ± 0.0 | 18.0 ± 0.0 | 100.0% |
| six_weighted | cost_change | dv | 11.3 ± 5.0 | 5.0 ± 0.0 | 20.0 ± 0.0 | 100.0% |
| six_weighted | cost_change | dv-split-horizon | 12.3 ± 7.0 | 4.3 ± 1.2 | 11.0 ± 3.6 | 100.0% |
| six_weighted | cost_change | dv-poison-reverse | 13.0 ± 0.0 | 4.3 ± 0.6 | 22.0 ± 2.0 | 100.0% |
| six_weighted | link_failure | ls | 7.3 ± 4.6 | 5.0 ± 0.0 | 14.0 ± 0.0 | 100.0% |
| six_weighted | link_failure | dv | 29.3 ± 18.5 | 5.0 ± 0.0 | 18.0 ± 0.0 | 100.0% |
| six_weighted | link_failure | dv-split-horizon | 18.7 ± 4.2 | 4.7 ± 0.6 | 11.0 ± 2.6 | 100.0% |
| six_weighted | link_failure | dv-poison-reverse | 17.3 ± 3.1 | 4.3 ± 0.6 | 19.0 ± 2.0 | 100.0% |
| random10 | stable | ls | 20.3 ± 4.0 | 5.3 ± 1.2 | 190.0 ± 0.0 | 100.0% |
| random10 | stable | dv | 27.0 ± 2.6 | 5.7 ± 0.6 | 329.0 ± 19.2 | 100.0% |
| random10 | stable | dv-split-horizon | 27.0 ± 2.6 | 5.7 ± 0.6 | 238.3 ± 11.4 | 100.0% |
| random10 | stable | dv-poison-reverse | 27.0 ± 2.6 | 5.7 ± 0.6 | 329.0 ± 19.2 | 100.0% |
| random50 | stable | ls | 36.0 ± 1.7 | 9.7 ± 1.2 | 4950.0 ± 0.0 | 100.0% |
| random50 | stable | dv | 51.7 ± 2.3 | 10.7 ± 0.6 | 13434.0 ± 1148.3 | 100.0% |
| random50 | stable | dv-split-horizon | 51.7 ± 2.3 | 10.7 ± 0.6 | 8979.0 ± 802.5 | 100.0% |
| random50 | stable | dv-poison-reverse | 51.7 ± 2.3 | 10.7 ± 0.6 | 13434.0 ± 1148.3 | 100.0% |
| random200 | stable | ls | 58.7 ± 3.2 | 14.3 ± 1.2 | 79800.0 ± 0.0 | 100.0% |
| random200 | stable | dv | 81.0 ± 3.0 | 15.0 ± 1.0 | 267323.0 ± 3103.7 | 100.0% |
| random200 | stable | dv-split-horizon | 81.0 ± 3.0 | 14.7 ± 0.6 | 178725.0 ± 2211.0 | 100.0% |
| random200 | stable | dv-poison-reverse | 81.0 ± 3.0 | 15.0 ± 1.0 | 267323.0 ± 3103.7 | 100.0% |