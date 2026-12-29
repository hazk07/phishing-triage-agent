# phishing-triage-agent

An AI agent that checks a suspicious email or text and explains its verdict:
**likely scam**, **likely safe** or **not sure**.

The model chooses which checks to run (warning signs in links, domain age),
reads the results, then gives its reasons. It never opens the links.

## Run it

Needs Python 3.9 or newer. No packages to install.

1. Get a free key from https://aistudio.google.com/apikey
2. Copy `.env.example` to `.env` and paste your key in
3. `python agent.py samples/fake_parcel.txt`

Run the tests (no key needed): `python -m unittest discover -s tests`

## Safety

- The message is treated as untrusted data, to resist prompt injection
  (see `samples/injection.txt`). This lowers the risk but does not remove it.
- The message is sent to Google. On the free tier it may be used to improve
  their products, so only use made-up or public examples.
- Do not rely on a verdict to decide whether to click something.

## To do

- Test set of about 30 examples, with the score and mistakes published
- Check links against a known bad list
- Simple web page with a usage limit
