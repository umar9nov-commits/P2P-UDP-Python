"""Measurements for the report (Section 10).

Starts several peers on one computer (--local, ports 5001-5004), sends the
commands through their terminals and collects the results:
  1. download time for 3, 10 and 20 MB files (4 peers, no loss)
  2. packet loss 0 / 5 / 10 / 20 % at the downloader: chat retransmissions and 10 MB download
  3. 10 MB download with 3 peers
  4. 20 MB download while a holder is killed

Usage:  python run_measurements.py <repository folder> <empty work folder>
Writes summary.json and a results_5003.csv per run into the work folder.
"""

import json, os, re, subprocess, sys, threading, time

REPO = os.path.abspath(sys.argv[1])
WORK = os.path.abspath(sys.argv[2])
if os.path.isdir(WORK) and os.listdir(WORK):
    sys.exit(f"{WORK} is not empty: give a new folder for the results")
os.makedirs(WORK, exist_ok=True)
summary = {}


def log(*a):
    print(*a, flush=True)


class Peer:
    def __init__(self, folder, port, extra=()):
        self.port = port
        self.dir = os.path.join(folder, str(port))
        os.makedirs(self.dir)
        cmd = [sys.executable, "-u", os.path.join(REPO, "peer.py"), str(port), "--local", *extra]
        self.p = subprocess.Popen(cmd, cwd=self.dir, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                  errors="replace", bufsize=1)
        self.out = []
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            self.out.append(line.rstrip("\n"))

    def send(self, text):
        self.p.stdin.write(text + "\n")
        self.p.stdin.flush()

    def text(self):
        return "\n".join(self.out)

    def wait_for(self, pattern, timeout=150, start=0):
        end = time.time() + timeout
        while time.time() < end:
            m = re.search(pattern, "\n".join(self.out[start:]))
            if m:
                return m
            time.sleep(0.05)
        return None

    def stop(self):
        try:
            self.send("/quit")
        except Exception:
            pass
        time.sleep(0.5)
        if self.p.poll() is None:
            self.p.kill()


def make_file(path, mb):
    with open(path, "wb") as f:
        f.write(os.urandom(int(mb * 1024 * 1024)))


def group(name, n=4, extra=None):
    folder = os.path.join(WORK, name)
    os.makedirs(folder)
    extra = extra or {}
    peers = [Peer(folder, 5001 + i, extra.get(i, ())) for i in range(n)]
    time.sleep(6)
    return peers


def share(peer, fname, mb):
    make_file(os.path.join(peer.dir, fname), mb)
    start = len(peer.out)
    t0 = time.time()
    peer.send(f"/share {fname}")
    ok = peer.wait_for(rf"Shared {re.escape(fname)}", 200, start)
    t = time.time() - t0
    time.sleep(1.5)
    return round(t, 2) if ok else None


def get(peer, fname, timeout=150):
    start = len(peer.out)
    peer.send(f"/get {fname}")
    m = peer.wait_for(rf"Downloaded {re.escape(fname)} in ([\d.]+) s, SHA-256 OK", timeout, start)
    sw = peer.wait_for(r"holder switches: (\d+)", 5, start)
    asked = peer.wait_for(r"Chunks asked from peers: (\{.*?\})", 5, start)
    return {
        "seconds": float(m.group(1)) if m else None,
        "switches": int(sw.group(1)) if sw else None,
        "asked": asked.group(1) if asked else None,
    }


def stop_all(peers):
    for p in peers:
        if p.p.poll() is None:
            p.stop()


# 1. download time vs file size (4 peers, no loss), 2 runs each
log("== size")
peers = group("size")
A, B, C, D = peers
summary["size"] = []
for mb in (3, 10, 20):
    fname = f"s{mb}.bin"
    st = share(A, fname, mb)
    runs = [get(C, fname) for _ in range(2)]
    summary["size"].append({"mb": mb, "share_s": st, "runs": runs})
    log(mb, st, runs)
stop_all(peers)

# 2. packet loss at the downloader: chat retransmissions and 10 MB download time
log("== loss")
summary["loss"] = []
for loss in (0.0, 0.05, 0.1, 0.2):
    peers = group(f"loss{int(loss * 100)}", extra={2: ("--loss", str(loss))})
    A, B, C, D = peers
    start = len(A.out)
    for i in range(1, 11):
        A.send(f"msg {i}")
        time.sleep(0.15)
    time.sleep(12)
    retrans = sum(1 for l in A.out[start:] if "Retransmitting to Peer 127.0.0.1:5003" in l)
    ct = C.text()
    got = [int(x) for x in re.findall(r"seq=(\d+)\]: msg \d+", ct)]
    in_order = got == list(range(1, 11))
    st = share(A, "f10.bin", 10)
    r = get(C, "f10.bin")
    summary["loss"].append({"loss": loss, "chat_retrans": retrans, "chat_delivered": len(got),
                            "chat_in_order": in_order, "share_s": st, "download": r})
    log(loss, retrans, len(got), in_order, st, r)
    stop_all(peers)

# 3. number of peers: 10 MB with 3 peers (4 peers comes from loss = 0)
log("== three peers")
peers = group("three", n=3)
A, B, C = peers
st = share(A, "f10.bin", 10)
summary["three_peers"] = {"share_s": st, "download": get(C, "f10.bin")}
log(summary["three_peers"])
stop_all(peers)

# 4. crash of a holder during a 20 MB download, 2 runs
log("== crash")
summary["crash"] = []
for run in range(2):
    peers = group(f"crash{run}")
    A, B, C, D = peers
    st = share(A, "big.bin", 20)
    start = len(C.out)
    C.send("/get big.bin")
    time.sleep(0.3)
    B.p.kill()
    m = C.wait_for(r"Downloaded big\.bin in ([\d.]+) s, SHA-256 OK", 150, start)
    sw = C.wait_for(r"holder switches: (\d+)", 5, start)
    det = A.wait_for(r"Peer 127\.0\.0\.1:5002 inactive \(timeout\)", 15)
    summary["crash"].append({"share_s": st, "seconds": float(m.group(1)) if m else None,
                             "switches": int(sw.group(1)) if sw else None,
                             "crash_detected": bool(det)})
    log(summary["crash"][-1])
    stop_all(peers)

with open(os.path.join(WORK, "summary.json"), "w") as f:
    json.dump(summary, f, indent=2)
log("DONE")
