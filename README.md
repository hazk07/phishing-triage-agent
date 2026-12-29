# phishing-triage-agent

An AI agent that checks a suspicious email or text and explains its verdict:
**likely scam**, **likely safe** or **not sure**.

The model chooses which checks to run (warning signs in links, domain age),
reads the results, then gives its reasons. It never opens the links.

## Run it

Needs Python 3.9 or newer. No packages to install.

1. Get a free key from https://aistudio.google.com/apikey
2. Copy `.env.example` to `.env` and paste your key in
3. `python app.py`, then open http://127.0.0.1:8000 and paste a message

Or check a text file: `python agent.py samples/fake_parcel.txt`

Run the tests (no key needed): `python -m unittest discover -s tests`

Score it on 30 made-up messages (needs your key): `python evaluate.py`

## Test results

Tested on 30 made-up messages (15 scams, 15 safe) using `gemini-3.1-flash-lite`.

- 27 of 30 correct
- All 15 scams were flagged
- 3 safe messages got "not sure": meeting notes, a reply to a job
  application and a monthly statement notice
- No safe message was called a scam

This is a small set of short, fairly clear examples written for this project,
so real messages are likely to be harder.

## Safety

- The message is treated as untrusted data, to resist prompt injection
  (see `samples/injection.txt`). This lowers the risk but does not remove it.
- The message is sent to Google. On the free tier it may be used to improve
  their products, so only use made-up or public examples.
- Do not rely on a verdict to decide whether to click something.

## To do

- Add harder test examples, such as scams with no links or urgency
- Check links against a known bad list
- Host a live demo with a usage limit
