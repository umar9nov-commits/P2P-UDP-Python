# Project Report

Semester project report for EC-330 Computer Networks: decentralized peer-to-peer group chat and file sharing over UDP.

| PC | Member | Peer address |
|----|--------|--------------|
| A | NS Umar Yasir | 192.168.18.146:5001 |
| B | GC Hammad Siddiqui | 192.168.18.61:5001 |
| C | ASC Uzzaim Taufique | 192.168.18.137:5001 |
| D | GC M Abdullah | port 5001 |

## Contents

- `screenshots/`: terminal screenshots of the test cases on the four laptops, named `test<N>_pc-<X>_<what>.png`.
  The first two (`lan_pc-B_...`, `lan_pc-C_...`) show discovery and group chat between PC A, B and C (tests 1 and 3).
- `measurements/`: raw results of the measurements in Section 10 of the report.
  - `run_measurements.py` starts 3 or 4 peers on one computer (`--local`) and runs every case.
  - `summary.json` holds all measured values; `<case>_results_5003.csv` is the results file written by the downloader (PC C, port 5003 in the local run) in each case.

To repeat the measurements:

```
python report/measurements/run_measurements.py . ../measurements_out
```
