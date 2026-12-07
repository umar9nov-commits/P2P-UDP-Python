# Project Report

Semester project report for EC-330 Computer Networks: decentralized peer-to-peer group chat and file sharing over UDP.

**Report:** [P2P-UDP_Project_Report.pdf](P2P-UDP_Project_Report.pdf) (53 pages)

## Test setup: 4 laptops on the same Wi-Fi

One peer per laptop, all on UDP port 5001, subnet `192.168.18.0/24`.

| PC | Member | Peer address | Terminal | Role in the tests |
|----|--------|--------------|----------|-------------------|
| A | NS Umar Yasir | 192.168.18.146:5001 | Windows Terminal, PowerShell | shares `fileA.bin` and `big.bin`; bootstrap peer in test 9 |
| B | GC Hammad Siddiqui | 192.168.18.61:5001 | Windows PowerShell (Administrator) | shares `fileB.bin`; terminated during the download in test 8 |
| C | ASC Uzzaim Taufique | 192.168.18.137:5001 | Windows Terminal, PowerShell (`py` launcher) | downloader in tests 6 and 8 |
| D | GC M Abdullah | 192.168.18.152:5001 | Windows Terminal, Command Prompt | joins late (test 2), leaves and crashes (test 7), rejoins with an empty storage folder (test 10) |

Test files: `fileA.bin` (3 MB) and `big.bin` (20 MB) on PC A, `fileB.bin` (3 MB) on PC B, filled with random bytes.

## Test results

All 10 tests passed. The steps of each test are in [DEMO_TEST_PLAN.md](../DEMO_TEST_PLAN.md) and Section 9 of the report.

| # | Test | Pass criterion | Result | Screenshots |
|---|------|----------------|--------|-------------|
| 1 | Peer discovery without a server | each PC prints `is now active` for the other two | Passed | [A](screenshots/test01_PC-A_Umar.png), [B](screenshots/test01_PC-B_Hammad.png), [C](screenshots/test01_PC-C_Uzzaim.png) |
| 2 | Detecting a peer joining | all 4 PCs list each other in `/peers` | Passed | [A](screenshots/test02_PC-A_Umar.png), [B](screenshots/test02_PC-B_Hammad.png), [C](screenshots/test02_PC-C_Uzzaim.png), [D](screenshots/test02_PC-D_Abdullah.png) |
| 3 | Group chat: in order, no duplicates | all messages in order (seq 1, 2, 3), no duplicates, ACKs received | Passed | [A](screenshots/test03_PC-A_Umar.png), [B](screenshots/test03_PC-B_Hammad.png), [C](screenshots/test03_PC-C_Uzzaim.png), [D](screenshots/test03_PC-D_Abdullah.png) |
| 4 | Reliability with packet loss (`--loss 0.2`) | `Retransmitting` lines; all 10 messages arrive in order | Passed | [A](screenshots/test04_PC-A_Umar.png), [B](screenshots/test04_PC-B_Hammad.png), [C](screenshots/test04_PC-C_Uzzaim.png), [D](screenshots/test04_PC-D_Abdullah.png) |
| 5 | Distributed file storage | `/files`: every chunk on 2 peers; no PC has all chunks | Passed | [A](screenshots/test05_PC-A_Umar.png), [B](screenshots/test05_PC-B_Hammad.png), [C](screenshots/test05_PC-C_Uzzaim.png), [D](screenshots/test05_PC-D_Abdullah.png) |
| 6 | Multi-source download with integrity check | `SHA-256 OK`; chunks from more than one peer; hashes equal | Passed | [C](screenshots/test06_PC-C_Uzzaim.png), [C hash](screenshots/test06_PC-C_Uzzaim_hash.png), [A hash](screenshots/test06_PC-A_Umar_hash.png) |
| 7 | Detecting a peer leaving and crashing | `left the group`, then `inactive (timeout)` after about 6 s | Passed | [A](screenshots/test07_PC-A_Umar.png), [B](screenshots/test07_PC-B_Hammad.png), [C](screenshots/test07_PC-C_Uzzaim.png), [D](screenshots/test07_PC-D_Abdullah.png) |
| 8 | Fault tolerance: peer terminated during a download (main demo) | `SHA-256 OK` and holder switches > 0 | Passed | [A](screenshots/test08_PC-A_Umar.png), [A hash](screenshots/test08_PC-A_Umar_hash.png), [B](screenshots/test08_PC-B_Hammad.png), [C 1](screenshots/test08_PC-C_Uzzaim_1.png), [C 2](screenshots/test08_PC-C_Uzzaim_2.png), [C hash](screenshots/test08_PC-C_Uzzaim_hash.png), [D](screenshots/test08_PC-D_Abdullah.png) |
| 9 | Bootstrap peer not needed after joining | B, C, D still chat after A leaves | Passed | [A](screenshots/test09_PC-A_Umar.png), [B](screenshots/test09_PC-B_Hammad.png), [C](screenshots/test09_PC-C_Uzzaim.png), [D](screenshots/test09_PC-D_Abdullah.png) |
| 10 | File availability at joining | `Took my share of ...`; downloaded file identical | Passed | [D 1](screenshots/test10_PC-D_Abdullah_1.png), [D 2](screenshots/test10_PC-D_Abdullah_2.png), [D 3](screenshots/test10_PC-D_Abdullah_3.png), [B hash](screenshots/test10_PC-B_Hammad_hash.png) |

Hashes were compared with `Get-FileHash` (PowerShell) and `certutil -hashfile` (Command Prompt).

### Values measured during the 4-PC run

| Test | Quantity | Value |
|------|----------|-------|
| 6 | Download of `fileA.bin` (3 MB) on C, 3 sources | 1.5 s (16.8 Mbit/s), 0 switches |
| 10 | Download of `fileB.bin` (3 MB) on D, 3 sources | 0.9 s (28.0 Mbit/s), 0 switches |
| 8 | Download of `big.bin` (20 MB) on C while B is terminated | 7.0 s (24.0 Mbit/s), 33 switches, SHA-256 OK |
| 7, 8 | Time to detect a crashed peer (window closed) | 5.5-5.9 s (timeout 6 s, heartbeat 2 s) |
| 7, 9 | Time to detect a peer that leaves with `/quit` | immediate (LEAVE message) |
| 4 | Chat, 10 messages to 3 peers, 20 % loss at every peer | 17 retransmissions; 30/30 delivered, in order |

## Contents

- `P2P-UDP_Project_Report.pdf`: the full report (design, protocol specification, flow diagrams, test cases with screenshots, measurements, discussion, CEP attributes, commit history).
- `screenshots/`: terminal screenshots of the 10 tests, named `test<NN>_PC-<X>_<member>[_<detail>].png`.
  `first_lan_trial_PC-B_Hammad.png` and `first_lan_trial_PC-C_Uzzaim.png` are from the first trial with 3 laptops
  (report Appendix B): PC B first started with the address of a virtual network card (`172.17.61.87`) and joined
  the group after a restart with its Wi-Fi address.
- `measurements/`: raw results of the measurements in Section 10 of the report (file size, packet loss, number of peers, holder crash).
  - `run_measurements.py` starts 3 or 4 peers on one computer (`--local`) and runs every case.
  - `summary.json` holds all measured values; `<case>_results_5003.csv` is the results file written by the downloader (PC C, port 5003 in the local run) in each case.

To repeat the measurements:

```
python report/measurements/run_measurements.py . ../measurements_out
```
