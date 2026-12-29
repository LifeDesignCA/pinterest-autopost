# Pinterest Autopost — Livres Amazon KDP (Ramadan Enfants 2027 & Guides Pratiques)

Flux RSS officiel **100 % automatique** propulsé par **GitHub Actions + GitHub Pages** pour publier chaque jour **2 nouvelles épingles Pinterest** vers nos livres Amazon KDP en ligne (remplace les anciennes promotions Etsy fermées).

- **Flux RSS en direct :** `https://lifedesignca.github.io/pinterest-autopost/feed.xml`
- **Catalogue CSV :** `books_pins_catalog.csv` (16 épingles uniques `1000 × 1500 px` hébergées dans `pins/`)
- **Import groupé Pinterest (CSV) :** `pinterest_bulk_upload_kdp.csv`
- **Planification GitHub Actions :** Tous les jours à `12:00 UTC` (`7h00` heure de Montréal), `generate_rss.py` met à jour `feed.xml` avec 2 nouvelles épingles datées du jour.
