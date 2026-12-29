import unittest

import agent
import checks


def call(name, **args):
    return {"role": "model", "parts": [{"functionCall": {"name": name, "args": args}}]}


class Tests(unittest.TestCase):
    def test_extract_links(self):
        text = "Go to http://a.example/x. Or (www.b.example) http://a.example/x"
        self.assertEqual(checks.extract_links(text), ["http://a.example/x", "www.b.example"])

    def test_ip_link_is_flagged(self):
        warnings = checks.inspect_link("http://192.0.2.10/login")["warnings"]
        self.assertIn("uses a raw IP address instead of a name", warnings)

    def test_broken_link_does_not_crash(self):
        self.assertTrue(checks.inspect_link("http://[bad")["warnings"])

    def test_agent_runs_a_tool_then_answers(self):
        replies = iter([call("inspect_link", url="http://192.0.2.10"),
                        call("give_verdict", verdict="likely scam", reasons=["IP link"])])
        result = agent.triage("hi", model=lambda c: next(replies), log=lambda m: None)
        self.assertEqual(result["verdict"], "likely scam")

    def test_agent_gives_up_safely(self):
        result = agent.triage("hi", model=lambda c: call("nonsense"), log=lambda m: None)
        self.assertEqual(result["verdict"], "not sure")


if __name__ == "__main__":
    unittest.main()
