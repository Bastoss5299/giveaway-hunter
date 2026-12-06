
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import feedparser

ROOT = Path(__file__).resolve().parent
FEEDS_FILE = ROOT / "feeds.txt"
DATA_FILE = ROOT / "giveaways.json"

MIN_VALUE_EUR = 200

CONTEST_WORDS = [
    "concours", "giveaway", "à gagner", "a gagner",
    "tirage au sort", "remportez", "win"
]

PRIZE_WORDS = [
    "trottinette", "scooter électrique", "electric scooter",
    "dualtron", "teverun", "segway", "xiaomi",
    "vélo électrique", "velo electrique", "ebike",
    "pc gamer", "gaming pc", "carte graphique",
    "geforce", "rtx", "ordinateur gaming",
    "iphone", "smartphone", "samsung galaxy",
    "playstation", "ps5", "xbox", "nintendo switch",
    "drone", "appareil photo", "téléviseur",
    "tv 4k", "ordinateur portable", "laptop",
    "écran gaming", "ecran gaming", "macbook",
    "tablette", "ipad", "console", "carte cadeau"
]

VALUE_PATTERNS = [
    re.compile(
        r"(?:valeur|d'une valeur|valant|prix)\s*(?:de|:)?\s*(\d[\d\s.,]*)\s*€",
        re.I
    ),
    re.compile(r"(\d[\d\s.,]*)\s*€", re.I),
    re.compile(r"€\s*(\d[\d\s.,]*)", re.I),
]


def parse_euro_value(text):
    for pattern in VALUE_PATTERNS:
        match = pattern.search(text)
        if match:
            raw = match.group(1).replace(" ", "").replace(",", ".")
            if raw.count(".") > 1:
                raw = raw.replace(".", "")
            elif "." in raw and len(raw.rsplit(".", 1)[-1]) == 3:
                raw = raw.replace(".", "")
            try:
                return float(raw)
            except ValueError:
                continue
    return None


def load_existing():
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
    return []


def main():
    feed_urls = [
        line.strip()
        for line in FEEDS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ] if FEEDS_FILE.exists() else []

    existing = load_existing()
    known_urls = {item.get("url") for item in existing}

    added_confirmed = 0
    added_review = 0
    errors = 0

    for feed_url in feed_urls:
        try:
            parsed = feedparser.parse(feed_url)

            if parsed.bozo and not parsed.entries:
                errors += 1
                continue

            source = parsed.feed.get("title") or urlparse(feed_url).netloc

            for entry in parsed.entries:
                title = entry.get("title", "").strip()
                summary = entry.get("summary", "")
                content = f"{title} {summary}"
                lower = content.lower()

                is_contest = any(word in lower for word in CONTEST_WORDS)
                has_prize = any(word in lower for word in PRIZE_WORDS)

                if not is_contest or not has_prize:
                    continue

                url = entry.get("link", "").strip()
                if not url or url in known_urls:
                    continue

                value = parse_euro_value(content)

                if value is not None and value < MIN_VALUE_EUR:
                    continue

                if value is not None:
                    value_status = "Valeur affichée"
                    status = "À vérifier"
                    added_confirmed += 1
                else:
                    value_status = "Prix non indiqué"
                    status = "À estimer"
                    added_review += 1

                published = entry.get(
                    "published",
                    entry.get("updated", "")
                )

                existing.append({
                    "title": title or "Concours sans titre",
                    "url": url,
                    "source": source,
                    "published": published,
                    "estimated_value_eur": value,
                    "value_status": value_status,
                    "detected_at": datetime.now(timezone.utc).isoformat(),
                    "status": status
                })

                known_urls.add(url)

        except Exception as exc:
            errors += 1
            print(f"Flux ignoré ({type(exc).__name__})")

    existing.sort(
        key=lambda item: item.get("estimated_value_eur") or 0,
        reverse=True
    )

    DATA_FILE.write_text(
        json.dumps(existing, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print(f"Valeurs affichées >= 200 € : {added_confirmed}")
    print(f"Lots sans prix à vérifier : {added_review}")
    print(f"Flux en erreur : {errors}")
    print(f"Total dans le fichier : {len(existing)}")


if __name__ == "__main__":
    main()
