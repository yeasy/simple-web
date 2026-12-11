#!/usr/bin/env python3
import json
import os
import pickle
import sys
from collections import OrderedDict
from datetime import datetime
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

MAX_VISITORS = 1000
HISTORY = Path("visits.json")


class VisitHistoryReader(pickle.Unpickler):
    """Read the OrderedDict written by previous versions of this demo."""

    def find_class(self, module, name):
        if (module, name) == ("collections", "OrderedDict"):
            return OrderedDict
        raise pickle.UnpicklingError("unexpected visit history type")


def load_visits():
    try:
        with HISTORY.open(encoding="utf-8") as stream:
            return OrderedDict(((src, dst), [n, stamp]) for src, dst, n, stamp in json.load(stream))
    except FileNotFoundError:
        # Import trusted legacy counters once and leave the original file intact.
        try:
            with Path("pickle_data.txt").open("rb") as stream:
                return VisitHistoryReader(stream).load()
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            return OrderedDict()


class HandlerClass(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.serve_page(head=True)

    def do_GET(self):
        self.serve_page(head=False)

    def serve_page(self, *, head):
        path = self.path.partition("?")[0]
        if path == "/healthz":
            content_type = "text/plain"
            body = b"ok\n"
        elif path in ("/", "/index.html"):
            content_type = "text/html"
            body = None if head else self.update_visits()
        else:
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        if body is not None:
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not head:
            self.wfile.write(body)

    def update_visits(self):
        visits = load_visits()

        client = self.client_address[0]
        server = self.connection.getsockname()[0]
        key = (client, server)
        now = datetime.now()
        stamp = now.strftime("%Y-%m-%d %H:%M:%S")
        visits[key] = [visits.get(key, [0])[0] + 1, stamp]
        visits.move_to_end(key)

        while len(visits) > MAX_VISITORS:
            visits.popitem(last=False)

        temp = HISTORY.with_suffix(".tmp")
        with temp.open("w", encoding="utf-8") as stream:
            json.dump([[*pair, *data] for pair, data in visits.items()], stream)
        os.replace(temp, HISTORY)

        rows = ["<!doctype html><html><body><h1>Real Visit Results</h1>"]
        for (source, destination), (count, timestamp) in visits.items():
            age = (now - datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")).total_seconds()
            color = "red" if age < 3 else "maroon"
            guest = "LOCAL: " + source if source == client else source
            rows.append(
                f'<p>#{timestamp}: <span style="color:{color}">{count}</span> requests '
                f'from &lt;{escape(guest)}&gt; to WebServer &lt;{escape(destination)}&gt;</p>'
            )
        rows.append("</body></html>")
        return "\n".join(rows).encode("utf-8")


if __name__ == "__main__":
    address = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    with HTTPServer((address, port), HandlerClass) as server:
        print(f"Serving HTTP on {address} port {server.server_port}", flush=True)
        server.serve_forever()
