# /// script
# dependencies = ["websockets>=14,<17"]
# ///
# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
"""Read-only Moonraker event subscriber. No print or motion commands."""
import json
import sys
import time
from urllib.parse import urlsplit

def observe(socket, emit, timeout=1800):
    socket.send(json.dumps({"jsonrpc":"2.0", "id":1, "method":"printer.objects.subscribe",
                            "params":{"objects":{"print_stats":["state","filename"],
                                                 "virtual_sdcard":["progress"]}}}))
    last = -1
    job = None
    status = {}
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        msg = json.loads(socket.recv(timeout=max(0, deadline - time.monotonic())))
        if "error" in msg:
            raise RuntimeError("Subscription failed")
        if msg.get("id") == 1:
            result = msg["result"]
            changes, stamp = result["status"], result["eventtime"]
        elif msg.get("method") == "notify_status_update":
            changes, stamp = msg["params"]
        elif msg.get("method") in ("notify_klippy_shutdown", "notify_klippy_disconnected"):
            raise ConnectionError("Printer unavailable")
        else:
            continue
        if stamp <= last:
            continue
        last = stamp
        stats = changes.get("print_stats", {})
        if job and stats.get("filename", job) != job:
            raise RuntimeError("Print changed. Start a new monitor.")
        job = stats.get("filename", job)
        status.update(stats)
        status.update(changes.get("virtual_sdcard", {}))
        emit(dict(status))
        if status.get("state") in ("complete", "cancelled", "error", "standby"):
            return
    raise TimeoutError("Observation window ended")

if __name__ == "__main__":
    from websockets.sync.client import connect
    uri = sys.argv[1]
    target = urlsplit(uri)
    if target.username or target.password or target.query or target.fragment or not target.hostname:
        raise ValueError("Use a credential-free endpoint")
    if target.scheme != "wss" and not (target.scheme == "ws" and target.hostname in ("localhost","127.0.0.1","::1")):
        raise ValueError("Use WSS or a local tunnel")
    with connect(uri, open_timeout=10) as connection:
        observe(connection, lambda state: print(json.dumps(state), flush=True))
