import io
import json
import os
import unittest
from unittest import mock

import agent


class RetryTest(unittest.TestCase):
    def test_timeout_is_retried(self):
        reply = io.BytesIO(json.dumps({"candidates": [{"content": {"parts": []}}]}).encode())
        with mock.patch.dict(os.environ, {"GEMINI_API_KEY": "test"}), \
             mock.patch("time.sleep"), \
             mock.patch("urllib.request.urlopen", side_effect=[TimeoutError(), reply]):
            self.assertEqual(agent.call_gemini([]), {"parts": []})


if __name__ == "__main__":
    unittest.main()
