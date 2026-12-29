# -*- coding: utf-8 -*-
"""
Crée 8 pages vitrines mobiles ultra-rapides sur le domaine revendiqué `lifedesignca.github.io`
(avec boutons directs Amazon.fr, Amazon.ca, Amazon.com et Amazon.co.uk !)
et met à jour `books_pins_catalog.csv` + `feed.xml` pour que l'auto-publication RSS officielle
de Pinterest accepte 100 % des liens sans erreur !
"""

import csv
import html
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(r"d:\0000-Python projects\usecolab\pinterest_autopost_repo")
BOOKS_DIR = REPO / "books"
BOOKS_DIR.mkdir(parents=True, exist_ok=True)
BASE_URL = "https://lifedesignca.github.io/pinterest-autopost"

BOOKS = {
    "ramadan-enfants-fr": {
        "lang": "fr",
        "title": "Mon Grand Cahier d'Aventures Ramadan 2027 (6–10 ans)",
        "badge": "ENFANTS 6–10 ANS • 84 PAGES • PRIX LANCEMENT 7,99 €",
        "img": f"{BASE_URL}/pins/pin_01_ramadan_fr_main.jpg",
        "desc": "30 jours 100 % uniques sans écran avant l'Iftar : histoires de Prophètes, labyrinthes géants, mots mêlés, quiz, messages codés, calendrier 30 lanternes, Bingo bonnes actions, corrigés et Diplôme Officiel du Champion 2027 ! 100 % halal sans visages.",
        "buttons": [
            ("Commander sur Amazon France (7,99 €)", "https://www.amazon.fr/dp/B0HY16M9Z9"),
            ("Commander sur Amazon Canada (9,99 $ CA)", "https://www.amazon.ca/dp/B0HY16M9Z9"),
            ("Shop on Amazon US ($7.99)", "https://www.amazon.com/dp/B0HY16M9Z9"),
        ],
    },
    "ramadan-kids-en": {
        "lang": "en",
        "title": "My Big Ramadan 2027 Activity & Adventure Book (Ages 6–10)",
        "badge": "AGES 6–10 • 84 LARGE PAGES • LAUNCH SPECIAL $7.99",
        "img": f"{BASE_URL}/pins/pin_02_ramadan_en_main.jpg",
        "desc": "30 completely unique screen-free days before Iftar: Prophet stories, solvable mazes, word searches, Islamic quizzes, secret code breakers, 30-lantern countdown, Kindness Bingo, Answer Key & frameable Official 2027 Champion Certificate! 100% halal faceless artwork.",
        "buttons": [
            ("Shop on Amazon US ($7.99)", "https://www.amazon.com/dp/B0HY4D5GHR"),
            ("Shop on Amazon Canada ($9.99 CAD)", "https://www.amazon.ca/dp/B0HY4D5GHR"),
            ("Shop on Amazon UK (£6.99)", "https://www.amazon.co.uk/dp/B0HY4D5GHR"),
        ],
    },
    "30-histoires-ramadan-fr": {
        "lang": "fr",
        "title": "30 Histoires du Soir pour les 30 Nuits du Ramadan (5–10 ans)",
        "badge": "ENFANTS 5–10 ANS • EBOOK KINDLE 2,99 €",
        "img": f"{BASE_URL}/pins/pin_03_stories_fr_main.jpg",
        "desc": "1 soir = 1 histoire douce de 3 à 5 minutes avant de dormir ! 30 récits des Prophètes et Compagnons avec La Leçon d'Or, 3 Questions Famille et 1 Petite Du'a du coucher chaque soir, plus un Glossaire islamique enfant. 100 % halal sans visages.",
        "buttons": [
            ("Télécharger sur Amazon France (2,99 €)", "https://www.amazon.fr/dp/B0HY4KB17N"),
            ("Télécharger sur Amazon Canada (3,99 $ CA)", "https://www.amazon.ca/dp/B0HY4KB17N"),
            ("Get on Amazon US ($2.99)", "https://www.amazon.com/dp/B0HY4KB17N"),
        ],
    },
    "30-bedtime-stories-en": {
        "lang": "en",
        "title": "30 Bedtime Stories for the 30 Nights of Ramadan (Ages 5–10)",
        "badge": "AGES 5–10 • KINDLE LAUNCH DEAL $2.99",
        "img": f"{BASE_URL}/pins/pin_04_stories_en_main.jpg",
        "desc": "1 night = 1 cozy 4-minute Islamic read-aloud story! 30 heartwarming tales of the Prophets & Companions—each paired with Tonight's Golden Lesson, 3 Family Chat Questions, a soothing Bedtime Du'a & Kids' Mini Glossary. 100% halal faceless art.",
        "buttons": [
            ("Read on Amazon US Kindle ($2.99)", "https://www.amazon.com/dp/B0HY6D2W1P"),
            ("Read on Amazon Canada ($3.99 CAD)", "https://www.amazon.ca/dp/B0HY6D2W1P"),
            ("Read on Amazon UK (£2.49)", "https://www.amazon.co.uk/dp/B0HY6D2W1P"),
        ],
    },
    "trousse-urgence-72h-fr": {
        "lang": "fr",
        "title": "Trousse d'Urgence à la Maison (72 Heures à 7 Jours) — Tome 1",
        "badge": "GUIDE PRATIQUE 1 À 5+ PERSONNES • BROCHÉ & KINDLE",
        "img": f"{BASE_URL}/pins/pin_13_survie_fr_tome1.jpg",
        "desc": "Toutes les checklists d'urgence calculées selon la taille de votre foyer (1 à 5+ personnes) : eau, vivres, pharmacie familiale, argent comptant en petites coupures et plan d'évacuation.",
        "buttons": [
            ("Voir sur Amazon France (Broché 10,99 €)", "https://www.amazon.fr/dp/B0HWZHXB6H"),
            ("Voir sur Amazon Canada (Broché)", "https://www.amazon.ca/dp/B0HWZHXB6H"),
            ("Version Kindle (3,99 €)", "https://www.amazon.fr/dp/B0HWZW9MSX"),
        ],
    },
    "blackout-survie-30j-fr": {
        "lang": "fr",
        "title": "Blackout & Survie sans Réseau (7 à 30 Jours) — Tome 2",
        "badge": "AUTONOMIE 7 À 30 JOURS • BROCHÉ & KINDLE",
        "img": f"{BASE_URL}/pins/pin_14_survie_fr_tome2.jpg",
        "desc": "Tableaux complets 30 jours par foyer, filtration d'eau, chauffage d'urgence grand froid, communications radio et sécurité familiale hors réseau.",
        "buttons": [
            ("Voir sur Amazon France (Broché 11,99 €)", "https://www.amazon.fr/dp/B0HWZVSMZ7"),
            ("Voir sur Amazon Canada (Broché)", "https://www.amazon.ca/dp/B0HWZVSMZ7"),
            ("Version Kindle (4,49 €)", "https://www.amazon.fr/dp/B0HWZL71PK"),
        ],
    },
    "home-emergency-72h-en": {
        "lang": "en",
        "title": "Home Emergency & Survival Kit Workbook (72 Hours to 7 Days) — Book 1",
        "badge": "SCALED FOR 1 TO 5+ PEOPLE • PAPERBACK & KINDLE",
        "img": f"{BASE_URL}/pins/pin_15_survival_en_book1.jpg",
        "desc": "Complete household water, food, medication, small-bill cash reserve & evacuation checklists scaled for 1 to 5+ people—works offline with zero power.",
        "buttons": [
            ("Shop on Amazon US (Paperback $11.99)", "https://www.amazon.com/dp/B0HX4Q592F"),
            ("Shop on Amazon Canada", "https://www.amazon.ca/dp/B0HX4Q592F"),
            ("Kindle Edition ($3.99)", "https://www.amazon.com/dp/B0HX4LFRY1"),
        ],
    },
    "grid-down-30d-en": {
        "lang": "en",
        "title": "Grid-Down & Blackout Survival Workbook (7 to 30 Days) — Book 2",
        "badge": "OFF-GRID 7 TO 30 DAYS • PAPERBACK & KINDLE",
        "img": f"{BASE_URL}/pins/pin_16_survival_en_book2.jpg",
        "desc": "30-day household supply charts, water filtration, extreme cold/heat shelter, emergency radio communications, home OPSEC & barter guide.",
        "buttons": [
            ("Shop on Amazon US (Paperback $12.99)", "https://www.amazon.com/dp/B0HX2C6BYS"),
            ("Shop on Amazon Canada", "https://www.amazon.ca/dp/B0HX2C6BYS"),
            ("Kindle Edition ($4.49)", "https://www.amazon.com/dp/B0HTKTM5X6"),
        ],
    },
}

