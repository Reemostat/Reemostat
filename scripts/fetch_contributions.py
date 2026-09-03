"""Fetch public GitHub calendar HTML and reject incomplete/unknown responses.

No PAT or external dependencies. The Actions commit uses its automatic token.
"""
import argparse
import json
import re
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from common import ROOT, config


class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = []
        self.tooltips = {}
        self.active = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-date" in attrs and "data-level" in attrs:
            self.cells.append(attrs)
        if tag == "tool-tip" and attrs.get("for"):
            self.active = attrs["for"]
            self.tooltips[self.active] = ""

    def handle_data(self, data):
        if self.active is not None:
            self.tooltips[self.active] += data

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.active = None


def parse_calendar(html):
    parser = CalendarParser()
    parser.feed(html)
    days = {}
    for attrs in parser.cells:
        iso = date.fromisoformat(attrs["data-date"]).isoformat()
        raw = attrs.get("data-count")
        label = parser.tooltips.get(attrs.get("id"), "") or attrs.get("aria-label", "")
        if raw is not None:
            count = int(raw.replace(",", ""))
        else:
            match = re.search(r"\b(No|[\d,]+)\s+contributions?\b", label, re.I)
            if not match:
                raise ValueError(f"Missing exact contribution count for {iso}; keeping previous output.")
            count = 0 if match[1].lower() == "no" else int(match[1].replace(",", ""))
        level = int(attrs["data-level"])
        if count < 0 or level not in range(5):
            raise ValueError(f"Invalid contribution cell for {iso}")
        if iso in days:
            raise ValueError(f"Duplicate contribution date: {iso}")
        days[iso] = {"date": iso, "count": count, "level": level}
    if not days:
        raise ValueError("No calendar cells found; GitHub may have changed its HTML.")
    return [days[key] for key in sorted(days)]


def statistics(days, as_of):
    days = sorted(days, key=lambda d: d["date"])
    by_date = {d["date"]: d["count"] for d in days}
    longest = run = 0
    prev = None
    monthly = {}
    for d in days:
        day = date.fromisoformat(d["date"])
        run = run + 1 if d["count"] and prev == day - timedelta(days=1) else int(d["count"] > 0)
        longest = max(longest, run)
        prev = day
        monthly[d["date"][:7]] = monthly.get(d["date"][:7], 0) + d["count"]
    cursor = date.fromisoformat(as_of)
    if by_date.get(cursor.isoformat(), 0) == 0:
        cursor -= timedelta(days=1)
    current = 0
    while by_date.get(cursor.isoformat(), 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    best = max(days, key=lambda d: d["count"])
    return {"total": sum(d["count"] for d in days), "current_streak": current,
            "longest_streak": longest, "active_days": sum(d["count"] > 0 for d in days),
            "best_day": {"date": best["date"], "count": best["count"]}, "monthly": monthly}


def build_payload(html, username, today=None):
    today = today or datetime.now(timezone.utc).date()
    start = today - timedelta(days=364)
    days = [d for d in parse_calendar(html) if start.isoformat() <= d["date"] <= today.isoformat()]
    expected = {(start + timedelta(days=i)).isoformat() for i in range(365)}
    if {d["date"] for d in days} != expected:
        raise ValueError("Incomplete 365-day calendar. Refusing to replace the existing graph.")
    return {"username": username, "source": f"https://github.com/users/{username}/contributions",
            "as_of": today.isoformat(), "period_start": start.isoformat(),
            "days": days, "stats": statistics(days, today.isoformat())}


def fetch(username, today):
    if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", username):
        raise ValueError("Invalid GitHub username")
    start = today - timedelta(days=364)
    url = f"https://github.com/users/{username}/contributions?from={start}&to={today}"
    req = urllib.request.Request(url, headers={"User-Agent": "github-profile-art/1.0", "Accept-Language": "en-US,en;q=0.9"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.read().decode("utf-8")
        except (OSError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Use previously downloaded calendar HTML")
    args = parser.parse_args()
    username = config()["username"]
    today = datetime.now(timezone.utc).date()
    html = args.html.read_text() if args.html else fetch(username, today)
    result = build_payload(html, username, today)
    target = ROOT / "data/contributions.json"
    target.parent.mkdir(exist_ok=True)
    temp = target.with_suffix(".tmp")
    temp.write_text(json.dumps(result, indent=2) + "\n")
    temp.replace(target)
    print(f"Saved {len(result['days'])} days / {result['stats']['total']:,} contributions for {username}")


if __name__ == "__main__":
    main()
