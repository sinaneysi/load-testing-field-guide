#!/usr/bin/env python3
"""A tiny HTTP service with a known capacity, for load-testing practice.

Each request needs one of WORKERS workers for SERVICE_MS milliseconds.
So the capacity is WORKERS / (SERVICE_MS / 1000) requests per second.
With the defaults (4 workers, 20 ms) the capacity is 200 req/s.

Below capacity, latency stays near SERVICE_MS. Above it, requests wait
in a queue, latency climbs, and once QUEUE_LIMIT requests are waiting the
service answers 503. That is the knee, on purpose.

Endpoints:
  GET /         one unit of work, returns 200 (or 503 when the queue is full)
  GET /metrics  current utilization and saturation, as plain text

Only the Python standard library is used. Run on your own machine only:

  python3 target.py                      # defaults
  WORKERS=8 SERVICE_MS=10 python3 target.py   # capacity 800 req/s
"""
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = int(os.environ.get("WORKERS", "4"))
SERVICE_MS = float(os.environ.get("SERVICE_MS", "20"))
QUEUE_LIMIT = int(os.environ.get("QUEUE_LIMIT", "100"))
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8765"))

workers = threading.BoundedSemaphore(WORKERS)
lock = threading.Lock()
state = {"busy": 0, "queued": 0, "served": 0, "rejected": 0}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):  # keep the console quiet under load
        pass

    def _send(self, code, body):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/metrics":
            with lock:
                s = dict(state)
            util = s["busy"] / WORKERS
            self._send(200, (
                f"capacity_rps {WORKERS / (SERVICE_MS / 1000):.0f}\n"
                f"workers {WORKERS}\n"
                f"utilization {util:.2f}\n"
                f"saturation_queued {s['queued']}\n"
                f"served_total {s['served']}\n"
                f"rejected_total {s['rejected']}\n"
            ))
            return
        if self.path != "/":
            self._send(404, "not found\n")
            return

        with lock:
            if state["queued"] >= QUEUE_LIMIT:
                state["rejected"] += 1
                full = True
            else:
                state["queued"] += 1
                full = False
        if full:
            self._send(503, "queue full\n")
            return

        workers.acquire()  # wait here when all workers are busy
        with lock:
            state["queued"] -= 1
            state["busy"] += 1
        try:
            time.sleep(SERVICE_MS / 1000)  # the "work"
        finally:
            with lock:
                state["busy"] -= 1
                state["served"] += 1
            workers.release()
        self._send(200, "ok\n")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 1024


if __name__ == "__main__":
    cap = WORKERS / (SERVICE_MS / 1000)
    print(f"target on http://{HOST}:{PORT}  workers={WORKERS} service={SERVICE_MS:g}ms "
          f"queue_limit={QUEUE_LIMIT}  capacity≈{cap:.0f} req/s")
    Server((HOST, PORT), Handler).serve_forever()
