import argparse
import csv
import re
from collections import Counter
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW_CSV = DATA / "headlines_raw.csv"
SCORED_CSV = DATA / "headlines_scored.csv"
START = date(2026, 4, 1)
END = date(2026, 11, 27)
MIN_HEADLINES = 100
HEADLINES_PER_WEEK = 4
SOURCE = "HKSAR Government Press Releases"
FIELDS = ["headline", "published_date", "source", "url"]
SCORE_FIELDS = FIELDS + ["month_start", "sentiment_score", "sentiment_label"]
ARCHIVE = "https://www.info.gov.hk/gia/general/"
TOPIC = re.compile(
    r"\b(?:talents?|immigration|migration|population|visas?|labou?r|employment|"
    r"unemployment|workers?|recruitment|investment|investors?|financ\w*|fintech|"
    r"econom\w*|business\w*|market\w*|trade|industr\w*|innovation|start-?ups?)\b",
    re.IGNORECASE,
)


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.href = None
        self.parts = []

    def handle_starttag(self, tag, attributes):
        if tag == "a":
            self.href = dict(attributes).get("href")
            self.parts = []

    def handle_data(self, text):
        if self.href:
            self.parts.append(text)

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            self.links.append((self.href, " ".join(" ".join(self.parts).split())))
            self.href = None


def collect_day(session, day):
    archive_url = urljoin(ARCHIVE, f"{day:%Y%m/%d}.htm")
    article_path = re.compile(rf"/{day:%Y%m/%d}/P{day:%Y%m%d}\d+\.htm$")
    response = session.get(archive_url, timeout=20)
    if response.status_code == 404:
        return
    response.raise_for_status()
    page = LinkParser()
    page.feed(response.content.decode("utf-8-sig", errors="replace"))

    for href, headline in page.links:
        url = urljoin(archive_url, href).split("?", 1)[0].split("#", 1)[0]
        if article_path.search(url) and TOPIC.search(headline):
            yield {
                "headline": headline,
                "published_date": day.isoformat(),
                "source": SOURCE,
                "url": url,
            }


def collect_headlines():
    rows = []
    seen_urls = set()
    seen_headlines = set()
    counts = Counter()
    retry = Retry(total=2, backoff_factor=0.5, status_forcelist=[429, 500, 502, 503, 504])
    with requests.Session() as session:
        session.mount("https://", HTTPAdapter(max_retries=retry))
        day = START
        while day <= END:
            month_week = (day.year, day.month, min((day.day - 1) // 7, 3))
            if day.weekday() < 5 and counts[month_week] < HEADLINES_PER_WEEK:
                added_on_day = 0
                for row in collect_day(session, day):
                    key = row["headline"].casefold()
                    url = row["url"]
                    if url in seen_urls or key in seen_headlines:
                        continue
                    rows.append(row)
                    seen_urls.add(url)
                    seen_headlines.add(key)
                    counts[month_week] += 1
                    added_on_day += 1
                    if added_on_day == 2 or counts[month_week] == HEADLINES_PER_WEEK:
                        break
            day += timedelta(days=1)
    return rows


def classify(score):
    if score >= 0.05:
        return "Positive"
    if score <= -0.05:
        return "Negative"
    return "Neutral"


def write_csv(path, rows, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def validate(rows):
    seen_urls = set()
    seen_headlines = set()
    for row in rows:
        published = date.fromisoformat(row["published_date"])
        title = " ".join(row["headline"].split()).casefold()
        url = row["url"].strip()
        if not title or not row["source"].strip() or not url.startswith("https://"):
            raise ValueError(f"Incomplete headline record: {row!r}")
        if not START <= published <= END:
            raise ValueError(f"Publication date outside the project window: {published}")
        if url in seen_urls or title in seen_headlines:
            raise ValueError(f"Duplicate: {row['headline']}")
        seen_urls.add(url)
        seen_headlines.add(title)

    if len(rows) < MIN_HEADLINES:
        raise ValueError(f"Need at least {MIN_HEADLINES} unique headlines. Found {len(rows)}.")
    months = {row["published_date"][:7] for row in rows}
    expected_months = {f"2026-{month:02}" for month in range(4, 12)}
    if months != expected_months:
        raise ValueError(f"Missing months: {sorted(expected_months - months)}")


def score_headlines(rows):
    analyzer = SentimentIntensityAnalyzer()
    scored = []
    for row in rows:
        score = analyzer.polarity_scores(row["headline"])["compound"]
        scored.append({
            **row,
            "month_start": row["published_date"][:7] + "-01",
            "sentiment_score": score,
            "sentiment_label": classify(score),
        })
    return scored


def main():
    parser = argparse.ArgumentParser(description="Score Hong Kong government news headlines with VADER.")
    parser.add_argument("--collect", action="store_true", help="Collect headlines from the original archive first.")
    args = parser.parse_args()
    if args.collect:
        rows = collect_headlines()
        validate(rows)
        write_csv(RAW_CSV, rows, FIELDS)
    else:
        with RAW_CSV.open(encoding="utf-8-sig", newline="") as file:
            rows = list(csv.DictReader(file))
        validate(rows)

    scored = score_headlines(rows)
    write_csv(SCORED_CSV, scored, SCORE_FIELDS)
    print(f"Unique valid headlines: {len(scored)}")
    for month, count in sorted(Counter(row["month_start"][:7] for row in scored).items()):
        print(f"{month}: {count}")
    print(dict(Counter(row["sentiment_label"] for row in scored)))
    print("Power BI input: data/headlines_scored.csv")


if __name__ == "__main__":
    main()