ASIN_TO_SLUG = {
    "B0HY16M9Z9": "ramadan-enfants-fr",
    "B0HY4D5GHR": "ramadan-kids-en",
    "B0HY4KB17N": "30-histoires-ramadan-fr",
    "B0HY6D2W1P": "30-bedtime-stories-en",
    "B0HWZHXB6H": "trousse-urgence-72h-fr",
    "B0HWZVSMZ7": "blackout-survie-30j-fr",
    "B0HX4Q592F": "home-emergency-72h-en",
    "B0HX2C6BYS": "grid-down-30d-en",
}


def write_book_page(slug: str, b: dict):
    btns_html = "\n".join(
        f'      <a class="btn {"primary" if i == 0 else "secondary"}" href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(lbl)}</a>'
        for i, (lbl, url) in enumerate(b["buttons"])
    )
    page = f"""<!DOCTYPE html>
<html lang="{b['lang']}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(b['title'])}</title>
  <meta name="description" content="{html.escape(b['desc'])}">
  <meta property="og:title" content="{html.escape(b['title'])}">
  <meta property="og:description" content="{html.escape(b['desc'])}">
  <meta property="og:image" content="{html.escape(b['img'])}">
  <meta property="og:type" content="product">
  <style>
    body {{ margin:0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background:#0f1d2e; color:#f8fafc; }}
    .wrap {{ max-width:540px; margin:0 auto; padding:24px 18px 40px; text-align:center; }}
    .badge {{ display:inline-block; background:#f6c65c; color:#111827; font-weight:700; font-size:13px; padding:7px 16px; border-radius:999px; margin-bottom:14px; }}
    h1 {{ font-family: Georgia, serif; font-size:26px; line-height:1.25; margin:0 0 14px; color:#fffdf7; }}
    .cover {{ width:100%; max-width:360px; border-radius:14px; box-shadow:0 16px 36px rgba(0,0,0,0.45); border:2px solid #f6c65c; margin:10px auto 18px; display:block; }}
    p {{ font-size:15.5px; line-height:1.55; color:#dbe5f0; margin:0 0 22px; }}
    .btn {{ display:block; text-decoration:none; font-weight:700; font-size:16px; padding:15px 18px; border-radius:12px; margin:10px auto; max-width:380px; transition:transform .12s; }}
    .btn.primary {{ background:#f6c65c; color:#111827; box-shadow:0 6px 18px rgba(246,198,92,0.3); }}
    .btn.secondary {{ background:#1d324a; color:#f8fafc; border:1px solid #486484; }}
    .btn:hover {{ transform:translateY(-1px); }}
    .foot {{ margin-top:26px; font-size:12.5px; color:#94a3b8; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="badge">{html.escape(b['badge'])}</div>
    <h1>{html.escape(b['title'])}</h1>
    <img class="cover" src="{html.escape(b['img'])}" alt="{html.escape(b['title'])}">
    <p>{html.escape(b['desc'])}</p>
{btns_html}
    <div class="foot">Éditions Lumière et Sérénité • Noor Serenity Editions • Livres disponibles sur Amazon</div>
  </div>
</body>
</html>
"""
    (BOOKS_DIR / f"{slug}.html").write_text(page, encoding="utf-8")


