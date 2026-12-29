# -*- coding: utf-8 -*-
"""
Génère 16 épingles Pinterest uniques (1000x1500 px) pour les 8 livres Amazon KDP EN LIGNE
et crée le catalogue CSV `books_pins_catalog.csv` + `pinterest_bulk_upload_kdp.csv`.
"""

import csv
from pathlib import Path
import pypdfium2 as pdfium
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1000, 1500
FD = Path(r"C:\Windows\Fonts")
PAGES_BASE = "https://lifedesignca.github.io/pinterest-autopost/pins"


def fnt(name: str, sz: int):
    return ImageFont.truetype(str(FD / name), sz)


def render_pdf_page(pdf_path: Path, page_idx: int, scale: float = 2.0) -> Image.Image:
    doc = pdfium.PdfDocument(str(pdf_path))
    idx = min(page_idx, len(doc) - 1)
    img = doc[idx].render(scale=scale).to_pil().convert("RGB")
    doc.close()
    return img


def extract_front_cover(cov_pdf: Path, trim_ratio: float = 8.5 / 11.0, full_h_in: float = 11.25) -> Image.Image:
    full = render_pdf_page(cov_pdf, 0, scale=2.2)
    fw, fh = full.size
    margin_b = int(fh * (0.125 / full_h_in))
    front_w = int((fh - 2 * margin_b) * trim_ratio)
    return full.crop((fw - margin_b - front_w, margin_b, fw - margin_b, fh - margin_b))


