"""Run the agent on every example and write the score to results.md."""
import json
import os
import sys
import time
from pathlib import Path

import agent

HERE = Path(__file__).parent


def main():
    agent.load_env()
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("Add GEMINI_API_KEY to a .env file (see .env.example).")
    examples = json.loads((HERE / "tests" / "examples.json").read_text(encoding="utf-8"))
    correct = unsure = errors = 0
    mistakes = []
    for number, example in enumerate(examples, 1):
        try:
            result = agent.triage(example["message"], log=lambda text: None)
        except (RuntimeError, OSError, KeyError, IndexError) as error:
            errors += 1
            print(f"{number}/{len(examples)} error: {error}")
            continue
        verdict = result["verdict"]
        print(f"{number}/{len(examples)} expected {example['expected']}, got {verdict}")
        if verdict == example["expected"]:
            correct += 1
        else:
            unsure += verdict == "not sure"
            mistakes.append(f"- Expected {example['expected']}, got {verdict}: {example['message']}")
        time.sleep(8)  # stay within free tier limits
    answered = len(examples) - errors
    report = ["# Test results", "",
              f"Model: {os.environ.get('GEMINI_MODEL', 'gemini-3.1-flash-lite')}", "",
              f"- Correct: {correct} of {answered}",
              f"- Not sure: {unsure}",
              f"- Wrong: {answered - correct - unsure}",
              f"- Errors (not scored): {errors}", "",
              "## Misses", ""] + (mistakes or ["None"])
    (HERE / "results.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"\nCorrect: {correct} of {answered}. Saved to results.md")


if __name__ == "__main__":
    main()