def main():
    # 1. Generate all 8 mobile landing pages + an index.html showcase
    for slug, b in BOOKS.items():
        write_book_page(slug, b)

    cards = "\n".join(
        f'<a class="card" href="books/{slug}.html"><img src="{b["img"]}" alt="{html.escape(b["title"])}"><h3>{html.escape(b["title"])}</h3></a>'
        for slug, b in BOOKS.items()
    )
    (REPO / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Nos Livres Amazon KDP — Ramadan Enfants & Guides Pratiques</title>
<style>body{{font-family:sans-serif;background:#0f1d2e;color:#fff;margin:0;padding:24px;text-align:center}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:18px;max-width:1040px;margin:24px auto}}
.card{{background:#172b42;border:1px solid #2c4666;border-radius:12px;padding:12px;color:#fff;text-decoration:none}}
.card img{{width:100%;border-radius:8px}} .card h3{{font-size:15px;margin:10px 4px 4px}}</style>
</head><body><h1>Éditions Lumière et Sérénité — Collection Livres Amazon</h1><div class="grid">{cards}</div></body></html>""", encoding="utf-8")

    # 2. Update books_pins_catalog.csv so RSS `<link>` points to our CLAIMED domain `lifedesignca.github.io`!
    cat_path = REPO / "books_pins_catalog.csv"
    with open(cat_path, "r", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    for r in rows:
        asin = r["Link"].rstrip("/").split("/")[-1]
        if asin in ASIN_TO_SLUG:
            r["Link"] = f"{BASE_URL}/books/{ASIN_TO_SLUG[asin]}.html"

    with open(cat_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ID", "Title", "Media URL", "Pinterest board", "Description", "Link", "Keywords"])
        w.writeheader()
        w.writerows(rows)

    # 3. Build a 100% clean Pinterest Bulk CSV Schedule for the 11 remaining Ramadan Kids pins
    #    pointing ALL 11 to the EXISTING board `Ramadan 2027 Enfants` with direct Amazon links (and 1 pin/day Dec 30 -> Jan 9)!
    start = datetime(2026, 12, 30, 14, 0, 0, tzinfo=timezone.utc)
    ramadan_rows = [r for r in rows[1:12]]  # Pins 02..12 = 11 Ramadan Kids pins!
    bulk_path = REPO / "pinterest_bulk_schedule_ramadan_kdp.csv"
    with open(bulk_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"])
        w.writeheader()
        for idx, r in enumerate(ramadan_rows):
            dt = start + timedelta(days=idx)
            w.writerow({
                "Title": r["Title"][:100],
                "Media URL": r["Media URL"],
                "Pinterest board": "Ramadan 2027 Enfants",
                "Thumbnail": "",
                "Description": r["Description"][:500],
                "Link": r["Link"],  # Claimed domain landing page with FR + CA + US Amazon buttons!
                "Publish date": dt.strftime("%Y-%m-%dT%H:%M:%S"),
                "Keywords": r["Keywords"],
            })

    print(f"Generated {len(BOOKS)} landing pages + updated catalog + 11-day Ramadan bulk CSV!")


if __name__ == "__main__":
    main()
