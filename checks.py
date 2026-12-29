"""Checks the agent can run. None of them ever opens a suspicious link."""
import ipaddress
import json
import re
import urllib.error
import urllib.request
from datetime import datetime, timezone
from urllib.parse import urlparse

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "ow.ly", "cutt.ly", "rb.gy"}


def extract_links(text):
    """Return the unique web links in a message, in order."""
    found = re.findall(r"(?:https?://|www\.)[^\s<>\"')\]]+", text, re.IGNORECASE)
    return list(dict.fromkeys(link.rstrip(".,;:!?") for link in found))


def host_of(link):
    if "://" not in link:
        link = "http://" + link
    try:
        return (urlparse(link).hostname or "").lower()
    except ValueError:
        return ""


def inspect_link(url):
    """Look for warning signs in the text of a link."""
    host = host_of(url)
    warnings = []
    if not host:
        return {"url": url, "warnings": ["link could not be read"]}
    try:
        ipaddress.ip_address(host)
        warnings.append("uses a raw IP address instead of a name")
    except ValueError:
        pass
    if url.lower().startswith("http://"):
        warnings.append("not encrypted (http)")
    if "@" in url.split("://")[-1].split("/")[0]:
        warnings.append("has an @ that hides the real destination")
    if host.startswith("xn--") or ".xn--" in host or not host.isascii():
        warnings.append("uses lookalike characters")
    if host in SHORTENERS:
        warnings.append("shortened link hides the destination")
    if host.count(".") >= 4:
        warnings.append("unusually many subdomains")
    return {"url": url, "host": host, "warnings": warnings}


def domain_age(domain):
    """Ask the public RDAP service when a domain was registered."""
    host = host_of(domain)
    if not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", host):
        return {"domain": domain, "error": "not a valid domain name"}
    parts = host.split(".")
    # Try the full name first, then drop subdomains (login.example.co.uk -> example.co.uk).
    for start in range(len(parts) - 1):
        name = ".".join(parts[start:])
        try:
            with urllib.request.urlopen(f"https://rdap.org/domain/{name}", timeout=10) as reply:
                data = json.load(reply)
        except urllib.error.HTTPError as error:
            if error.code == 404:
                continue
            return {"domain": name, "error": f"lookup failed (HTTP {error.code})"}
        except (OSError, ValueError):
            return {"domain": name, "error": "lookup failed"}
        for event in data.get("events", []):
            if event.get("eventAction") == "registration":
                try:
                    created = datetime.fromisoformat(event["eventDate"].replace("Z", "+00:00"))
                    days = (datetime.now(timezone.utc) - created).days
                except (KeyError, ValueError, TypeError):
                    break
                return {"domain": name, "age_days": days}
        return {"domain": name, "error": "no registration date published"}
    return {"domain": host, "error": "no record found (this does not prove it is fake)"}
