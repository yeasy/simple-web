import http.client
import pickle
import subprocess
import sys
import tempfile
import unittest
from collections import OrderedDict
from pathlib import Path


class VisitTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.history = Path(temp.name, "pickle_data.txt")
        script = Path(__file__).resolve().with_name("index.py")
        server = subprocess.Popen(
            [sys.executable, str(script), "127.0.0.1", "0"],
            cwd=temp.name,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        self.addCleanup(server.stdout.close)
        self.addCleanup(server.wait, timeout=5)
        self.addCleanup(server.terminate)
        self.port = int(server.stdout.readline().split()[-1])

    def request(self, path, method="GET"):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
        try:
            conn.request(method, path)
            response = conn.getresponse()
            return response.status, response.read().decode()
        finally:
            conn.close()

    def test_get_counts_by_socket_pair_and_reads_legacy_history(self):
        visits = OrderedDict([
            (("127.0.0.1", "127.0.0.1"), [7, "2015-08-03 00:00:00"]),
            (("192.0.2.1", "192.0.2.2"), [2, "2015-08-03 00:00:00"]),
        ])
        self.history.write_bytes(pickle.dumps(visits, protocol=0))
        for path, count in [("/", 8), ("/index.html?test=1", 9)]:
            status, html = self.request(path)
            self.assertEqual(status, 200)
            self.assertIn("LOCAL: 127.0.0.1", html)
            self.assertIn("to WebServer &lt;127.0.0.1&gt;", html)
            self.assertIn(f">{count}</span> requests", html)
            self.assertIn(">2</span> requests", html)

    def test_probes_do_not_count_visits(self):
        self.assertEqual(self.request("/healthz"), (200, "ok\n"))
        for path in ("/", "/index.html", "/healthz"):
            self.assertEqual(self.request(path, "HEAD"), (200, ""))
        self.assertFalse(self.history.exists())
        self.assertIn(">1</span> requests", self.request("/")[1])

    def test_non_page_paths_cannot_expose_files_or_count_visits(self):
        self.request("/")
        self.history.with_name("secret.txt").write_text("test data")
        for path in ("/secret.txt", "/pickle_data.txt", "/%70ickle_data.txt", "/favicon.ico"):
            self.assertEqual(self.request(path)[0], 404)
        self.assertIn(">2</span> requests", self.request("/")[1])
