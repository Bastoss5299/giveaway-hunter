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

KEYWORDS = [
    "giveaway", "concours", "à gagner", "a gagner", "tirage au sort",
    "trottinette", "scooter électrique", "scooter electrique", "dualtron",
    "teverun", "segway", "xiaomi", "vélo électrique", "velo electrique",
    "pc gamer", "gaming pc", "carte graphique", "geforce", "rtx",
    "ordinateur", "écran gaming", "ecran gaming", "iphone", "smartphone",
    "playstation", "ps5", "xbox", "nintendo switch", "téléviseur", "tv",
    "drone", "appareil photo", "console", "ordinateur portable"
]

# On ne retient un lot que si sa valeur en euros est explicitement indiquée.
VALUE_PATTERNS = [
    re.compile(r"(?:valeur|d'une valeur|valant|prix)\s*(?:de|:)?\s*(\d[\d\s.,]*)\s*€", re.I),
    re.compile(r"(\d[\d\s.,]*)\s*€", re.I),
    re.compile(r"€\s*(\d[\d\s.,]*)", re.I),
]

def parse_euro_value(text):
    for pattern in VALUE_PATTERNS:
        match = pattern.search(text)
        if match:
            raw = match.group(1).replace(" ", "").replace(",", ".")
            # Les séparateurs de milliers sont normalisés prudemment.
            if raw.count(".") > 1:
                raw = raw.replace(".", "")
            elif "." in raw and len(raw.rsplit(".", 1)[-1]) == 3:
                raw = raw.replace(".", "")
            try:
                return float(raw)
            except ValueError:
                pass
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
        line.strip() for line in FEEDS_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ] if FEEDS_FILE.exists() else []

    existing = load_existing()
    known_urls = {item.get("url") for item in existing}
    added = 0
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
                if not any(word in lower for word in KEYWORDS):
                    continue

                value = parse_euro_value(content)
                if value is None or value < MIN_VALUE_EUR:
                    continue

                url = entry.get("link", "").strip()
                if not url or url in known_urls:
                    continue

                published = entry.get("published", entry.get("updated", ""))
                existing.append({
                    "title": title or "Concours sans titre",
                    "url": url,
                    "source": source,
                    "published": published,
                    "estimated_value_eur": value,
                    "detected_at": datetime.now(timezone.utc).isoformat(),
                    "status": "À vérifier",
                })
                known_urls.add(url)
                added += 1
        except Exception as exc:
            errors += 1
            print(f"Flux ignoré ({type(exc).__name__})")

    existing.sort(key=lambda x: x.get("estimated_value_eur", 0), reverse=True)
    DATA_FILE.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{added} nouveau(x) concours >= {MIN_VALUE_EUR} € ; {errors} flux en erreur ; {len(existing)} au total.")

if __name__ == "__main__":
    main()
