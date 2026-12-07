
# Decentralized P2P Group Chat and File Sharing Using UDP

A group chat and file-sharing application with **no central server and no
central storage**. Every peer is both client and server. All traffic is UDP;
reliability (ACK, retransmission, ordering, duplicate removal) is built on
top of it. The full message format is in [PROTOCOL.md](PROTOCOL.md).

## Features

| Requirement | How it is done |
|---|---|
| Peer discovery and membership | LAN broadcast of JOIN (or a bootstrap peer with `--join`), WELCOME with the member list, HEARTBEAT every 2 s, crash after 6 s of silence, LEAVE on `/quit` |
| Group chat | Per-sender sequence numbers, ACK + retransmission, reorder buffer, duplicate removal |
| Reliable transfer over UDP | Two streams (0 = chat, 1 = files), each with its own seq numbers and ACK table |
| Distributed storage | Files cut into 64 KB chunks; chunk `i` is stored on members `i mod n` and `(i+1) mod n`, so every chunk has 2 copies and no peer has the whole file |
| File availability at joining | Every peer sends a new member the list of shared files; the new member fetches its share and announces it with HAVE_CHUNK |
| Multi-source download | Each chunk is requested from a random holder, so chunks come from several peers in parallel; SHA-256 check per chunk and per file |
| Fault tolerance | If a holder leaves, crashes, stops sending or sends a bad chunk, the chunk is requested from the other holder |

## Requirements

- Python 3.8 or newer. No extra packages.
- All laptops on the **same network** (same Wi-Fi, router or phone hotspot).
- UDP ports **5001-5010** allowed through the firewall. On Windows, run once in an
  Administrator PowerShell and set the Wi-Fi network profile to **Private**:

  ```
  New-NetFirewallRule -DisplayName "P2P-UDP" -Direction Inbound -Protocol UDP -LocalPort 5001-5010 -Action Allow
  ```

## Run

On each laptop (one peer per laptop):

```
git clone https://github.com/umar9nov-commits/P2P-UDP-Python.git
cd P2P-UDP-Python
python peer.py 5001
```

On Windows `py peer.py 5001` works as well. The first line shows the peer id,
e.g. `Reliable UDP Peer started: 192.168.18.146:5001`.

Options:

| Option | Use |
|---|---|
| `--join 192.168.1.5:5001` | Join through a running peer when the network blocks broadcast |
| `--no-broadcast` | Find peers only through `--join` |
| `--ip 192.168.1.5` | Set my own IP when the laptop has several network cards (VPN, VirtualBox) |
| `--loss 0.1` | Test mode: drop 10% of received packets to show retransmission |
| `--local` | Several peers on one computer (127.0.0.1), e.g. `python peer.py 5002 --local` |

Commands inside the program:

| Command | Action |
|---|---|
| any text | send a chat message to the group |
| `/peers` | list active peers |
| `/share <file>` | share a file (cut into chunks and stored on the peers) |
| `/files` | list shared files and how many chunks each peer stores |
| `/get <file>` | download a shared file into `downloads_<port>/` |
| `/quit` | leave the group |

Each peer keeps its chunks in `storage_<port>/` and writes one line per
finished download to `results_<port>.csv` (time, size, seconds, Mbit/s,
sources, holder switches, loss) for the measurements.

To check that a downloaded file is identical to the original, compare the
SHA-256 hashes on both laptops:

```
Get-FileHash downloads_5001\fileA.bin                 (PowerShell)
certutil -hashfile downloads_5001\fileA.bin SHA256    (Command Prompt)
```

## Project report and test results

The full project report is [report/P2P-UDP_Project_Report.pdf](report/P2P-UDP_Project_Report.pdf).
The application was tested on **4 laptops** on the same Wi-Fi, one peer per laptop:

| PC | Member | Peer address |
|---|---|---|
| A | NS Umar Yasir | 192.168.18.146:5001 |
| B | GC Hammad Siddiqui | 192.168.18.61:5001 |
| C | ASC Uzzaim Taufique | 192.168.18.137:5001 |
| D | GC M Abdullah | 192.168.18.152:5001 |

All 10 tests of [DEMO_TEST_PLAN.md](DEMO_TEST_PLAN.md) passed:

| # | Test | Result |
|---|---|---|
| 1 | Peer discovery without a server | Passed |
| 2 | Detecting a peer joining | Passed |
| 3 | Group chat: in order, no duplicates | Passed |
| 4 | Reliability with packet loss | Passed |
| 5 | Distributed file storage | Passed |
| 6 | Multi-source download with integrity check | Passed |
| 7 | Detecting a peer leaving and crashing | Passed |
| 8 | Fault tolerance: peer terminated during a download | Passed |
| 9 | Bootstrap peer not needed after joining | Passed |
| 10 | File availability at joining | Passed |

In the main demo (test 8) PC C downloaded the 20 MB `big.bin` in 7.0 s while PC B was
terminated: 33 chunks were switched to the other holder and the file was identical (SHA-256 OK).
A crashed peer was detected after 5.5-5.9 s, a peer leaving with `/quit` at once.

The terminal screenshots of every test on each PC are in [report/screenshots](report/screenshots)
(listed per test in [report/README.md](report/README.md)), and the measurement data of the report
in [report/measurements](report/measurements).

## Files

| File | Content |
|---|---|
| `peer.py` | Main program: discovery, membership, heartbeats, reliable ordered chat |
| `file_sharing.py` | Chunks, placement, storing, multi-source download, fault tolerance, new-peer share |
| `protocol.py` | 14-byte header, packing and checking packets |
| `PROTOCOL.md` | Protocol specification |
| `DEMO_TEST_PLAN.md` | Step-by-step test on 4 laptops, one test per requirement |
| `report/` | Project report (PDF), screenshots of the 4-PC tests, measurement script and results |
| `tests/` | Early experiments with UDP reliability and ordering |
| other `.py` files | Earlier single-step experiments (chunking, manifest, reassembly) |
