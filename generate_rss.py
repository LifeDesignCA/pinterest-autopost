# -*- coding: utf-8 -*-
"""
Générateur quotidien de flux RSS 2.0 officiel pour Pinterest Auto-Publish (Livres Amazon KDP).
- Lit `books_pins_catalog.csv` (100 % livres KDP en ligne — zéro ancien produit Etsy !)
- Préserve les accents français UTF-8 propres
- Publie chaque jour 2 nouvelles épingles en rotation (fenêtre glissante des 14 derniers jours)
  avec `guid` et `pubDate` uniques par jour pour que Pinterest ingère automatiquement 2 épingles/jour !
"""

import csv
import html
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BASE_DIR / "books_pins_catalog.csv"
FEED_PATH = BASE_DIR / "feed.xml"
SITE_URL = "https://lifedesignca.github.io/pinterest-autopost/"
PINS_PER_DAY = 2
WINDOW_DAYS = 10  # Garde les 20 items les plus récents dans le flux RSS


def xml_escape(text: str) -> str:
    return html.escape((text or "").strip(), quote=True)


def main():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if not rows:
        raise RuntimeError("books_pins_catalog.csv is empty!")

    now_utc = datetime.now(timezone.utc)
    today = now_utc.date()
    epoch = datetime(2026, 12, 29, tzinfo=timezone.utc).date()

    items_xml = []
    # Génère les items du jour + les jours récents (du plus récent au plus ancien)
    for offset in range(WINDOW_DAYS):
        day_date = today - timedelta(days=offset)
        day_idx = max(0, (day_date - epoch).days)
        for slot in range(PINS_PER_DAY):
            row = rows[(day_idx * PINS_PER_DAY + slot) % len(rows)]
            pub_dt = datetime(
                day_date.year, day_date.month, day_date.day,
                13 + slot * 4, 0, 0, tzinfo=timezone.utc
            )
            pub_str = pub_dt.strftime("%a, %d %b %Y %H:%M:%S GMT")
            guid = f"kdp-{row['ID']}-{day_date.isoformat()}-s{slot + 1}"
            img_url = xml_escape(row["Media URL"])
            title = xml_escape(row["Title"][:100])
            link = xml_escape(row["Link"])
            desc = xml_escape(row["Description"][:500])
            board = xml_escape(row["Pinterest board"])

            items_xml.append(f"""  <item>
    <title>{title}</title>
    <link>{link}</link>
    <description>{desc}</description>
    <pubDate>{pub_str}</pubDate>
    <guid isPermaLink="false">{guid}</guid>
    <category>{board}</category>
    <enclosure url="{img_url}" type="image/jpeg" length="340000" />
    <media:content url="{img_url}" medium="image" type="image/jpeg" width="1000" height="1500" />
  </item>""")

    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">
<channel>
  <title>Éditions Lumière et Sérénité — Livres Ramadan Enfants &amp; Guides Pratiques</title>
  <link>{SITE_URL}</link>
  <description>Promotions quotidiennes automatiques des livres Amazon KDP (Ramadan 2027 Enfants &amp; Guides Pratiques).</description>
  <language>fr</language>
  <lastBuildDate>{now_utc.strftime("%a, %d %b %Y %H:%M:%S GMT")}</lastBuildDate>
{chr(10).join(items_xml)}
</channel>
</rss>
"""

    FEED_PATH.write_text(rss, encoding="utf-8")
    print(f"RSS feed updated cleanly: {len(items_xml)} items (today={today.isoformat()}, 2 fresh pins/day)")


if __name__ == "__main__":
    main()