def paste_with_shadow(base: Image.Image, card: Image.Image, pos: tuple[int, int], border_col=(255, 255, 255), border_w=4, shadow_offset=(12, 16), blur=16, shadow_alpha=125):
    cw, ch = card.size
    framed = Image.new("RGBA", (cw + 2 * border_w, ch + 2 * border_w), border_col + (255,))
    framed.paste(card.convert("RGBA"), (border_w, border_w))
    fw, fh = framed.size
    pad = blur * 2 + 24
    sh = Image.new("RGBA", (fw + pad * 2, fh + pad * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rectangle([pad + shadow_offset[0], pad + shadow_offset[1], pad + shadow_offset[0] + fw, pad + shadow_offset[1] + fh], fill=(8, 14, 22, shadow_alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    x, y = pos
    base.alpha_composite(sh, (x - pad, y - pad))
    base.alpha_composite(framed, (x, y))


def draw_centered(draw: ImageDraw.Draw, y: int, text: str, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    draw.text(((W - (bbox[2] - bbox[0])) // 2, y), text, font=font, fill=fill)


def draw_pill(draw: ImageDraw.Draw, cy: int, text: str, font, bg, fg, outline=None, pad_x=34, pad_y=13):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pw, ph = tw + pad_x * 2, th + pad_y * 2
    x1, y1 = (W - pw) // 2, cy - ph // 2
    draw.rounded_rectangle([x1, y1, x1 + pw, y1 + ph], radius=ph // 2, fill=bg, outline=outline, width=3 if outline else 0)
    draw.text((x1 + pad_x, y1 + pad_y - bbox[1]), text, font=font, fill=fg)


def make_pin(out_path: Path, bg_top, bg_bot, accent, text_main, text_soft, top_pill, l1, l2, subtitle, cover_img, p1_img, p2_img, bullets, cta):
    img = Image.new("RGBA", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        r = int(bg_top[0] * (1 - t) + bg_bot[0] * t)
        g = int(bg_top[1] * (1 - t) + bg_bot[1] * t)
        b = int(bg_top[2] * (1 - t) + bg_bot[2] * t)
        for x in range(W):
            px[x, y] = (r, g, b, 255)

    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([28, 28, W - 28, H - 28], radius=28, outline=accent + (195,), width=3)
    draw_pill(draw, 94, top_pill, fnt("calibrib.ttf", 27), bg=accent, fg=(16, 22, 32), outline=(255, 253, 245))
    draw_centered(draw, 148, l1, fnt("georgiab.ttf", 52), text_main)
    draw_centered(draw, 212, l2, fnt("georgiab.ttf", 50), accent)
    draw_centered(draw, 284, subtitle, fnt("calibri.ttf", 29), text_soft)

    cov_h = 620
    cov_w = int(cov_h * (cover_img.width / cover_img.height))
    if cov_w > 460:
        cov_w = 460
        cov_h = int(cov_w * (cover_img.height / cover_img.width))
    cov_res = cover_img.resize((cov_w, cov_h), Image.Resampling.LANCZOS)

    pg_h = 302
    pg_w = int(pg_h * (p1_img.width / p1_img.height))
    p1_res = p1_img.resize((pg_w, pg_h), Image.Resampling.LANCZOS)
    p2_res = p2_img.resize((pg_w, pg_h), Image.Resampling.LANCZOS)

    gap_x = 32
    start_x = (W - (cov_w + gap_x + pg_w)) // 2
    cov_y = 360 + (620 - cov_h) // 2

    paste_with_shadow(img, p1_res, (start_x + cov_w + gap_x, 360), border_col=accent, border_w=4, shadow_offset=(8, 12), blur=12)
    paste_with_shadow(img, p2_res, (start_x + cov_w + gap_x, 360 + pg_h + 22), border_col=accent, border_w=4, shadow_offset=(8, 12), blur=12)
    paste_with_shadow(img, cov_res, (start_x, cov_y), border_col=(255, 253, 245), border_w=5, shadow_offset=(14, 18), blur=18, shadow_alpha=155)

    draw = ImageDraw.Draw(img)
    panel_bg = (max(0, bg_bot[0] - 8), max(0, bg_bot[1] - 8), max(0, bg_bot[2] - 8), 235)
    draw.rounded_rectangle([64, 1044, W - 64, 1308], radius=22, fill=panel_bg, outline=accent + (180,), width=2)
    by = 1072
    f_bul = fnt("calibrib.ttf", 28)
    for b_txt in bullets:
        cx_c, cy_c = 112, by + 16
        draw.ellipse([cx_c - 13, cy_c - 13, cx_c + 13, cy_c + 13], fill=accent)
        draw.line([(cx_c - 6, cy_c + 1), (cx_c - 1, cy_c + 6), (cx_c + 7, cy_c - 5)], fill=(16, 22, 32), width=4)
        draw.text((140, by), b_txt, font=f_bul, fill=text_main)
        by += 54

    draw_pill(draw, 1388, cta, fnt("calibrib.ttf", 32), bg=accent, fg=(16, 22, 32), outline=(255, 253, 245), pad_x=44, pad_y=18)
    img.convert("RGB").save(str(out_path), format="JPEG", quality=92)
    print(f"OK: {out_path.name}")


def main():
    base = Path(r"d:\0000-Python projects\usecolab")
    repo = base / "pinterest_autopost_repo"
    pins_dir = repo / "pins"
    pins_dir.mkdir(parents=True, exist_ok=True)

    d_act = base / "kdp_ramadan_enfants_2027"
    d_sto = base / "kdp_ramadan_30_histoires"
    d_sur = base / "kdp_trousse_urgence"

    # Load covers once
    cov_act_fr = extract_front_cover(d_act / "FR_Couverture_Cahier_Activites_Ramadan_2027_Enfants_6_10_ans_KDP_8.5x11_84p.pdf")
    cov_act_en = extract_front_cover(d_act / "EN_Cover_Kids_Ramadan_2027_Activity_Book_Ages_6_10_KDP_8.5x11_84p.pdf")
    cov_sto_fr = Image.open(d_sto / "FR_Couverture_Kindle_30_Histoires_du_Soir_Ramadan.jpg").convert("RGB")
    cov_sto_en = Image.open(d_sto / "EN_Cover_Kindle_30_Bedtime_Stories_Ramadan.jpg").convert("RGB")
    cov_sur_fr1 = extract_front_cover(d_sur / "Tome1_FR_Couverture_Survie_Apocalyptique_KDP_8.5x11_80p.pdf")
    cov_sur_fr2 = extract_front_cover(d_sur / "Tome2_FR_Couverture_Blackout_Hors_Reseau_KDP_8.5x11_80p.pdf")
    cov_sur_en1 = extract_front_cover(d_sur / "Book1_EN_Cover_Apocalypse_Survival_Kits_KDP_8.5x11_80p.pdf")
    cov_sur_en2 = extract_front_cover(d_sur / "Book2_EN_Cover_Grid_Down_Blackout_KDP_8.5x11_80p.pdf")

    pdf_act_fr = d_act / "FR_Cahier_Activites_Aventures_Ramadan_2027_Enfants_6_10_ans_KDP_8.5x11_84p.pdf"
    pdf_act_en = d_act / "EN_Kids_Ramadan_2027_Activity_Adventure_Book_Ages_6_10_KDP_8.5x11_84p.pdf"
    pdf_sto_fr = d_sto / "FR_30_Histoires_du_Soir_30_Nuits_du_Ramadan_5_10_ans_KDP_6x9_72p.pdf"
    pdf_sto_en = d_sto / "EN_30_Bedtime_Stories_30_Nights_of_Ramadan_Ages_5_10_KDP_6x9_72p.pdf"
    pdf_sur_fr1 = d_sur / "Tome1_FR_Survie_Apocalyptique_Trousse_Urgence_KDP_8.5x11_80p.pdf"
    pdf_sur_fr2 = d_sur / "Tome2_FR_Survie_Apocalyptique_Blackout_Hors_Reseau_KDP_8.5x11_80p.pdf"
    pdf_sur_en1 = d_sur / "Book1_EN_Apocalypse_Survival_Kits_Home_Emergency_KDP_8.5x11_80p.pdf"
    pdf_sur_en2 = d_sur / "Book2_EN_Apocalypse_Survival_Kits_Grid_Down_Blackout_KDP_8.5x11_80p.pdf"

    # 16 unique pins (priority order: Ramadan Kids FR/EN alternating first, then Survival!)
    specs = [
        # 1. Ramadan FR - Angle A (Main)
        dict(
            fn="pin_01_ramadan_fr_main.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.fr/dp/B0HY16M9Z9",
            seo_title="Cahier d'Activités Ramadan 2027 Enfant 6–10 ans : 30 Jours de Jeux & Histoires (7,99 €)",
            seo_desc="Activité calme et sans écran avant l'Iftar ! 84 pages grand format (6–10 ans) : 30 jours UNIQUES avec histoires de Prophètes, labyrinthes, mots mêlés, quiz, codes secrets, calendrier 30 lanternes, corrigés et Diplôme Officiel de l'Aïd. 100 % halal sans visages. Seulement 7,99 € sur Amazon ! #ramadan2027 #ramadanenfant #activiteramadan #cadeauramadan #mamanmusulmane",
            bg=((15, 49, 68), (9, 30, 44)), acc=(246, 198, 92), soft=(204, 232, 236),
            pill="ENFANTS 6–10 ANS  •  PRIX LANCEMENT 7,99 € / 9,99 $ CA",
            l1="ACTIVITÉ SANS ÉCRAN", l2="RAMADAN 2027 !", sub="30 jours d'histoires, jeux variés & bonnes actions",
            cov=cov_act_fr, p1=render_pdf_page(pdf_act_fr, 1), p2=render_pdf_page(pdf_act_fr, 7),
            bul=["30 jours UNIQUES : labyrinthes, mots mêlés & quiz", "Calendrier 30 Lanternes + Bingo 16 bonnes actions", "100 % halal sans visages + Corrigés & Diplôme !", "Grand format 84 pages — Idéal avant l'Iftar"],
            cta="VOIR SUR AMAZON  →  (BROCHÉ 7,99 €)",
        ),
        # 2. Ramadan EN - Angle A (Main)
        dict(
            fn="pin_02_ramadan_en_main.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.com/dp/B0HY4D5GHR",
            seo_title="Ramadan 2027 Activity Book for Kids Ages 6–10 | 30 Days of Mazes, Stories & Certificate ($7.99)",
            seo_desc="Screen-free pre-Iftar fun for ages 6–10! 84 large-format pages with 30 unique days of Prophet stories, solvable mazes, word searches, Islamic quizzes, secret codes, 30-lantern countdown, Answer Key & frameable Eid Champion Certificate. 100% halal faceless art. Launch deal: only $7.99 on Amazon! #ramadan2027 #ramadanforkids #ramadanactivitybook #muslimkids #eidgift",
            bg=((45, 36, 92), (24, 20, 56)), acc=(248, 202, 98), soft=(214, 224, 252),
            pill="AGES 6–10  •  LAUNCH SPECIAL $7.99 USD / $9.99 CAD",
            l1="SCREEN-FREE FUN", l2="FOR RAMADAN 2027!", sub="30 unique days of Prophet stories, puzzles & kindness",
            cov=cov_act_en, p1=render_pdf_page(pdf_act_en, 1), p2=render_pdf_page(pdf_act_en, 7),
            bul=["30 UNIQUE days: mazes, word searches & secret codes", "30-Lantern Countdown + 16-Square Kindness Bingo", "100% halal faceless art + Answer Key & Certificate!", "Large 8.5 x 11 in (84 pages) — Perfect Ramadan gift"],
            cta="SHOP ON AMAZON  →  (ONLY $7.99)",
        ),
        # 3. 30 Histoires FR - Angle A (Main)
        dict(
            fn="pin_03_stories_fr_main.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.fr/dp/B0HY4KB17N",
            seo_title="30 Histoires du Soir pour les 30 Nuits du Ramadan (5–10 ans) — Kindle 2,99 €",
            seo_desc="1 soir = 1 histoire douce de 3–5 min avant de dormir ! 30 récits des Prophètes (Nouh, Ibrahim, Youssouf, Moussa, Younous…) et Compagnons (Khadija, Bilal, Abou Bakr) avec La Leçon d'Or, 3 Questions Famille et 1 Petite Du'a chaque soir. 100 % halal sans visages — 2,99 € sur Amazon Kindle ! #ramadan2027 #histoiresdusoir #ramadanenfant #histoiresprophetes",
            bg=((26, 39, 72), (15, 22, 44)), acc=(250, 212, 118), soft=(212, 226, 248),
            pill="ENFANTS 5–10 ANS  •  EBOOK KINDLE 2,99 € / 3,99 $ CA",
            l1="30 HISTOIRES DU SOIR", l2="POUR LE RAMADAN", sub="1 soir = 1 récit doux de 3–5 min avant de dormir",
            cov=cov_sto_fr, p1=render_pdf_page(pdf_sto_fr, 7), p2=render_pdf_page(pdf_sto_fr, 8),
            bul=["30 récits des Prophètes, Compagnons & valeurs", "Chaque soir : La Leçon d'Or + 3 Questions Famille", "Petite Du'a du coucher + Glossaire islamique enfant", "100 % halal sans visages — À lire sur Kindle / tablette"],
            cta="TÉLÉCHARGER SUR AMAZON  →  (2,99 €)",
        ),
        # 4. 30 Bedtime Stories EN - Angle A (Main)
        dict(
            fn="pin_04_stories_en_main.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.com/dp/B0HY6D2W1P",
            seo_title="30 Bedtime Stories for the 30 Nights of Ramadan (Ages 5–10) | Cozy Read-Aloud ($2.99)",
            seo_desc="Build a heartwarming Ramadan bedtime ritual! One 4-minute authentic Islamic story every night: Prophet Nuh, Ibrahim, Yusuf, Musa, Yunus, Khadijah, Bilal, Abu Bakr & Eid joy—with Tonight's Golden Lesson, 3 Family Chat Questions & Bedtime Du'a. 100% halal faceless art. Only $2.99 on Kindle! #ramadan2027 #ramadanbedtimestories #muslimkidsbooks #islamicstories",
            bg=((22, 37, 78), (13, 21, 48)), acc=(250, 212, 118), soft=(212, 226, 248),
            pill="AGES 5–10  •  KINDLE LAUNCH DEAL $2.99 USD",
            l1="30 BEDTIME STORIES", l2="FOR RAMADAN NIGHTS", sub="1 night = 1 cozy 4-minute Islamic read-aloud story",
            cov=cov_sto_en, p1=render_pdf_page(pdf_sto_en, 7), p2=render_pdf_page(pdf_sto_en, 8),
            bul=["30 warm stories of Prophets, Companions & values", "Every night: Golden Lesson + 3 Family Chat Questions", "Soothing Bedtime Du'a + Kids' Mini Islamic Glossary", "100% halal faceless art — Read on Kindle or tablet!"],
            cta="READ ON AMAZON KINDLE  →  ($2.99)",
        ),
        # 5. Ramadan FR - Angle B (Games Inside!)
        dict(
            fn="pin_05_ramadan_fr_jeux.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.fr/dp/B0HY16M9Z9",
            seo_title="Mots Mêlés, Labyrinthes & Codes Secrets Ramadan 2027 — Cahier Enfant 6–10 ans",
            seo_desc="Zéro page répétitive ! Découvre l'intérieur de notre cahier d'activités Ramadan 2027 (6–10 ans) : 6 types de vrais jeux qui tournent chaque jour (labyrinthes, mots mêlés, quiz, messages codés, paires & dessins) + tous les corrigés à la fin ! 7,99 € sur Amazon. #jeuxramadan #ramadan2027 #activiteenfant #sansEcran #ramadanenfant",
            bg=((14, 58, 56), (9, 34, 34)), acc=(245, 204, 102), soft=(205, 238, 230),
            pill="APERÇU INTÉRIEUR  •  6 TYPES DE JEUX + CORRIGÉS",
            l1="MOTS MÊLÉS, QUIZ", l2="& CODES SECRETS !", sub="1 nouveau jeu différent chaque jour du Ramadan 2027",
            cov=cov_act_fr, p1=render_pdf_page(pdf_act_fr, 9), p2=render_pdf_page(pdf_act_fr, 13),  # p.10 Mots mêlés + p.14 Code secret
            bul=["5 Labyrinthes géants + 5 Mots mêlés vérifiés", "5 Quiz Islam + 5 Messages codés secrets A=1..Z=26", "5 Mots mélangés & Paires + 5 Ateliers Dessin", "CORRIGÉS COMPLETS inclus à la fin du livre !"],
            cta="DÉCOUVRIR SUR AMAZON  →  (7,99 €)",
        ),
        # 6. Ramadan EN - Angle B (Puzzles Inside!)
        dict(
            fn="pin_06_ramadan_en_puzzles.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.com/dp/B0HY4D5GHR",
            seo_title="Inside Look: Ramadan 2027 Word Searches, Secret Codes & Mazes for Kids (Ages 6–10)",
            seo_desc="Tired of repetitive Ramadan coloring books? Peek inside our 84-page workbook for ages 6–10: rotating solvable mazes, verified word searches, fun Islamic quizzes, A=1 secret code breakers, word scrambles & full Answer Key! Only $7.99 on Amazon. #ramadanpuzzles #ramadan2027 #muslimkids #ramadanworkbook #islamickids",
            bg=((34, 48, 88), (18, 26, 54)), acc=(248, 204, 96), soft=(212, 226, 250),
            pill="LOOK INSIDE  •  6 PUZZLE TYPES + FULL ANSWER KEY",
            l1="WORD SEARCHES,", l2="MAZES & CODES!", sub="A brand-new Islamic puzzle every single day of Ramadan",
            cov=cov_act_en, p1=render_pdf_page(pdf_act_en, 9), p2=render_pdf_page(pdf_act_en, 13),
            bul=["5 Giant Solvable Mazes + 5 Verified Word Searches", "5 Islamic Quizzes & Riddles + 5 Secret Code Breakers", "5 Word Scrambles & Matches + 5 Creative Art Studios", "Complete ANSWER KEY included in the back!"],
            cta="PEEK INSIDE ON AMAZON  →  ($7.99)",
        ),
        # 7. 30 Histoires FR - Angle B (Prophets!)
        dict(
            fn="pin_07_stories_fr_prophetes.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.fr/dp/B0HY4KB17N",
            seo_title="Histoires des Prophètes pour Enfants (5–10 ans) — 30 Nuits du Ramadan à 2,99 €",
            seo_desc="Faites découvrir à vos enfants les plus beaux récits des Prophètes (Adam, Nouh, Ibrahim, Youssouf, Moussa, Daoud, Soulayman, Younous, Muhammad paix sur lui) en 30 soirées douces et éducatives ! Seulement 2,99 € en Kindle sur Amazon. #histoiresdesprophetes #islam #educationislamique #ramadan2027 #enfantmusulman",
            bg=((38, 30, 68), (20, 16, 40)), acc=(246, 206, 108), soft=(224, 218, 246),
            pill="30 RÉCITS AUTHENTIQUES  •  KINDLE 2,99 €",
            l1="LES HISTOIRES DES", l2="PROPHÈTES EN FAMILLE", sub="De l'Arche de Nouh à la Grotte de Hira en 30 nuits",
            cov=cov_sto_fr, p1=render_pdf_page(pdf_sto_fr, 2), p2=render_pdf_page(pdf_sto_fr, 11),  # p.3 Sommaire + p.12 Nuit 03 Nouh
            bul=["30 histoires fidèles aux sources islamiques (5–10 ans)", "Sommaire des 30 Nuits pour suivre soir après soir", "3 Questions tendres chaque soir pour parler de la foi", "Se lit toute l'année sur Kindle, tablette ou téléphone"],
            cta="LIRE CE SOIR SUR AMAZON  →  (2,99 €)",
        ),
        # 8. 30 Bedtime Stories EN - Angle B (Prophets!)
        dict(
            fn="pin_08_stories_en_prophets.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.com/dp/B0HY6D2W1P",
            seo_title="30 Islamic Prophet Stories for Muslim Kids Ages 5–10 — Ramadan Bedtime Book ($2.99)",
            seo_desc="Share the timeless stories of Prophet Adam, Nuh, Ibrahim, Yusuf, Musa, Sulayman, Yunus, Bilal & Khadijah in 30 soothing bedtime chapters! Every story ends with a Golden Lesson, 3 Family Questions & Bedtime Du'a. Only $2.99 on Amazon Kindle! #prophetstories #muslimchildren #ramadan2027 #islamicbooksforkids",
            bg=((20, 48, 66), (11, 28, 42)), acc=(248, 210, 112), soft=(208, 232, 242),
            pill="30 AUTHENTIC STORIES  •  ONLY $2.99 ON KINDLE",
            l1="PROPHET STORIES", l2="FOR BEDTIME PEACE", sub="From Nuh's Ark to Cave Hira across 30 glowing nights",
            cov=cov_sto_en, p1=render_pdf_page(pdf_sto_en, 2), p2=render_pdf_page(pdf_sto_en, 11),
            bul=["30 faithful, heartwarming stories for ages 5 to 10", "Prophet Adam, Nuh, Ibrahim, Musa, Yusuf & Companions", "3 Family Chat Questions every night to spark bonding", "Enjoy during Ramadan and all year round on Kindle!"],
            cta="GET ON AMAZON KINDLE  →  ($2.99)",
        ),
        # 9. Ramadan FR - Angle C (Eid Gift + Certificate!)
        dict(
            fn="pin_09_ramadan_fr_cadeau.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.fr/dp/B0HY16M9Z9",
            seo_title="Idée Cadeau Ramadan 2027 Enfant : Cahier + Diplôme du Champion de l'Aïd (7,99 €)",
            seo_desc="Le cadeau avant-Ramadan que les enfants adorent ! Comprend un Bingo des 16 Bonnes Actions, une Tirelire Sadaqa, une Carte Aïd Moubarak à offrir et un vrai DIPLÔME OFFICIEL DU CHAMPION 2027 détachable à encadrer le matin de l'Aïd ! 7,99 € sur Amazon. #cadeauramadan #cadeauaid #ramadan2027 #enfant6ans #enfant8ans",
            bg=((28, 44, 68), (15, 24, 42)), acc=(248, 198, 92), soft=(214, 226, 244),
            pill="IDÉE CADEAU RAMADAN & AÏD  •  7,99 € SEULEMENT",
            l1="AVEC SON DIPLÔME", l2="DU CHAMPION 2027 !", sub="Bingo bonnes actions, Tirelire Sadaqa & Carte de l'Aïd",
            cov=cov_act_fr, p1=render_pdf_page(pdf_act_fr, 5), p2=render_pdf_page(pdf_act_fr, 82),  # p.6 Bingo + p.83 Diplôme!
            bul=["Diplôme Officiel détachable à encadrer le jour de l'Aïd", "Bingo des 16 bonnes actions + Tirelire Sadaqa (20 pièces)", "Carte de vœux Aïd Moubarak à colorier & offrir", "Livraison rapide Amazon — Idéal garçon & fille 6–10 ans"],
            cta="COMMANDER SUR AMAZON  →  (7,99 €)",
        ),
        # 10. Ramadan EN - Angle C (Eid Gift + Certificate!)
        dict(
            fn="pin_10_ramadan_en_gift.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.com/dp/B0HY4D5GHR",
            seo_title="Best Ramadan 2027 Gift for Kids 6–10 | Includes Official Champion Certificate ($7.99)",
            seo_desc="Make Ramadan unforgettable! Packed with a 16-Square Kindness Bingo, 20-Coin Sadaqah Jar, colorable Eid Mubarak Card, 30 daily adventures & a frameable OFFICIAL RAMADAN 2027 CHAMPION CERTIFICATE for Eid morning! Only $7.99 on Amazon! #ramadangift #eidgift #ramadan2027 #muslimkids #ramadancountdown",
            bg=((54, 34, 78), (28, 18, 46)), acc=(250, 206, 98), soft=(228, 218, 248),
            pill="RAMADAN GIFT FOR BOYS & GIRLS  •  ONLY $7.99",
            l1="OFFICIAL RAMADAN", l2="CHAMPION CERTIFICATE!", sub="Kindness Bingo, Sadaqah Coin Jar & Colorable Eid Card",
            cov=cov_act_en, p1=render_pdf_page(pdf_act_en, 5), p2=render_pdf_page(pdf_act_en, 82),
            bul=["Frameable Official 2027 Champion Certificate inside!", "16-Square Kindness Bingo + 20-Coin Sadaqah Jar", "Cut-and-color Eid Mubarak greeting card for parents", "Fast Amazon shipping — Great gift for ages 6 to 10!"],
            cta="ORDER ON AMAZON  →  (ONLY $7.99)",
        ),
        # 11. 30 Histoires FR - Angle C (Bedtime Du'as + Certificate)
        dict(
            fn="pin_11_stories_fr_duas.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.fr/dp/B0HY4KB17N",
            seo_title="Rituel du Coucher Islamique Enfant : 30 Histoires + Du'as & Glossaire (2,99 €)",
            seo_desc="Endormez vos enfants dans la sérénité ! 30 histoires du soir du Ramadan accompagnées des Du'as du coucher, d'un Petit Glossaire de 16 mots clés de l'Islam et d'un Certificat des 30 Nuits. Téléchargement instantané à 2,99 € sur Amazon Kindle ! #duacoucher #ramadan2027 #histoiresislam #parentsmusulmans",
            bg=((18, 46, 58), (11, 26, 36)), acc=(246, 208, 114), soft=(206, 232, 238),
            pill="LECTURE DOUCE AVANT DE DORMIR  •  2,99 €",
            l1="UN RITUEL DU SOIR", l2="APAISANT & HALAL", sub="Histoires, Du'as du coucher & Glossaire pour enfants",
            cov=cov_sto_fr, p1=render_pdf_page(pdf_sto_fr, 4), p2=render_pdf_page(pdf_sto_fr, 70),  # p.5 Du'as + p.71 Certificat
            bul=["4 étapes simples pour un coucher calme et serein", "Du'as du coucher & de Laylat al-Qadr expliquées", "Glossaire de 16 mots clés (Baraka, Sabr, Sadaqa...)", "Téléchargement immédiat sur Kindle, iPad & téléphone"],
            cta="TÉLÉCHARGER SUR AMAZON  →  (2,99 €)",
        ),
        # 12. 30 Bedtime Stories EN - Angle C (Bedtime Du'as + Certificate)
        dict(
            fn="pin_12_stories_en_duas.jpg",
            board="Ramadan 2027 Enfants",
            link="https://www.amazon.com/dp/B0HY6D2W1P",
            seo_title="Peaceful Islamic Bedtime Routine: 30 Ramadan Stories, Du'as & Glossary ($2.99)",
            seo_desc="Replace bedtime screen time with calm, meaningful Islamic storytelling! Includes 30 Ramadan bedtime stories, Bedtime & Laylat al-Qadr Du'as, a 16-word Kids' Islamic Glossary & 30-Night Certificate. Instant download for only $2.99 on Amazon Kindle! #islamicbedtime #ramadan2027 #muslimparenting #bedtimedua",
            bg=((30, 34, 70), (16, 18, 42)), acc=(250, 212, 116), soft=(218, 224, 248),
            pill="SCREEN-FREE BEDTIME ROUTINE  •  ONLY $2.99",
            l1="PEACEFUL RAMADAN", l2="BEDTIME RITUAL", sub="30 stories, Bedtime Du'as & 16-word Islamic Glossary",
            cov=cov_sto_en, p1=render_pdf_page(pdf_sto_en, 4), p2=render_pdf_page(pdf_sto_en, 70),
            bul=["4 gentle Sunnah steps for a calm bedtime routine", "Bedtime & Laylat al-Qadr Du'as with clear meanings", "16-word Kids' Glossary (Barakah, Sabr, Sadaqah...)", "Instant download for Kindle, iPad & phone — $2.99!"],
            cta="GET INSTANT ACCESS  →  ($2.99)",
        ),
        # 13. Survie FR Tome 1
        dict(
            fn="pin_13_survie_fr_tome1.jpg",
            board="Prévoyance & Trousse 72h",
            link="https://www.amazon.fr/dp/B0HWZHXB6H",
            seo_title="Trousse d'Urgence 72h à la Maison : Checklists Calculées de 1 à 5+ Personnes",
            seo_desc="Panne d'électricité, tempête ou coupure d'eau ? Ce cahier pratique grand format réunit toutes les quantités d'eau, nourriture, médicaments, argent liquide et papiers calculées exactement selon la taille de votre foyer (1 à 5+ personnes). Dispo sur Amazon (Broché & Kindle) ! #prevoyance #kit72h #trousseurgence #autonomie #organisationmaison",
            bg=((24, 38, 48), (13, 22, 30)), acc=(236, 168, 68), soft=(212, 224, 232),
            pill="GUIDE PRATIQUE 1 À 5+ PERSONNES  •  AMAZON",
            l1="TROUSSE D'URGENCE", l2="72 HEURES À 7 JOURS", sub="Eau, médicaments, vivres & argent liquide par foyer",
            cov=cov_sur_fr1, p1=render_pdf_page(pdf_sur_fr1, 4), p2=render_pdf_page(pdf_sur_fr1, 10),
            bul=["Quantités calculées pour 1, 2, 3, 4 ou 5+ personnes", "Checklists prêtes à cocher : eau, vivres & pharmacie", "Réserve d'argent en petites coupures & papiers clés", "Format papier fiable même sans électricité ni réseau !"],
            cta="VOIR SUR AMAZON  →  (TOME 1)",
        ),
        # 14. Survie FR Tome 2
        dict(
            fn="pin_14_survie_fr_tome2.jpg",
            board="Prévoyance & Trousse 72h",
            link="https://www.amazon.fr/dp/B0HWZVSMZ7",
            seo_title="Blackout & Survie sans Réseau (7 à 30 Jours) : Stocks, Filtration & Grand Froid",
            seo_desc="Comment tenir 7 à 30 jours sans électricité, sans eau courante ni internet ? Tableaux de stocks 30 jours par foyer, filtration d'eau, chauffage d'urgence grand froid, radio et sécurité familiale. Tome 2 disponible sur Amazon ! #blackout #autonomie #prevoyancefamiliale #survie #quebec #france",
            bg=((36, 30, 28), (20, 16, 15)), acc=(240, 162, 64), soft=(228, 220, 214),
            pill="TOME 2 — AUTONOMIE 7 À 30 JOURS  •  AMAZON",
            l1="BLACKOUT & SURVIE", l2="SANS RÉSEAU (30 J)", sub="Filtration d'eau, stocks 30 jours, grand froid & radio",
            cov=cov_sur_fr2, p1=render_pdf_page(pdf_sur_fr2, 4), p2=render_pdf_page(pdf_sur_fr2, 10),
            bul=["Tableaux complets 30 jours adaptés à votre foyer", "Filtration d'eau, conservation & cuisson sans courant", "Protocoles grand froid / canicule & communications radio", "Guide papier clair — Disponible en Broché & Kindle"],
            cta="VOIR SUR AMAZON  →  (TOME 2)",
        ),
        # 15. Survival EN Book 1
        dict(
            fn="pin_15_survival_en_book1.jpg",
            board="Emergency Preparedness",
            link="https://www.amazon.com/dp/B0HX4Q592F",
            seo_title="Home Emergency & Survival Kit Workbook (72h–7 Days) Scaled for 1 to 5+ People",
            seo_desc="Stop guessing how much water, food, medication & small-bill cash your household needs! This large-format 8.5x11 workbook scales every checklist for 1 to 5+ people—ideal for blackouts, storms & home preparedness. Available on Amazon (Paperback & Kindle)! #emergencykit #preparedness #72hourkit #familyprep #blackoutready",
            bg=((22, 40, 52), (12, 22, 32)), acc=(240, 172, 68), soft=(212, 226, 236),
            pill="SCALED FOR 1 TO 5+ PEOPLE  •  AMAZON",
            l1="HOME EMERGENCY", l2="72-HOUR KIT WORKBOOK", sub="Water, medications, food & cash checklists by household",
            cov=cov_sur_en1, p1=render_pdf_page(pdf_sur_en1, 4), p2=render_pdf_page(pdf_sur_en1, 10),
            bul=["Exact water & food charts scaled for 1–5+ people", "Home pharmacy inventory & expiration date tracker", "Small-bill cash reserve & vital documents checklists", "Offline paperback workbook — works with zero power!"],
            cta="SHOP ON AMAZON  →  (BOOK 1)",
        ),
        # 16. Survival EN Book 2
        dict(
            fn="pin_16_survival_en_book2.jpg",
            board="Emergency Preparedness",
            link="https://www.amazon.com/dp/B0HX2C6BYS",
            seo_title="Grid-Down & Blackout Survival Workbook (7–30 Days): Water, Cold & Radio Comms",
            seo_desc="Prepare calmly for extended 7-to-30-day power outages! Complete 30-day household supply charts, water purification, extreme cold/heat shelter, emergency radio comms & barter lists. Book 2 available on Amazon (Paperback & Kindle)! #griddown #blackoutprep #survivalworkbook #emergencyprep #homesteading",
            bg=((38, 30, 26), (20, 16, 14)), acc=(242, 166, 66), soft=(230, 220, 212),
            pill="BOOK 2 — 7 TO 30 DAYS OFF-GRID  •  AMAZON",
            l1="GRID-DOWN BLACKOUT", l2="30-DAY SURVIVAL BOOK", sub="Water filtration, 30-day charts, cold weather & radio",
            cov=cov_sur_en2, p1=render_pdf_page(pdf_sur_en2, 4), p2=render_pdf_page(pdf_sur_en2, 10),
            bul=["30-day food, water & power charts by household size", "Water purification, off-grid cooking & extreme weather", "Emergency radio frequencies, home OPSEC & barter", "Spacious 8.5 x 11 in — Available in Paperback & Kindle"],
            cta="SHOP ON AMAZON  →  (BOOK 2)",
        ),
    ]

    catalog_rows = []
    for i, s in enumerate(specs, start=1):
        out_img = pins_dir / s["fn"]
        make_pin(
            out_img, s["bg"][0], s["bg"][1], s["acc"], (255, 252, 244), s["soft"],
            s["pill"], s["l1"], s["l2"], s["sub"], s["cov"], s["p1"], s["p2"], s["bul"], s["cta"]
        )
        catalog_rows.append({
            "ID": f"KDP-{i:02d}",
            "Title": s["seo_title"],
            "Media URL": f"{PAGES_BASE}/{s['fn']}",
            "Pinterest board": s["board"],
            "Description": s["seo_desc"],
            "Link": s["link"],
            "Keywords": "ramadan 2027, livres enfants, amazon kdp" if i <= 12 else "emergency preparedness, trousse urgence, amazon kdp",
        })

    # 1) Catalogue utilisé par generate_rss.py (GitHub Actions quotidien!)
    cat_csv = repo / "books_pins_catalog.csv"
    with open(cat_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ID", "Title", "Media URL", "Pinterest board", "Description", "Link", "Keywords"])
        w.writeheader()
        w.writerows(catalog_rows)

    # 2) Fichier CSV officiel Pinterest Business Bulk Upload (prêt pour import 1-clic sur ca.pinterest.com !)
    bulk_csv = repo / "pinterest_bulk_upload_kdp.csv"
    with open(bulk_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Title", "Media URL", "Pinterest board", "Thumbnail", "Description", "Link", "Publish date", "Keywords"])
        w.writeheader()
        for row in catalog_rows:
            w.writerow({
                "Title": row["Title"][:100],
                "Media URL": row["Media URL"],
                "Pinterest board": row["Pinterest board"],
                "Thumbnail": "",
                "Description": row["Description"][:500],
                "Link": row["Link"],
                "Publish date": "",
                "Keywords": row["Keywords"],
            })

    print(f"Done! {len(catalog_rows)} KDP pins + CSVs saved in {repo}")


if __name__ == "__main__":
    main()
