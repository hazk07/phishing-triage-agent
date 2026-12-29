import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest import mock

import app


class AppTest(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        quiet = mock.patch.object(app.Handler, "log_message")
        quiet.start()
        self.addCleanup(quiet.stop)

    def post(self, data, kind="application/json"):
        request = urllib.request.Request(self.url + "/check", json.dumps(data).encode(),
                                         {"Content-Type": kind})
        return json.load(urllib.request.urlopen(request, timeout=5))

    def test_page_loads(self):
        self.assertIn(b"scam", urllib.request.urlopen(self.url, timeout=5).read())

    def test_check_returns_verdict(self):
        with mock.patch("agent.triage", return_value={"verdict": "not sure", "reasons": []}):
            self.assertEqual(self.post({"message": "hi"})["verdict"], "not sure")

    def test_bad_requests_are_rejected(self):
        for data, kind in (({"message": ""}, "application/json"), ({"message": "hi"}, "text/plain")):
            with self.assertRaises(urllib.error.HTTPError):
                self.post(data, kind)


if __name__ == "__main__":
    unittest.main()
