#!/usr/bin/env python3
import os
import pickle
import sys
from collections import OrderedDict
from datetime import datetime
from html import escape
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit


class VisitHistoryReader(pickle.Unpickler):
    """Read the OrderedDict written by previous versions of this demo."""

    def find_class(self, module, name):
        if (module, name) == ("collections", "OrderedDict"):
            return OrderedDict
        raise pickle.UnpicklingError("unexpected visit history type")


class HandlerClass(SimpleHTTPRequestHandler):
    def send_head(self):
        if urlsplit(self.path).path in ("/", "/index.html"):
            self.update_visits()
        return super().send_head()

    def update_visits(self):
        history = Path("pickle_data.txt")
        try:
            with history.open("rb") as stream:
                visits = VisitHistoryReader(stream).load()
        except (FileNotFoundError, EOFError, pickle.UnpicklingError):
            visits = OrderedDict()

        client = self.client_address[0]
        server = self.connection.getsockname()[0]
        key = (client, server)
        now = datetime.now()
        stamp = now.strftime("%Y-%m-%d %H:%M:%S")
        visits[key] = [visits.get(key, [0])[0] + 1, stamp]
        visits.move_to_end(key)

        temp = history.with_suffix(".tmp")
        with temp.open("wb") as stream:
            pickle.dump(visits, stream)
        os.replace(temp, history)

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
        Path("index.html").write_text("\n".join(rows), encoding="utf-8")


if __name__ == "__main__":
    address = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 80
    with HTTPServer((address, port), HandlerClass) as server:
        print(f"Serving HTTP on {address} port {server.server_port}", flush=True)
        server.serve_forever()
