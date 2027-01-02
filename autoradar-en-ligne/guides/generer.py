"""Génère les pages statiques du guide d'achat dans static/guide/ (HTML pur, lisible par Google et les IA).

    python guides/generer.py

Les adresses sont « propres » : /guide/, /guide/peugeot-208, /guide/voiture-jeune-permis
(le serveur ajoute .html tout seul). Le plan du site (sitemap.xml) les liste automatiquement.
"""
from __future__ import annotations

import html
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).parent))
from donnees import CLASSEMENTS, MAJ, MAJ_TEXTE, MODELES, MOTEURS, SUPP  # noqa: E402
from sources import ADAC, AGES, CLASSES, MOYENNES, SOURCES, TUV, UFC  # noqa: E402
from entete import ENTETE_CSS, entete  # noqa: E402
from moteurs import AVIS, MOTEUR, PIECES  # noqa: E402
from versions import VERSIONS  # noqa: E402

DOMAINE = "https://labonneoccaz.fr"
# Photos libres de droits (Wikimedia Commons), servies par le site : /guide/photo/<cle>.webp
PHOTOS = json.loads((Path(__file__).with_name("photos.json")).read_text(encoding="utf-8"))
SORTIE = Path(__file__).resolve().parent.parent / "static" / "guide"
PAR_SLUG = {m["slug"]: m for m in MODELES}
e = html.escape

# --------------------------------------------------------------------------- silhouettes (dessins originaux)
CARROSSERIES = {
    "citadine": ("M20 74 L20 60 Q20 54 26 52 L40 50 L66 28 Q70 25 76 25 L140 25 Q148 25 154 30 L180 50 L210 55 Q222 57 222 66 L222 74 Q222 80 216 80 L26 80 Q20 80 20 74 Z",
                 ["M48 48 L68 31 Q71 29 75 29 L104 29 L104 48 Z", "M110 29 L139 29 Q145 29 149 33 L168 48 L110 48 Z"], (62, 180), 15),
    "compacte": ("M14 74 L14 60 Q14 54 20 52 L38 49 L68 27 Q72 24 78 24 L150 24 Q158 24 164 29 L192 49 L224 54 Q236 56 236 66 L236 74 Q236 80 230 80 L20 80 Q14 80 14 74 Z",
                 ["M46 47 L70 30 Q73 28 78 28 L112 28 L112 47 Z", "M118 28 L150 28 Q155 28 159 32 L181 47 L118 47 Z"], (60, 194), 16),
    "suv": ("M14 76 L14 50 Q14 44 20 42 L36 40 L56 20 Q60 16 68 16 L158 16 Q166 16 172 22 L192 40 L222 46 Q234 48 234 58 L234 76 Q234 82 228 82 L20 82 Q14 82 14 76 Z",
            ["M42 39 L60 22 Q62 20 66 20 L110 20 L110 39 Z", "M116 20 L158 20 Q163 20 167 24 L184 39 L116 39 Z"], (60, 192), 18),
    "berline": ("M12 74 L12 62 Q12 56 18 55 L44 52 L74 30 Q78 27 84 27 L146 27 Q154 27 160 32 L184 50 L222 55 Q234 57 234 66 L234 74 Q234 80 228 80 L18 80 Q12 80 12 74 Z",
                ["M58 50 L77 32 Q80 30 84 30 L116 30 L116 50 Z", "M122 30 L146 30 Q151 30 155 34 L173 50 L122 50 Z"], (58, 192), 16),
}


def silhouette(carrosserie: str, couleur: str, uid: str, classe: str = "car") -> str:
    corps, vitres, roues, r = CARROSSERIES[carrosserie]
    rails = '<path d="M62 12 L160 12" stroke="rgba(255,255,255,.35)" stroke-width="3" stroke-linecap="round"/>' if carrosserie == "suv" else ""
    v = "".join(f'<path d="{p}" fill="url(#v{uid})"/>' for p in vitres)
    w = "".join(f'<circle cx="{x}" cy="{80 if carrosserie != "suv" else 82}" r="{r}" fill="#0b0b0e"/>'
                f'<circle cx="{x}" cy="{80 if carrosserie != "suv" else 82}" r="{r * .5:.0f}" fill="#3f3f46"/>'
                f'<circle cx="{x}" cy="{80 if carrosserie != "suv" else 82}" r="{r * .18:.0f}" fill="#a1a1aa"/>' for x in roues)
    return (f'<svg class="{classe}" viewBox="0 0 250 104" role="img" aria-hidden="true">'
            f'<defs><linearGradient id="c{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{couleur}"/>'
            f'<stop offset="1" stop-color="{couleur}" stop-opacity=".55"/></linearGradient>'
            f'<linearGradient id="v{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c2533"/><stop offset="1" stop-color="#0b0f16"/></linearGradient></defs>'
            f'<ellipse cx="125" cy="{94 if carrosserie == "suv" else 92}" rx="112" ry="6" fill="rgba(0,0,0,.45)"/>'
            f'{rails}<path d="{corps}" fill="url(#c{uid})"/>{v}'
            f'<path d="M24 64 L230 64" stroke="rgba(255,255,255,.18)" stroke-width="1.5"/>{w}</svg>')


TAILLES = {   # largeur d'affichage de chaque type d'image (le navigateur choisit le bon fichier, écrans Retina compris)
    "ph": "(max-width: 600px) 92vw, 300px", "ph-hero": "(max-width: 900px) 92vw, 540px", "ph-rang": "(max-width: 900px) 92vw, 230px",
    "ph-gen": "150px", "ph-ong": "72px", "ph-cred": "120px", "ph v0": "380px", "ph v1": "380px", "ph v2": "380px",
}


def srcset(cle: str) -> str:
    return f"/guide/photo/480/{cle}.webp 480w, /guide/photo/800/{cle}.webp 800w, /guide/photo/{cle}.webp 1280w"


def photo(cle: str, alt: str, classe: str = "ph", credit: bool = False, prioritaire: bool = False) -> str:
    """Photo d'une génération précise, avec crédit (licences Creative Commons : auteur + licence + lien)."""
    p = PHOTOS.get(cle)
    if not p:
        return ""
    charge = 'fetchpriority="high"' if prioritaire else 'loading="lazy"'
    leg = (f'<p class="credit">Photo : <a href="{e(p["page"])}" rel="noopener nofollow" target="_blank">{e(p["auteur"])}</a>, '
           f'<a href="{e(p["licence_url"])}" rel="noopener nofollow license" target="_blank">{e(p["licence"])}</a> · Wikimedia Commons</p>') if credit else ""
    return (f'<figure class="{classe}"><img src="/guide/photo/800/{cle}.webp" srcset="{srcset(cle)}" sizes="{TAILLES.get(classe, "100vw")}"'
            f' alt="{e(alt)}" width="1280" height="740" {charge} decoding="async"'
            f' title="Photo : {e(p["auteur"])} ({e(p["licence"])}, Wikimedia Commons)"></figure>{leg}')


# --------------------------------------------------------------------------- briques communes
def url_recherche(m: dict, prix_max=None, options=None) -> str:
    p = {"marque": m["marque_id"], "marque_label": m["marque"], "modele": m["modele_cle"], "modele_label": m["modele"]}
    if prix_max:
        p["prix_max"] = prix_max
    if options:
        p["options"] = ",".join(options)
    return "/?" + urlencode(p)


def fr(x) -> str:
    return f"{x:g}".replace(".", ",")


def verdict_ct(cle: str) -> tuple[str, str]:
    """(classe, texte) : place du modèle au contrôle technique allemand par rapport à la moyenne de son âge."""
    if cle in CLASSES:
        return "ok", "Parmi les meilleures"
    if cle not in TUV:
        return "na", "Pas de chiffre publié"
    ed, vals, _ = TUV[cle]
    rap = [a / b for a, b in zip(vals, MOYENNES[ed]) if a]
    q = sum(rap) / len(rap)
    return ("ok", "Mieux que la moyenne") if q < .95 else ("moy", "Dans la moyenne") if q <= 1.05 else ("ko", "Moins bien que la moyenne")


def pastille(cle: str) -> str:
    c, t = verdict_ct(cle)
    return f'<span class="ct {c}">Contrôle technique : {t[0].lower() + t[1:]}</span>'


def ct_repere(cle: str, ref) -> str:
    """« 10,7 % à 6-7 ans (moyenne 13,6 %) » : la tranche la plus parlante disponible."""
    if cle in CLASSES:
        t, src = CLASSES[cle]
        return f"{e(t[0])}<small>{e(t[1])}{ref(src)}</small>"
    if cle not in TUV:
        return "<small>pas de chiffre publié</small>"
    ed, vals, _ = TUV[cle]
    k = next((i for i in (2, 4, 1, 5, 0, 3) if vals[i]), 0)
    return f"{fr(vals[k])} % à {AGES[k]} ans <small>moyenne {fr(MOYENNES[ed][k])} %{ref(TUV[cle][2])}</small>"


class Refs:
    """Numérote les sources citées dans une page et produit la liste finale."""
    def __init__(self): self.l = []

    def __call__(self, *cles) -> str:
        out = []
        for c in cles:
            if c not in SOURCES:
                raise KeyError(f"source inconnue : {c}")
            if c not in self.l:
                self.l.append(c)
            n = self.l.index(c) + 1
            out.append(f'<a href="#source-{n}" aria-label="Source {n}">{n}</a>')
        return f'<sup class="ref">{" ".join(out)}</sup>' if out else ""

    def liste(self) -> str:
        li = "".join(f'<li id="source-{i}"><a href="{e(SOURCES[c][1])}" target="_blank" rel="noopener">{e(SOURCES[c][0])}</a></li>' for i, c in enumerate(self.l, 1))
        return f'<section class="bloc sources"><h2 class="h-sec">Sources</h2><ol>{li}</ol></section>' if li else ""


def recherche(**p) -> str:
    return "/?" + urlencode({k: v for k, v in p.items() if v})


UMAMI = ('<script defer src="https://cloud.umami.is/script.js" data-website-id="d5a85375-aefc-4f50-9d56-38882c7c00f2" '
         'data-domains="labonneoccaz.fr,www.labonneoccaz.fr"></script>')


def version_css() -> str:
    """Change avec le style : le navigateur ne garde pas une ancienne version."""
    return hashlib.md5((CSS + ENTETE_CSS).encode()).hexdigest()[:8]


def page(chemin: str, titre: str, description: str, corps: str, jsonld: list, image: str = "/icone-512.png") -> str:
    url = DOMAINE + chemin
    corps = re.sub(r"(?<=\d) (?=\d{3}(?!\d))|(?<=\d) (?=(?:€|%|km|ch|CV|ans)\b|[€%])", "\u00a0", corps)   # « 10 000 € » ne se coupe pas
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in jsonld)
    ENTETE = entete("guide")
    return f"""<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{e(titre)}</title>
  <meta name="description" content="{e(description)}" />
  <link rel="canonical" href="{url}" />
  <meta name="theme-color" content="#08080a" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="La Bonne Occaz" />
  <meta property="og:locale" content="fr_FR" />
  <meta property="og:title" content="{e(titre)}" />
  <meta property="og:description" content="{e(description)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:image" content="{DOMAINE}{image}" />
  <link rel="icon" href="/favicon.ico" sizes="48x48" />
  <link rel="icon" href="/favicon.svg" type="image/svg+xml" />
  <link rel="apple-touch-icon" href="/icone-180.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,300..900&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/guide/guide.css?v={version_css()}" />
  {UMAMI}
  {ld}
</head>
<body>
  <div class="halo" aria-hidden="true"></div>
  {ENTETE}
  <main>
{corps}
  </main>
  <footer class="pied">
    <div>
      <p class="brand-pied">La Bonne <b>Occaz</b></p>
      <p>Moteur de recherche de voitures d'occasion : Leboncoin, La Centrale, AutoScout24, L'argus, ParuVendu et d'autres sites en une seule recherche.</p>
    </div>
    <nav aria-label="Guides">
      <p class="titre-pied">Guides</p>
      {"".join(f'<a href="/guide/{c["slug"]}">{e(c["court"])}</a>' for c in CLASSEMENTS)}
      <a href="/guide/moteurs-a-eviter">Moteurs à éviter</a>
      <a href="/guide/acheter-voiture-occasion">Liste d'achat</a>
      <a href="/guide/">Toutes les fiches modèles</a>
      <a href="/guide/credits-photos">Crédits photos</a>
    </nav>
    <nav aria-label="Informations">
      <p class="titre-pied">Informations</p>
      <a href="/faq.html">Aide &amp; FAQ</a><a href="/mentions-legales.html">Mentions légales</a>
      <a href="/confidentialite.html">Confidentialité</a><a href="/conditions.html">Conditions d'utilisation</a>
    </nav>
  </footer>
</body>
</html>
"""


def fil(*etapes) -> tuple[str, dict]:
    """Fil d'Ariane visible + données structurées BreadcrumbList."""
    items = [("Accueil", "/")] + list(etapes)
    visible = " <span>/</span> ".join(f'<a href="{u}">{e(n)}</a>' if u else f'<span aria-current="page">{e(n)}</span>' for n, u in items)
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, **({"item": DOMAINE + u} if u else {})} for i, (n, u) in enumerate(items)]}
    return f'<nav class="fil" aria-label="Fil d\'Ariane">{visible}</nav>', ld


def article_ld(titre: str, description: str, chemin: str, cle_photo: str = None) -> dict:
    org = {"@type": "Organization", "name": "La Bonne Occaz", "url": DOMAINE + "/",
           "logo": {"@type": "ImageObject", "url": DOMAINE + "/icone-512.png"}}
    return {"@context": "https://schema.org", "@type": "Article", "headline": titre, "description": description,
            "inLanguage": "fr-FR", "datePublished": MAJ, "dateModified": MAJ, "mainEntityOfPage": DOMAINE + chemin,
            "image": DOMAINE + (f"/guide/photo/{cle_photo}.webp" if cle_photo else "/icone-512.png"), "author": org, "publisher": org}


def faq_ld(faq: list) -> dict:
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in faq]}


def carte_modele(m: dict, uid: str) -> str:
    n_ok, n_ko = compte(m["slug"])
    return f"""<a class="carte-mod" href="/guide/{m['slug']}" data-nom="{e(m['marque'])} {e(m['modele'])}" style="--c:{m['couleur']}">
        <div class="carte-vis">{photo(m['photo'], f"{m['marque']} {m['modele']} d'occasion") or silhouette(m['carrosserie'], m['couleur'], uid)}</div>
        <div class="carte-txt"><p class="cat">{e(m['categorie'])}</p><h3>{e(m['marque'])} {e(m['modele'])}</h3>
        <p class="ligne bilan">{f'<span class="ct ok">{n_ok} à choisir</span>' if n_ok else ''}{f'<span class="ct ko">{n_ko} à éviter</span>' if n_ko else '<span class="ct ok">aucune à écarter</span>'}</p></div></a>"""


ICONES = {
    "voiture-jeune-permis": '<path d="M4 18h16M6 18V9l6-4 6 4v9"/><path d="M10 18v-5h4v5"/>',
    "voiture-occasion-moins-10000-euros": '<circle cx="12" cy="12" r="8"/><path d="M15 9.5a3.5 3.5 0 1 0 0 5M8 11h5M8 13h5"/>',
    "voiture-occasion-moins-20000-euros": '<path d="M5 16l1.5-5A2 2 0 0 1 8.4 9.5h7.2a2 2 0 0 1 1.9 1.5L19 16"/><path d="M4 16h16v3H4zM7 19v1.5M17 19v1.5"/>',
    "voiture-occasion-moins-30000-euros": '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.5 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/>',
    "voitures-occasion-les-plus-fiables": '<path d="M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
}


def carte_classement(c: dict) -> str:
    return f"""<a class="carte-cl" href="/guide/{c['slug']}" style="--c:{c['couleur']}">
        <span class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICONES[c['slug']]}</svg></span>
        <span class="cl-txt"><b>{e(c['court'])}</b><small>{len(c['liste'])} modèles sélectionnés</small></span>
        <svg class="fl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>"""


# --------------------------------------------------------------------------- fiabilité, version par version
ENERGIES = {"E": "Essence", "D": "Diesel", "H": "Hybride", "L": "Électrique", "B": "Boîte"}
RANG = {"ok": 0, "na": 1, "moy": 2, "ko": 3}
PICTO = {"ok": '<path d="m5 12.5 4.5 4.5L19 7.5"/>', "moy": '<path d="M12 6.5v7M12 17.3v.2"/>', "ko": '<path d="m7 7 10 10M17 7 7 17"/>', "na": '<path d="M6 12h12"/>'}
TITRES_AUSSI = ("Batterie 12 V", "Yaris 3 de février", "Châssis", "Suspension", "Vol", "Rappels", "Forts kilométrages", "Golf 8 des premiers", "Bras de suspension", "Infiltrations")


def picto(avis: str) -> str:
    return f'<span class="pic {avis}" aria-hidden="true"><svg viewBox="0 0 24 24">{PICTO[avis]}</svg></span>'


def annees(de: int, a) -> str:
    return f"depuis {de}" if a is None else str(de) if de == a else f"{de}-{a}"


AVIS_SEULS = {"fiches-auto.fr", "forum-mercedes.com"}  # sites nourris par des avis de propriétaires
OFFICIELS = ("stellantis", "quechoisir", "adac.de", "tuvsud", "toyota", "tesla", "kia.com")  # constructeurs, associations, contrôle technique
PREUVES = {2: ("solide", "Preuve solide", "recoupée par plusieurs sources ou par le constructeur"),
           1: ("simple", "Une seule source", "un seul média automobile"),
           0: ("faible", "Avis de propriétaires", "pas encore confirmé par la presse")}


def editeur(cle: str) -> str:
    return re.sub(r"^(www|media|de)\.", "", SOURCES[cle][1].split("/")[2])


def niveau(src: list) -> int:
    """Solidité des sources d'une ligne : 2 recoupé, 1 un seul média, 0 avis de propriétaires seulement."""
    ed = {editeur(k) for k in src}
    if any(o in x for x in ed for o in OFFICIELS):
        return 2
    presse = ed - AVIS_SEULS
    return 2 if presse and len(ed) > 1 else 1 if presse else 0


def controle() -> None:
    """Refuse de générer si un avis tranché n'est pas assez sourcé."""
    for slug, gens in VERSIONS.items():
        for gen in gens:
            assert gen["dates"], (slug, gen["nom"], "dates non sourcées")
            for x in lignes_triees(gen):
                ou = f"{slug} / {gen['nom']} / {x['nom']}"
                assert x["avis"] != "ko" or len({editeur(k) for k in x["src"]}) >= 2, f"« à éviter » avec une seule source : {ou}"
                assert not x.get("top") or (x["avis"] == "ok" and niveau(x["src"]) == 2), f"« à viser » mal recoupé : {ou}"
                assert x["a"] is None or x["a"] >= x["de"], f"années inversées : {ou}"


def lignes_triees(gen: dict) -> list:
    """Versions à viser d'abord, puis par avis. Chaque ligne reçoit son avis, sa phrase, ses points et ses sources."""
    out = []
    for x in gen["lignes"]:
        m = MOTEUR[x["cle"]]
        out.append({**x, "avis": x.get("avis") or m["avis"], "dit": x.get("dit") or m["dit"], "points": x.get("points") or m["points"],
                    "src": x.get("src") or m["src"], "preuve": x.get("preuve") or m.get("preuve"), "outil": m.get("outil")})
    return sorted(out, key=lambda x: (x["energie"] == "B", not x.get("top"), RANG[x["avis"]]))


def compte(slug: str) -> tuple[int, int]:
    """(versions conseillées, versions à éviter sauf preuve), boîtes non comprises."""
    l = [x for gen in VERSIONS[slug] for x in lignes_triees(gen) if x["energie"] != "B"]
    return sum(x["avis"] == "ok" for x in l), sum(x["avis"] == "ko" for x in l)


def ligne_version(x: dict, ref: Refs) -> str:
    pts = "".join(f"<li><b>{e(PIECES[k][0])}</b><p>{e(t)}</p><p class='quoi'>{e(PIECES[k][1])}</p><p class='test'><span>À regarder</span> {e(PIECES[k][2])}</p></li>"
                  for k, t in x["points"])
    preuve = f'<p class="preuve"><b>Ce qui change tout :</b> {e(x["preuve"][0].lower() + x["preuve"][1:])}</p>' if x["avis"] == "ko" else ""
    outil = f'<a href="/guide/moteurs-a-eviter#{x["outil"]}">Vérifier avec la date et le kilométrage</a>' if x["outil"] else ""
    ch = f' <em>{e(x["ch"])}</em>' if x["ch"] else ""
    n = niveau(x["src"])
    viser = '<span class="viser">À viser</span>' if x.get("top") else ""
    return f"""<details class="ver {x['avis']}" data-e="{x['energie']}" data-de="{x['de']}" data-a="{x['a'] or 2099}">
            <summary>{picto(x['avis'])}<span class="v-txt"><span class="v-nom">{e(x['nom'])}{ch}{viser}</span>
              <span class="v-meta">{ENERGIES[x['energie']]} · {annees(x['de'], x['a'])} · <b>{AVIS[x['avis']]}</b></span><span class="v-dit">{e(x['dit'])}</span></span>
              <svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg></summary>
            <div class="v-corps">{preuve}<ul class="pts">{pts}</ul><p class="v-src">{outil}<span class="niv {PREUVES[n][0]}"><b>{PREUVES[n][1]}</b>, {PREUVES[n][2]}{ref(*x['src'])}</span></p></div></details>"""


def choix_version(m: dict, ref: Refs) -> str:
    gens = VERSIONS[m["slug"]]
    nom = f"{m['marque']} {m['modele']}"
    onglets = "".join(
        f'<button type="button" class="ong" data-g="{i}" aria-pressed="{"true" if i == 0 else "false"}">'
        + (photo(gen["photo"], "", "ph-ong") if gen["photo"] else '<span class="ph-ong vide"></span>')
        + f'<span><b>{e(gen["nom"])}</b><small>{annees(gen["de"], gen["a"])}</small></span></button>' for i, gen in enumerate(gens))
    blocs = ""
    for i, gen in enumerate(gens):
        l = lignes_triees(gen)
        viser = [x for x in l if x.get("top")] or [x for x in l if x["avis"] == "ok" and x["energie"] != "B"][:2]
        fuir = [x for x in l if x["avis"] == "ko"]
        prudence = sorted((x for x in l if x["avis"] == "moy"), key=lambda x: x["energie"] != "B")[:3]
        def puces(t, vide):
            return "".join(f"<li>{e(x['nom'])}{' ' + e(x['ch']) if x['ch'] else ''}</li>" for x in t) or f"<li class='vide'>{vide}</li>"
        moteurs = "".join(ligne_version(x, ref) for x in l if x["energie"] != "B")
        boites = "".join(ligne_version(x, ref) for x in l if x["energie"] == "B")
        ens = [k for k in ENERGIES if k != "B" and any(x["energie"] == k for x in l)]
        fin = gen["a"] or int(MAJ[:4])
        filtres = ""
        if len(l) > 3:
            filtres = (f'<div class="filtres"><div class="chips" role="group" aria-label="Carburant"><button type="button" aria-pressed="true" data-f="">Tous</button>'
                       + "".join(f'<button type="button" aria-pressed="false" data-f="{k}">{ENERGIES[k]}</button>' for k in ens)
                       + f'</div><label>Année de la voiture<select><option value="">Toutes</option>{"".join(f"<option>{a}</option>" for a in range(fin, gen["de"] - 1, -1))}</select></label></div>')
        blocs += f"""<section class="gen" data-g="{i}"><h3 class="gen-t">{e(gen['nom'])} <small>{annees(gen['de'], gen['a'])}</small></h3>
          <div class="duo"><div class="ok">{picto('ok')}<div><b>{"À viser" if any(x.get("top") for x in l) else "Les moins risquées"}</b><ul>{puces(viser, "Aucune version ne se détache nettement : lisez la liste.")}</ul></div></div>
            {f'<div class="ko">{picto("ko")}<div><b>À éviter, sauf preuve</b><ul>{puces(fuir, "")}</ul></div></div>' if fuir else f'<div class="moy">{picto("moy")}<div><b>Rien à écarter d&#39;office, mais à vérifier de près</b><ul>{puces(prudence, "Entretien et rappels.")}</ul></div></div>'}</div>
          {filtres}<p class="aide">Touchez une ligne pour savoir quoi regarder sur la voiture.</p>
          <div class="vers">{moteurs}<p class="rien" hidden>Aucune version ne correspond. Changez l'année ou le carburant.</p></div>
          {f'<h4>Boîte automatique</h4><div class="vers boites">{boites}</div>' if boites else ''}
          <p class="leg">Années et puissances relues moteur par moteur{ref(*gen["dates"])}. Les versions très rares ne sont pas listées.</p></section>"""
    return f"""<section class="choix" id="versions">
      <h2 class="h-sec">Quelle {e(nom)} choisir ?</h2>
      {f'<div class="onglets" role="group" aria-label="Génération">{onglets}</div>' if len(gens) > 1 else ''}
      {blocs}
      <p class="leg">Nos avis : <b class="ok">bon choix</b>, conseillé par une source ou sans défaut grave et répandu trouvé ; <b class="moy">à vérifier</b>, défaut connu mais contrôlable ;
      <b class="ko">à éviter, sauf preuve</b>, casse connue ou version déconseillée ; <b class="na">peu de recul</b>, trop peu d'avis publiés. Ils résument des sources publiques et ne jugent pas une voiture précise.
      Une version n'est « à éviter » que si deux sources distinctes la mettent en cause. Le niveau de preuve est écrit dans chaque ligne.</p>
    </section>"""


JS_CHOIX = """<script>(function(){var S=document.getElementById("versions");if(!S)return;S.classList.add("js");
      var G=[].slice.call(S.querySelectorAll(".gen")),O=[].slice.call(S.querySelectorAll(".ong"));
      function montre(i){G.forEach(function(g){g.hidden=g.dataset.g!==String(i)});O.forEach(function(o){o.setAttribute("aria-pressed",String(o.dataset.g===String(i)))})}
      O.forEach(function(o){o.addEventListener("click",function(){montre(o.dataset.g)})});
      G.forEach(function(g){var en="",an="",V=[].slice.call(g.querySelectorAll(".ver")),B=[].slice.call(g.querySelectorAll(".chips button")),s=g.querySelector("select"),r=g.querySelector(".rien");
        function filtre(){var n=0;V.forEach(function(v){var b=v.dataset.e==="B",ok=(b||!en||v.dataset.e===en)&&(!an||(+v.dataset.de<=+an&&+v.dataset.a>=+an));v.hidden=!ok;if(ok&&!b)n++});r.hidden=n>0}
        B.forEach(function(b){b.addEventListener("click",function(){en=b.dataset.f;B.forEach(function(x){x.setAttribute("aria-pressed",String(x===b))});filtre()})});
        if(s)s.addEventListener("change",function(){an=s.value;filtre()})});
      S.addEventListener("toggle",function(ev){if(ev.target.open&&window.umami)try{umami.track("version-ouverte",{version:document.title.split(" : ")[0]+" "+ev.target.querySelector(".v-nom").firstChild.textContent.trim()})}catch(_){}},true);
      montre(G.length>1&&/^#g\\d$/.test(location.hash)?location.hash.slice(2):0)})();</script>"""


# --------------------------------------------------------------------------- pages
def tableau_ct(cle: str, ref: Refs) -> str:
    if cle not in TUV:
        return ""
    ed, vals, src = TUV[cle]
    lignes = "".join(f"<tr><th scope='row'>{AGES[i]} ans</th><td class='{'bon' if v < MOYENNES[ed][i] else 'mauvais'}'>{fr(v)} %</td><td>{fr(MOYENNES[ed][i])} %</td></tr>"
                     for i, v in enumerate(vals) if v)
    return (f'<div class="tab"><table><thead><tr><th>Âge</th><th>Ce modèle</th><th>Moyenne</th></tr></thead><tbody>{lignes}</tbody></table></div>'
            f'<p class="leg">Voitures refusées au contrôle technique allemand pour défaut important, TÜV-Report {ed[:4]}{ref(src)}. '
            f'Plus le chiffre est bas, mieux c\'est.</p>')


def page_modele(m: dict) -> str:
    nom = f"{m['marque']} {m['modele']}"
    slug = m["slug"]
    chemin = f"/guide/{slug}"
    ref = Refs()
    titre = f"{nom} : quel moteur choisir, lequel éviter ?"
    desc = f"{nom} d'occasion : les moteurs et années fiables, ceux à éviter, et quoi regarder sur la voiture (turbo, EGR, FAP, chaîne, boîte). Gratuit et sourcé."
    fil_html, fil_ld = fil(("Guide d'achat", "/guide/"), (nom, None))

    versions = choix_version(m, ref)
    aussi_l = m.get("aussi") or [x for x in m["surveiller"] if x[0].startswith(TITRES_AUSSI)]
    aussi = "".join(f'<li><svg viewBox="0 0 24 24"><path d="M12 8v5M12 16.5v.5"/><path d="M10.3 3.9 2.6 17.5A2 2 0 0 0 4.3 20.5h15.4a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/></svg><div><b>{e(t)}</b><p>{e(x)}{ref(*c)}</p></div></li>' for t, x, c in aussi_l)
    chk = "".join(f'<li>{e(v)}</li>' for v in m["verifier"])
    opts = "".join(f'<a class="puce" href="{e(url_recherche(m, options=[o]))}">{e(nom)} avec {e(o)}</a>' for o in m["options"])
    ct = tableau_ct(slug, ref)
    pannes = ""
    if slug in ADAC:
        a21, a20 = ADAC[slug]
        pannes = (f'<p><b>Pannes :</b> l\'automobile-club allemand (ADAC) relève {fr(a21)} dépannages pour 1 000 voitures de 2021 et {fr(a20)} pour celles de 2020{ref("adac25")}'
                  + (" (Clio et Captur comptées ensemble)" if slug in ("renault-clio", "renault-captur") else "") + ".</p>")
    marque = f'<p><b>Marque :</b> {e(m["marque"])} obtient {fr(UFC[m["marque"]])} sur 100 à l\'enquête de l\'UFC-Que Choisir de janvier 2026{ref("ufc")}.</p>' if m["marque"] in UFC else ""
    sans = "" if ct else "<p>Ce modèle ne figure pas dans les tableaux publiés en ligne du contrôle technique allemand. Nous préférons le dire plutôt que d'inventer une note.</p>"
    prix = ""
    if m["prix"]:
        prix = ('<h2 id="prix">Combien coûte une ' + e(nom) + ' d\'occasion ?</h2><div class="tab"><table><thead><tr><th>Version</th><th>Année et kilométrage</th><th>Prix publié</th></tr></thead><tbody>'
                + "".join(f"<tr><th scope='row'>{e(v)}</th><td>{e(k)}</td><td><b>{e(p)}</b>{ref(src)}</td></tr>" for v, k, p, src in m["prix"])
                + f'</tbody></table></div><p class="leg">Fourchettes indicatives publiées par des professionnels en 2025 et 2026. Pour les prix du jour, <a href="{e(url_recherche(m))}">ouvrez les annonces</a>.</p>')
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in m["faq"])
    dans = [c for c in CLASSEMENTS if any(x[0] == slug for x in c["liste"])]
    dans_html = "".join(carte_classement(c) for c in dans)
    proches = [x for x in MODELES if x["slug"] != slug and x["carrosserie"] == m["carrosserie"]][:4] or MODELES[:4]
    proches_html = "".join(carte_modele(x, f"p{i}") for i, x in enumerate(proches))
    corps = f"""
    {fil_html}
    <section class="hero-mod" style="--c:{m['couleur']}">
      <div class="hero-txt">
        <p class="kicker">{e(m['categorie'])} · mis à jour en {MAJ_TEXTE}</p>
        <h1>{e(nom)} d'occasion : <span>quel moteur choisir, lequel éviter ?</span></h1>
        <p class="lead">{e(m['resume'])}</p>
        <div class="reponse"><b>En bref</b><p>{e(m['reponse'])}</p></div>
        <div class="actions">
          <a class="btn" href="#versions">Voir les versions fiables</a>
          <a class="btn second" href="{e(url_recherche(m))}">Annonces {e(nom)} <svg viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>
          {pastille(slug)}
        </div>
      </div>
      <div class="hero-vis">{photo(m['photo'], f"{nom} d'occasion", "ph-hero", credit=True, prioritaire=True) or silhouette(m['carrosserie'], m['couleur'], 'h', 'car big')}</div>
    </section>

    {versions}

    <div class="grille-art">
      <article class="contenu">
        {f'<h2 id="aussi">À savoir aussi</h2><ul class="avis ko">{aussi}</ul>' if aussi else ''}

        <h2 id="fiabilite">Fiabilité : les chiffres</h2>
        {sans}{ct}{pannes}{marque}

        {prix}

        <h2 id="verifier">À vérifier pendant la visite</h2>
        <ul class="check">{chk}</ul>
        <p><a href="/guide/acheter-voiture-occasion">Voir la liste complète : papiers, essai, négociation</a></p>

        <h2>Trouver une {e(nom)} bien équipée</h2>
        <div class="puces">{opts}</div>

        <h2>Questions fréquentes</h2>
        <div class="faq">{faq}</div>

        <p class="avert">Ces informations viennent des sources citées ci-dessous. Elles décrivent des tendances : elles ne remplacent pas
        l'examen de la voiture. Au moindre doute, faites-la contrôler par un professionnel.</p>
      </article>
      <aside class="cote">
        <div class="box cta-box" style="--c:{m['couleur']}">
          <p class="kicker">Annonces en direct</p>
          <p class="cta-titre">{e(nom)} d'occasion</p>
          <a class="btn plein" href="{e(url_recherche(m))}">Toutes les annonces</a>
          <a class="lien" href="{e(url_recherche(m, prix_max=10000))}">Moins de 10 000 €</a>
          <a class="lien" href="{e(url_recherche(m, prix_max=15000))}">Moins de 15 000 €</a>
          <a class="lien" href="{e(url_recherche(m, prix_max=20000))}">Moins de 20 000 €</a>
        </div>
        {f'<div class="box"><p class="kicker">Dans nos classements</p><div class="pile">{dans_html}</div></div>' if dans else ''}
      </aside>
    </div>
    {ref.liste()}
    <section class="bloc">
      <h2 class="h-sec">Modèles similaires</h2>
      <div class="grille-mod">{proches_html}</div>
    </section>
    {JS_CHOIX}
"""
    return page(chemin, titre, desc, corps, [article_ld(titre, desc, chemin, m["photo"]), fil_ld, faq_ld(m["faq"])],
                image=f"/guide/photo/{m['photo']}.webp")


def tableau_moteurs(ids, ref: Refs) -> str:
    def dates(x):
        if x["fin"].startswith("2099"):
            return "Toutes années"
        a, b = x["debut"], x["fin"]
        return f"{a[5:]}/{a[:4]} à {b[5:]}/{b[:4]}"
    lignes = "".join(f"<tr><th scope='row'>{e(x['nom'])}<small>{e(x['marques'])}</small></th><td data-l='Fabrication'>{dates(x)}</td><td data-l='Le problème'>{e(x['probleme'])}{ref(*x['src'])}</td><td data-l='La preuve à exiger'>{e(x['preuve'])}</td></tr>"
                     for x in MOTEURS if x["id"] in ids)
    return f'<div class="tab large empile"><table><thead><tr><th>Moteur ou boîte</th><th>Fabrication</th><th>Le problème</th><th>La preuve à exiger</th></tr></thead><tbody>{lignes}</tbody></table></div>'


def page_classement(c: dict) -> str:
    chemin = f"/guide/{c['slug']}"
    titre = c['titre']
    ref = Refs()
    fil_html, fil_ld = fil(("Guide d'achat", "/guide/"), (c["court"], None))
    cv = c["col"] == "cv"
    lignes, tab = [], []
    for i, (cle, version, cle_ph, prix, cvtxt, pourquoi, attention) in enumerate(c["liste"], 1):
        m = PAR_SLUG.get(cle) or SUPP[cle]
        nom = f"{m['marque']} {m['modele']}"
        fiche = f"/guide/{cle}" if cle in PAR_SLUG else None
        px = f"<b>{e(prix[0])}</b><small>{e(prix[1])}{ref(prix[2])}</small>" if prix else '<small>voir les annonces</small>'
        ct = ct_repere(cle, ref)
        annonces = url_recherche(m, prix_max=c["prix_max"])
        tab.append(f"<tr><th scope='row'><a href='#rang-{i}'>{e(nom)}</a><small>{e(version)}</small></th>"
                   + (f"<td><b>{e(cvtxt)}</b></td>" if cv else "") + f"<td>{px}</td><td>{ct}</td><td><a class='btn mini' href='{e(annonces)}'>Annonces</a></td></tr>")
        titre_l = f'<a href="{fiche}">{e(nom)}</a>' if fiche else e(nom)
        lignes.append(f"""<li class="rang" id="rang-{i}" style="--c:{m['couleur']}">
          <span class="num">{i}</span>
          <div class="rang-vis">{photo(cle_ph, f"{nom} – {version}", "ph-rang", prioritaire=i == 1) or silhouette(m['carrosserie'], m['couleur'], f'r{i}')}</div>
          <div class="rang-txt">
            <h2>{titre_l}</h2>
            <p class="version">Version : <b>{e(version)}</b></p>
            <p>{e(pourquoi)}</p>
            <p class="attn"><b>Attention :</b> {e(attention)}</p>
            <p class="ligne">{f'<span class="ct moy">{e(cvtxt)}</span>' if cvtxt else pastille(cle)}{f'<span>{e(prix[0])}</span>' if prix else ''}</p>
          </div>
          <div class="rang-act">
            <a class="btn petit" href="{e(annonces)}">Voir les annonces</a>
            {f'<a class="lien" href="{fiche}">Lire la fiche</a>' if fiche else ''}
          </div>
        </li>""")
    bref = "".join(f"<div><small>{e(a)}</small><b>{e(b)}</b><span>{e(d)}</span></div>" for a, b, d in c["bref"])
    puces = "".join(f'<a class="puce" href="{e(recherche(**{**({"prix_max": c["prix_max"]} if c["prix_max"] else {}), **p}))}">{e(t)}</a>' for t, p in c["puces"])
    blocs = "".join(f'<section class="bloc texte"><h2 class="h-sec">{e(t)}</h2>' + "".join(f"<p>{x}</p>" for x in ps[:-1]) + f"<p>{ps[-1]}{ref(*src)}</p></section>" for t, ps, src in c["blocs"])
    moteurs = tableau_moteurs(c["eviter"], ref)
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in c["faq"])
    autres = "".join(carte_classement(x) for x in CLASSEMENTS if x["slug"] != c["slug"])
    budget = f" à moins de {c['prix_max']:,} €".replace(",", " ") if c["prix_max"] else ""
    corps = f"""
    {fil_html}
    <section class="hero-cl" style="--c:{c['couleur']}">
      <p class="kicker">Mis à jour en {MAJ_TEXTE}</p>
      <h1>{e(c['h1'])} : <span>{e(c['h1_suite'])}</span></h1>
      <p class="lead">{e(c['intro'])}</p>
      <div class="bref">{bref}</div>
    </section>
    <section class="bloc serre">
      <h2 class="h-sec">Le comparatif en un coup d'œil</h2>
      <div class="tab large comp"><table><thead><tr><th>Modèle</th>{'<th>Puissance fiscale</th>' if cv else ''}<th>Prix publié</th><th>Refus au contrôle technique</th><th><span class="sr">Annonces</span></th></tr></thead><tbody>{''.join(tab)}</tbody></table></div>
      <p class="leg">Prix : fourchettes indicatives publiées par des professionnels. Contrôle technique : part de voitures refusées en Allemagne pour défaut important, plus c'est bas mieux c'est.</p>
    </section>
    <ol class="classement">{''.join(lignes)}</ol>
    <section class="bloc">
      <h2 class="h-sec">Lancer une recherche{budget}</h2>
      <p class="sous">Les annonces de plusieurs sites, déjà filtrées :</p>
      <div class="puces">{puces}</div>
    </section>
    <section class="bloc">
      <h2 class="h-sec">Les moteurs à éviter{budget}</h2>
      <p class="sous">Ces voitures ne sont pas toutes mauvaises. Sans la preuve demandée, passez votre chemin.</p>
      {moteurs}
      <p class="outil-lien"><a href="/guide/moteurs-a-eviter">Vérifier une voiture précise avec notre outil →</a></p>
    </section>
    {blocs}
    <section class="bloc texte">
      <h2 class="h-sec">Avant de signer</h2>
      <ul class="check"><li>Le rapport HistoVec du vendeur : propriétaires, sinistres, gage, kilométrages{ref("sp-histovec")}</li>
      <li>Un contrôle technique de moins de 6 mois si la voiture a plus de 4 ans{ref("sp-ct")}</li>
      <li>Les factures des gros entretiens, pas seulement le carnet tamponné</li>
      <li>Un essai de 20 minutes, moteur froid au départ</li></ul>
      <p><a href="/guide/acheter-voiture-occasion">Voir la liste complète à emporter</a></p>
    </section>
    <section class="bloc texte"><h2 class="h-sec">Questions fréquentes</h2><div class="faq">{faq}</div></section>
    <section class="bloc"><h2 class="h-sec">Autres guides</h2><div class="grille-cl">{carte_outil()}{autres}</div></section>
    {ref.liste()}
    <p class="avert">Sélection indépendante : aucune marque ni aucun vendeur ne paie pour y figurer.
    Photos : Wikimedia Commons, licences libres (<a href="/guide/credits-photos">crédits</a>).</p>
"""
    item_list = {"@context": "https://schema.org", "@type": "ItemList", "name": titre, "itemListOrder": "https://schema.org/ItemListOrderAscending",
                 "numberOfItems": len(c["liste"]), "itemListElement": [
                     {"@type": "ListItem", "position": i, "name": f"{(PAR_SLUG.get(x[0]) or SUPP[x[0]])['marque']} {(PAR_SLUG.get(x[0]) or SUPP[x[0]])['modele']} – {x[1]}",
                      "url": f"{DOMAINE}/guide/{x[0]}" if x[0] in PAR_SLUG else f"{DOMAINE}{chemin}#rang-{i}", "image": f"{DOMAINE}/guide/photo/{x[2]}.webp"} for i, x in enumerate(c["liste"], 1)]}
    return page(chemin, titre, c["description"], corps, [article_ld(titre, c["description"], chemin, c["liste"][0][2]), fil_ld, item_list, faq_ld(c["faq"])],
                image=f"/guide/photo/{c['liste'][0][2]}.webp")


def carte_outil() -> str:
    return """<a class="carte-cl outil" href="/guide/moteurs-a-eviter" style="--c:#ff5b1f">
        <span class="ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2M8.5 11l2 2 3.5-4"/></svg></span>
        <span class="cl-txt"><b>Moteurs à éviter</b><small>Vérifiez une voiture en 10 secondes</small></span>
        <svg class="fl" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a>"""


FAQ_MOTEURS = [
    ("Comment savoir si ma voiture a un PureTech à courroie ?", "Demandez à un garage de la marque avec le numéro de série. L'année ne suffit pas : des versions à courroie ont encore été vendues jusqu'en 2025, en même temps que les versions à chaîne."),
    ("Un moteur à problème est-il forcément à fuir ?", "Non. Un 1.2 PureTech dont la courroie vient d'être changée, ou un 1.5 BlueHDi contrôlé, peut être une bonne affaire, car sa réputation fait baisser le prix. Sans preuve, en revanche, le risque est pour vous."),
    ("La prise en charge du constructeur suit-elle la voiture ?", "Celles de Stellantis dépendent de l'âge, du kilométrage et de l'entretien de la voiture. Un trou dans l'historique peut les faire refuser : c'est la première chose à vérifier avant d'acheter."),
    ("Que faire si le moteur casse après l'achat ?", "Faites d'abord établir un diagnostic dans le réseau de la marque pour demander la prise en charge. Si vous avez acheté à un professionnel, la garantie légale de conformité s'applique pendant 2 ans. Chez un particulier, il reste la garantie des vices cachés."),
]


def page_moteurs() -> str:
    chemin = "/guide/moteurs-a-eviter"
    titre = "Moteurs à éviter en occasion : vérifiez une voiture (2027)"
    desc = "1.2 PureTech, 1.5 BlueHDi, 1.2 TCe, DSG7… Vérifiez en 10 secondes si une voiture d'occasion est concernée et jusqu'à quand le constructeur prend la panne en charge."
    ref = Refs()
    fil_html, fil_ld = fil(("Guide d'achat", "/guide/"), ("Moteurs à éviter", None))
    fiches = "".join(f"""<article class="mot" id="{x['id']}"><h2>{e(x['nom'])}</h2><p class="cat">{e(x['marques'])}</p>
        <p>{e(x['probleme'])}{ref(*x['src'])}</p><dl><dt>Signes d'alerte</dt><dd>{e(x['signes'])}</dd><dt>Preuve à exiger</dt><dd>{e(x['preuve'])}</dd><dt>Prise en charge</dt><dd>{e(x['aide'])}</dd></dl></article>""" for x in MOTEURS)
    donnees = json.dumps([{k: x[k] for k in ("id", "nom", "debut", "fin", "ans", "km", "probleme", "preuve", "aide")} for x in MOTEURS], ensure_ascii=False).replace("</", "<\\/")
    options = "".join(f'<option value="{x["id"]}">{e(x["nom"])}</option>' for x in MOTEURS)
    annees = "".join(f"<option>{a}</option>" for a in range(int(MAJ[:4]), 2007, -1))
    mois = "".join(f'<option value="{i:02d}">{n}</option>' for i, n in enumerate(("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"), 1))
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in FAQ_MOTEURS)
    corps = f"""
    {fil_html}
    <section class="hero-cl">
      <p class="kicker">Outil gratuit · mis à jour en {MAJ_TEXTE}</p>
      <h1>Moteurs à éviter : <span>vérifiez une voiture</span></h1>
      <p class="lead">Certains moteurs très répandus ont un défaut connu. Indiquez le moteur, la date de première immatriculation et le kilométrage : vous saurez si la voiture est concernée, quoi demander au vendeur, et combien de temps le constructeur peut encore payer.</p>
    </section>
    <form class="outil-form" id="verif">
      <label>Moteur ou boîte<select name="id" required>{options}</select></label>
      <label>Mois<select name="mois">{mois}</select></label>
      <label>Année<select name="annee">{annees}</select></label>
      <label>Kilométrage<input name="km" inputmode="numeric" placeholder="85 000" autocomplete="off" /></label>
      <button class="btn" type="submit">Vérifier</button>
    </form>
    <div id="resultat" class="resultat" aria-live="polite" hidden></div>
    <section class="bloc"><h2 class="h-sec">Le détail, moteur par moteur</h2>
      <p class="sous">Les dates sont celles de la fabrication. Une voiture est souvent immatriculée quelques semaines ou quelques mois plus tard.</p>
      <div class="mots">{fiches}</div></section>
    <section class="bloc texte"><h2 class="h-sec">Questions fréquentes</h2><div class="faq">{faq}</div></section>
    <section class="bloc"><h2 class="h-sec">Quelle voiture choisir à la place ?</h2><div class="grille-cl">{''.join(carte_classement(c) for c in CLASSEMENTS)}</div></section>
    {ref.liste()}
    <p class="avert">Cet outil compare une date et un kilométrage à des informations publiques. Il ne remplace ni l'avis d'un garage, ni la vérification du numéro de série chez le constructeur, qui seul décide d'une prise en charge.</p>
    <script>(function(){{var M={donnees},f=document.getElementById("verif"),R=document.getElementById("resultat"),NM=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"];
      var nb=function(n){{return n.toLocaleString("fr-FR")}},idx=function(s){{return +s.slice(0,4)*12+ +s.slice(5,7)-1}};
      function li(t,x){{return "<li><b>"+t+"</b><span>"+x+"</span></li>"}}
      f.addEventListener("submit",function(ev){{ev.preventDefault();
        var m=M.filter(function(x){{return x.id===f.elements.id.value}})[0],d=+f.elements.annee.value*12+ +f.elements.mois.value-1,km=+f.elements.km.value.replace(/\\D/g,""),
            a=idx(m.debut),b=idx(m.fin),etat,titre,l="";
        if(d<a){{etat="ok";titre="Hors de la période connue"}}
        else if(d<=b){{etat="ko";titre="Période concernée : exigez une preuve"}}
        else if(d<=b+6){{etat="moy";titre="Limite : date de fabrication à vérifier"}}
        else{{etat="ok";titre="Après la période connue"}}
        if(etat!=="ok"){{l+=li("Le problème",m.probleme)+li("À demander au vendeur",m.preuve)+li("Prise en charge",m.aide);
          if(m.ans){{var fin=d+m.ans*12,now=new Date(),n=now.getFullYear()*12+now.getMonth(),rk=km?m.km-km:null;
            var x=fin<=n?"Terminée : la voiture a dépassé "+m.ans+" ans.":rk!==null&&rk<=0?"Terminée : la voiture a dépassé "+nb(m.km)+" km.":
              "Possible jusqu'en "+NM[fin%12]+" "+Math.floor(fin/12)+(rk!==null?", ou encore "+nb(rk)+" km":" ou "+nb(m.km)+" km")+", au premier des deux. L'entretien doit être prouvé.";
            l+=li("Temps restant (estimation)",x)}}}}
        else l=li("Ce que cela veut dire",d<a?"Cette voiture est plus ancienne que les fabrications signalées. Vérifiez tout de même l'entretien.":"Cette voiture est plus récente que les fabrications signalées. Demandez confirmation avec le numéro de série.");
        R.className="resultat "+etat;R.innerHTML="<p class='r-t'>"+titre+"</p><p class='r-s'>"+m.nom+", immatriculée en "+NM[d%12]+" "+Math.floor(d/12)+(km?", "+nb(km)+" km":"")+"</p><ul>"+l+"</ul>";R.hidden=false;
        R.scrollIntoView({{behavior:"smooth",block:"nearest"}});try{{window.umami&&umami.track("verif-moteur",{{moteur:m.id,etat:etat}})}}catch(_){{}}
      }});
      var h=location.hash.slice(1);if(M.some(function(x){{return x.id===h}}))f.elements.id.value=h;}})();</script>
"""
    outil = {"@context": "https://schema.org", "@type": "WebApplication", "name": "Vérificateur de moteurs à éviter", "url": DOMAINE + chemin,
             "applicationCategory": "UtilitiesApplication", "operatingSystem": "Tous", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"}}
    return page(chemin, titre, desc, corps, [article_ld(titre, desc, chemin), fil_ld, faq_ld(FAQ_MOTEURS), outil])


FAQ_ACHAT = [
    ("Quels papiers demander pour acheter une voiture d'occasion ?", "La carte grise barrée, datée et signée, le certificat de cession, le certificat de situation administrative de moins de 15 jours, et un contrôle technique de moins de 6 mois si la voiture a plus de 4 ans."),
    ("Le contrôle technique est-il obligatoire pour vendre ?", "Oui pour une voiture de plus de 4 ans vendue à un particulier. Il doit dater de moins de 6 mois."),
    ("Quelle garantie chez un professionnel ?", "La garantie légale de conformité s'applique pendant 2 ans après la livraison. La garantie des vices cachés joue pendant 2 ans après la découverte du défaut."),
    ("Quelle garantie chez un particulier ?", "Pas de garantie de conformité, mais vous pouvez invoquer un vice caché dans les 2 ans qui suivent sa découverte. Il faudra le prouver."),
]


def page_achat() -> str:
    chemin = "/guide/acheter-voiture-occasion"
    titre = "Acheter une voiture d'occasion : la liste à emporter (2027)"
    desc = "Papiers, visite, essai, négociation : la liste complète à cocher ou à imprimer avant d'acheter une voiture d'occasion, chez un particulier ou un professionnel."
    ref = Refs()
    fil_html, fil_ld = fil(("Guide d'achat", "/guide/"), ("Liste d'achat", None))
    etapes = [
        ("Avant de vous déplacer", [f"Lire l'annonce jusqu'au bout : les pannes se cachent souvent en bas de la description",
            "Demander le rapport HistoVec au vendeur : propriétaires, sinistres, gage ou vol, contrôles techniques, kilométrages" + ref("sp-histovec"),
            'Vérifier le moteur avec <a href="/guide/moteurs-a-eviter">notre outil</a>', "Demander par écrit la liste des gros entretiens déjà faits", "Obtenir un devis d'assurance avec l'immatriculation"]),
        ("Papiers à voir sur place", ["Le nom sur la carte grise est bien celui du vendeur, pièce d'identité à l'appui",
            "Contrôle technique de moins de 6 mois si la voiture a plus de 4 ans" + ref("sp-ct"), "Le numéro de série de la carte grise est le même que sur la voiture",
            "Les factures correspondent aux kilométrages du rapport HistoVec"]),
        ("Autour de la voiture", ["Teinte et espaces identiques d'un élément de carrosserie à l'autre", "Usure régulière des quatre pneus", "Pas de rouille ni de fuite sous la voiture",
            "Usure du volant, des pédales et du siège cohérente avec le compteur", "Niveau d'huile correct, pas de dépôt beige sous le bouchon"]),
        ("L'essai, 20 minutes minimum", ["Moteur froid au départ : posez la main sur le capot avant de démarrer", "Pas de fumée, de claquement ni de voyant qui reste allumé",
            "Embrayage ou boîte automatique sans à-coup, en ville et en marche arrière", "Freinage droit, volant qui ne vibre pas", "Climatisation, écran, vitres et feux testés un par un"]),
        ("Au moment de payer", ["Ne jamais verser d'acompte pour « réserver » une voiture que vous n'avez pas vue", "Payer par virement ou chèque de banque vérifié auprès de la banque, jamais en mandat ou en coupons",
            "Repartir avec la carte grise barrée et signée, le certificat de cession, le certificat de situation administrative et le double des clés"]),
    ]
    n, blocs = 0, ""
    for t, l in etapes:
        items = ""
        for x in l:
            n += 1
            items += f'<li><label><input type="checkbox" data-n="{n}" /><span>{x}</span></label></li>'
        blocs += f'<section class="etape"><h2>{e(t)}</h2><ul>{items}</ul></section>'
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in FAQ_ACHAT)
    corps = f"""
    {fil_html}
    <section class="hero-cl"><p class="kicker">Liste à cocher · mise à jour en {MAJ_TEXTE}</p>
      <h1>Acheter une voiture d'occasion : <span>la liste à emporter</span></h1>
      <p class="lead">{n} points à vérifier, dans l'ordre. Cochez-les sur votre téléphone pendant la visite, ou imprimez la page.</p>
      <div class="actions"><button class="btn" type="button" onclick="print()">Imprimer la liste</button><span class="note" id="avance">0 sur {n}</span></div></section>
    <div class="etapes" id="etapes">{blocs}</div>
    <section class="bloc texte"><h2 class="h-sec">Particulier ou professionnel ?</h2>
      <p><b>Chez un professionnel,</b> vous payez souvent plus cher, mais vous avez 2 ans de garantie légale de conformité. Il doit aussi vous remettre le rapport HistoVec{ref("dgccrf")}.</p>
      <p><b>Chez un particulier,</b> le prix est souvent plus bas, mais tout repose sur les papiers et l'essai. En cas de problème, c'est à vous de prouver le vice caché.</p></section>
    <section class="bloc texte"><h2 class="h-sec">Questions fréquentes</h2><div class="faq">{faq}</div></section>
    <section class="bloc"><h2 class="h-sec">Trouver la bonne voiture</h2><div class="grille-cl">{carte_outil()}{''.join(carte_classement(c) for c in CLASSEMENTS)}</div></section>
    {ref.liste()}
    <script>(function(){{var c=[].slice.call(document.querySelectorAll("#etapes input")),K="lbo.liste",v={{}};try{{v=JSON.parse(localStorage.getItem(K)||"{{}}")||{{}}}}catch(_){{}}
      function maj(){{document.getElementById("avance").textContent=c.filter(function(x){{return x.checked}}).length+" sur "+c.length}}
      c.forEach(function(x){{x.checked=!!v[x.dataset.n];x.addEventListener("change",function(){{v[x.dataset.n]=x.checked;try{{localStorage.setItem(K,JSON.stringify(v))}}catch(_){{}}maj()}})}});maj()}})();</script>
"""
    return page(chemin, titre, desc, corps, [article_ld(titre, desc, chemin), fil_ld, faq_ld(FAQ_ACHAT)])


FAQ_GUIDE = [
    ("Quelle est la voiture d'occasion la plus fiable ?", "La Toyota Yaris hybride est la plus régulière : elle fait mieux que la moyenne au contrôle technique allemand à tous les âges, et Toyota est 2e sur 36 marques à l'enquête UFC-Que Choisir de janvier 2026."),
    ("Quels moteurs faut-il éviter ?", "Le 1.2 PureTech à courroie sans facture, le 1.5 BlueHDi d'octobre 2017 à janvier 2023 sans contrôle de chaîne, et le 1.2 TCe de 2012 à 2016. Notre outil vérifie une voiture en quelques secondes."),
    ("Quel kilométrage maximum pour une voiture d'occasion ?", "Il n'y a pas de limite absolue. Une voiture à 150 000 km avec toutes ses factures vaut mieux qu'une voiture à 80 000 km sans historique."),
    ("Diesel ou essence en occasion ?", "Le diesel se justifie si vous roulez beaucoup sur route. Pour la ville et les petits trajets, préférez l'essence ou l'hybride, et regardez les règles des zones à faibles émissions, toujours en vigueur."),
]


def page_index() -> str:
    chemin = "/guide/"
    titre = "Guide d'achat voiture d'occasion : modèles fiables"
    desc = "Tapez une voiture : moteurs et années fiables, versions à éviter et points à regarder (turbo, EGR, FAP, chaîne, boîte). Guide gratuit, avec ses sources."
    fil_html, fil_ld = fil(("Guide d'achat", None))
    cats = {}
    for m in MODELES:
        cats.setdefault({"citadine": "Citadines", "compacte": "Compactes", "suv": "SUV", "berline": "Familiales & électriques"}[m["carrosserie"]], []).append(m)
    grilles = "".join(f'<h3 class="h-cat"><span>{e(k)}</span><small>{len(v)} modèle{"s" if len(v) > 1 else ""}</small></h3>'
                      f'<div class="grille-mod">{"".join(carte_modele(m, f"{k[:2]}{i}") for i, m in enumerate(v))}</div>'
                      for k, v in cats.items())
    regles = [("Le moteur compte plus que le modèle", "Une même voiture peut être excellente ou à éviter selon sa motorisation : lisez la fiche avant d'acheter."),
              ("Exigez les factures", "Carnet tamponné, factures de distribution, de vidange : sans historique, négociez fort ou passez votre chemin."),
              ("Lisez toute l'annonce", "Les pannes se cachent souvent en bas de la description. La Bonne Occaz les repère pour vous."),
              ("Comparez plusieurs sites", "Une même voiture n'est pas toujours publiée partout. Une seule recherche ici en interroge plusieurs."),
              ("Essayez à froid", "Un démarrage moteur froid révèle bruits de chaîne, fumées et voyants.")]
    regles_html = "".join(f'<li><span>{i}</span><div><b>{e(t)}</b><p>{e(d)}</p></div></li>' for i, (t, d) in enumerate(regles, 1))
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(r)}</p></details>' for q, r in FAQ_GUIDE)
    noms = json.dumps([[f"{m['marque']} {m['modele']}", m["slug"]] for m in sorted(MODELES, key=lambda x: (x["marque"], x["modele"]))], ensure_ascii=False)
    raccourcis = "".join(f'<a class="puce" href="/guide/{k}">{e(PAR_SLUG[k]["modele"])}</a>' for k in ("peugeot-208", "renault-clio", "audi-a3", "volkswagen-golf", "bmw-serie-1", "peugeot-3008"))
    chercheur = f"""<form class="cherche" id="cherche" role="search" action="/guide/"><label for="q-mod" class="sr">Modèle de voiture</label>
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/></svg>
          <input id="q-mod" type="text" placeholder="Une A3, une 208, un Duster…" autocomplete="off" autocapitalize="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="q-liste" />
          <button class="btn" type="submit">Voir</button><ul id="q-liste" role="listbox" hidden></ul></form>
        <div class="puces rapides">{raccourcis}</div>
        <script>(function(){{var M={noms},f=document.getElementById("cherche"),q=document.getElementById("q-mod"),L=document.getElementById("q-liste"),sel=-1,R=[];
          function n(s){{return s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[^a-z0-9]+/g," ").trim()}}
          function trouve(t){{t=n(t);if(!t)return[];var c=t.replace(/ /g,"");return M.filter(function(m){{var x=n(m[0]);return x.indexOf(t)>-1||x.replace(/ /g,"").indexOf(c)>-1||t.split(" ").every(function(k){{return (" "+x).indexOf(" "+k)>-1}})}})}}
          function peint(){{var t=q.value.trim();R=trouve(t);sel=-1;L.textContent="";if(!t){{L.hidden=true;q.setAttribute("aria-expanded","false");return}}
            if(!R.length){{var li=document.createElement("li");li.className="vide";li.textContent="Pas encore de fiche pour cette voiture. ";var a=document.createElement("a");a.href="/";a.textContent="Chercher les annonces";li.appendChild(a);L.appendChild(li)}}
            R.slice(0,7).forEach(function(m,i){{var li=document.createElement("li"),a=document.createElement("a");a.href="/guide/"+m[1];a.textContent=m[0];a.id="q-"+i;li.setAttribute("role","option");li.appendChild(a);L.appendChild(li)}});L.hidden=false;q.setAttribute("aria-expanded","true")}}
          q.addEventListener("input",peint);q.addEventListener("focus",peint);
          q.addEventListener("keydown",function(ev){{var A=L.querySelectorAll("a[id]");if(ev.key==="Escape")L.hidden=true;if((ev.key==="ArrowDown"||ev.key==="ArrowUp")&&A.length){{ev.preventDefault();sel=(sel+(ev.key==="ArrowDown"?1:-1)+A.length)%A.length;[].forEach.call(A,function(a,i){{a.className=i===sel?"on":""}});q.setAttribute("aria-activedescendant","q-"+sel)}}}});
          document.addEventListener("click",function(ev){{if(!f.contains(ev.target))L.hidden=true}});
          f.addEventListener("submit",function(ev){{ev.preventDefault();R=trouve(q.value);if(R.length){{location.href="/guide/"+R[Math.max(sel,0)][1]}}else{{peint();var t=n(q.value).slice(0,30);if(t&&window.umami)try{{umami.track("fiche-absente",{{voiture:t}})}}catch(_){{}}}}}})}})();</script>"""
    vitrine = "".join(photo(k, alt, f"ph v{i}", prioritaire=True) for i, (k, alt) in
                      enumerate([("yaris-4", "Toyota Yaris hybride"), ("3008-2", "Peugeot 3008"), ("golf-7", "Volkswagen Golf 7")]))
    corps = f"""
    {fil_html}
    <section class="hero-guide">
      <div>
        <p class="kicker">Guide d'achat · {MAJ_TEXTE}</p>
        <h1>Quelle voiture d'occasion <span>acheter ?</span></h1>
        <p class="lead">Tapez la voiture qui vous plaît. Vous verrez quels moteurs et quelles années choisir, lesquels éviter, et quoi regarder dessus avant de l'acheter.</p>
        {chercheur}
        <div class="grille-cl">{carte_outil()}{''.join(carte_classement(c) for c in CLASSEMENTS)}</div>
      </div>
      <div class="vitrine">{vitrine}</div>
    </section>

    <section class="bloc">
      <h2 class="h-sec">Fiches modèles</h2>
      <p class="sous">{len(MODELES)} voitures, {sum(len(x["lignes"]) for l in VERSIONS.values() for x in l)} versions passées en revue, moteurs et boîtes compris.</p>
      {grilles}
      <p class="avert">Photos : Wikimedia Commons, licences libres Creative Commons (<a href="/guide/credits-photos">crédits photos</a>).</p>
    </section>

    <section class="bloc deux">
      <div>
        <h2 class="h-sec">Les 5 règles d'or</h2>
        <p class="sous"><a href="/guide/acheter-voiture-occasion">Voir la liste complète à emporter pour la visite</a></p>
        <ol class="regles">{regles_html}</ol>
      </div>
      <div>
        <h2 class="h-sec">Questions fréquentes</h2>
        <div class="faq">{faq}</div>
      </div>
    </section>
"""
    coll = {"@context": "https://schema.org", "@type": "CollectionPage", "name": titre, "description": desc, "url": DOMAINE + chemin,
            "inLanguage": "fr-FR", "dateModified": MAJ,
            "hasPart": [{"@type": "Article", "name": "Moteurs à éviter en occasion", "url": f"{DOMAINE}/guide/moteurs-a-eviter"},
                        {"@type": "Article", "name": "Acheter une voiture d'occasion : la liste", "url": f"{DOMAINE}/guide/acheter-voiture-occasion"}] + [{"@type": "Article", "name": f"{m['marque']} {m['modele']} d'occasion", "url": f"{DOMAINE}/guide/{m['slug']}"} for m in MODELES]
                       + [{"@type": "Article", "name": c["titre"], "url": f"{DOMAINE}/guide/{c['slug']}"} for c in CLASSEMENTS]}
    return page(chemin, titre, desc, corps, [coll, fil_ld, faq_ld(FAQ_GUIDE)])


CSS = r"""
:root{color-scheme:dark;--bg:#08080a;--fg:#e4e4e7;--mut:#a1a1aa;--dim:#71717a;--line:rgba(255,255,255,.08);--card:rgba(255,255,255,.03);--acc:#ff5b1f}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%;overflow-x:clip}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 Archivo,ui-sans-serif,system-ui,sans-serif;-webkit-font-smoothing:antialiased;overflow-x:clip}
a{color:inherit}
.halo{position:fixed;inset:0;pointer-events:none;z-index:0;background:radial-gradient(60vmax 40vmax at 90% -10%,rgba(255,106,43,.14),transparent 60%),radial-gradient(50vmax 40vmax at -10% 10%,rgba(109,74,255,.10),transparent 60%)}
main,footer.pied{position:relative;z-index:1;max-width:1280px;margin:0 auto;padding-left:16px;padding-right:16px}
@media (min-width:640px){main,footer.pied{padding-left:32px;padding-right:32px}}
.brand{display:inline-flex;align-items:center;gap:10px;white-space:nowrap;text-decoration:none;font-weight:600;letter-spacing:-.02em;font-size:17px;color:#fff}
.brand b,.brand-pied b{color:#ff5b1f;font-weight:600}
.fil{font-size:13px;color:var(--dim);margin:18px 0 8px}.fil a{color:var(--mut);text-decoration:none}.fil a:hover{color:#fff}.fil span{margin:0 4px}
.kicker{font-family:Archivo,ui-monospace,monospace;font-size:11px;letter-spacing:.2em;text-transform:uppercase;color:var(--acc);margin:0 0 10px}
h1{font-size:clamp(2rem,5vw,3.4rem);line-height:1;letter-spacing:-.03em;margin:0 0 16px;color:#fff;font-weight:800;font-stretch:118%}
h1 span{color:#ff5b1f}
h2{color:#fff;letter-spacing:-.02em;line-height:1.15;font-stretch:112%;font-weight:750}
.lead{font-size:1.1rem;color:var(--mut);max-width:62ch;margin:0 0 22px}
.btn{display:inline-flex;align-items:center;gap:8px;text-decoration:none;font-weight:600;color:#fff;padding:12px 18px;border-radius:14px;
  background:#ff5b1f;box-shadow:0 12px 30px -12px rgba(255,80,60,.7);transition:transform .2s}
.btn:hover{transform:translateY(-1px)}.btn svg{width:18px;height:18px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}
.btn.petit{padding:9px 14px;font-size:14px;border-radius:12px}.btn.plein{width:100%;justify-content:center}
.lien{display:block;color:var(--mut);text-decoration:none;font-size:14px;padding:6px 0}.lien:hover{color:#fff}
.note{font-size:13px;color:var(--dim)}
.actions{display:flex;flex-wrap:wrap;align-items:center;gap:14px}
.fiab{display:inline-flex;gap:4px;vertical-align:middle}.fiab i{width:9px;height:9px;border-radius:50%;background:rgba(255,255,255,.14)}
.fiab i.on{background:linear-gradient(135deg,#7ae38a,#2fbf71);box-shadow:0 0 8px rgba(80,220,130,.45)}
.car{width:100%;height:auto;display:block}
/* Photos */
figure.ph,figure.ph-hero,figure.ph-gen,figure.ph-rang,figure.ph-cred{margin:0;position:relative;overflow:hidden;background:#141418}
figure img{display:block;width:100%;height:100%;object-fit:cover}
.credit{margin:8px 4px 0;font-size:11.5px;color:var(--dim);text-align:right}.credit a{color:inherit;text-decoration:none}.credit a:hover{color:#fff;text-decoration:underline}
.avert a{color:var(--mut)}
.carte-vis figure.ph{aspect-ratio:16/10;border-radius:0}
.carte-mod .carte-vis{padding:0;background:none}
.carte-mod figure img{transition:transform .5s cubic-bezier(.16,1,.3,1)}.carte-mod:hover figure img{transform:scale(1.04)}
figure.ph-hero{aspect-ratio:16/10;border-radius:26px;box-shadow:0 30px 60px -25px rgba(0,0,0,.8),0 0 0 1px rgba(255,255,255,.06)}
figure.ph-rang{aspect-ratio:16/10;border-radius:14px}
.gens li.avec-ph{display:flex;gap:14px;align-items:flex-start}
figure.ph-gen{flex:none;width:150px;aspect-ratio:16/10;border-radius:12px}
.credits{list-style:none;padding:0;margin:24px 0;display:grid;gap:10px}
.credits li{display:flex;gap:14px;align-items:center;padding:10px;border-radius:14px;background:var(--card);border:1px solid var(--line)}
figure.ph-cred{flex:none;width:120px;aspect-ratio:16/10;border-radius:10px}.credits b{color:#fff;font-size:14px;word-break:break-word}.credits p{margin:2px 0 0;color:var(--mut);font-size:13px}
/* Accueil du guide */
.hero-guide{display:grid;grid-template-columns:1.25fr .75fr;gap:32px;align-items:center;padding:12px 0 24px}
.vitrine{position:relative;min-height:360px}
.vitrine figure{position:absolute;width:70%;aspect-ratio:16/10;border-radius:20px;box-shadow:0 24px 50px -20px rgba(0,0,0,.85),0 0 0 1px rgba(255,255,255,.08)}
.vitrine .v0{top:0;right:0}.vitrine .v1{top:28%;left:0;z-index:2}.vitrine .v2{top:56%;right:2%}
.grille-cl{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:10px}
.carte-cl{display:flex;align-items:center;gap:12px;padding:12px 14px;border-radius:16px;text-decoration:none;background:var(--card);border:1px solid var(--line);transition:border-color .2s,background .2s}
.carte-cl:hover{border-color:color-mix(in srgb,var(--c) 55%,transparent);background:color-mix(in srgb,var(--c) 8%,transparent)}
.carte-cl .ico{flex:none;width:38px;height:38px;border-radius:12px;display:grid;place-items:center;color:var(--c);background:color-mix(in srgb,var(--c) 14%,transparent)}
.carte-cl .ico svg{width:20px;height:20px}.cl-txt{display:flex;flex-direction:column;line-height:1.25;flex:1}.cl-txt b{color:#fff;font-weight:600}.cl-txt small{color:var(--dim);font-size:12px}
.carte-cl .fl{width:16px;height:16px;color:var(--dim)}
.bloc{margin:56px 0}.h-sec{font-size:clamp(1.4rem,3vw,1.9rem);margin:0 0 6px}.sous{color:var(--mut);margin:0 0 18px}
.h-cat{display:flex;align-items:center;gap:14px;margin:40px 0 14px;font-size:clamp(1.25rem,2.4vw,1.6rem);font-weight:650;letter-spacing:-.02em;color:#fff}
.h-cat span{display:inline-flex;align-items:center;gap:10px}
.h-cat span::before{content:"";width:6px;height:1.1em;border-radius:3px;background:#ff5b1f}
.h-cat small{font-size:12px;font-weight:500;letter-spacing:.02em;color:var(--mut);padding:3px 10px;border-radius:999px;background:rgba(255,255,255,.06);border:1px solid var(--line)}
.h-cat::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,var(--line),transparent)}
.grille-mod{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.carte-mod{display:block;text-decoration:none;border-radius:20px;overflow:hidden;background:var(--card);border:1px solid var(--line);transition:transform .25s,border-color .25s}
.carte-mod:hover{transform:translateY(-3px);border-color:color-mix(in srgb,var(--c) 50%,transparent)}
.carte-vis{padding:22px 18px 6px;background:radial-gradient(80% 90% at 50% 100%,color-mix(in srgb,var(--c) 22%,transparent),transparent 70%)}
.carte-txt{padding:6px 16px 16px}.carte-txt h3{margin:0 0 6px;color:#fff;font-size:18px;letter-spacing:-.02em}
.cat{font-family:Archivo,monospace;font-size:10.5px;letter-spacing:.16em;text-transform:uppercase;color:var(--c);margin:0 0 2px}
.ligne{display:flex;align-items:center;gap:10px;margin:0;font-size:13px;color:var(--mut)}
.deux{display:grid;grid-template-columns:1fr 1fr;gap:40px}
.regles{list-style:none;padding:0;margin:14px 0 0;display:grid;gap:10px}
.regles li{display:flex;gap:14px;padding:14px;border-radius:16px;background:var(--card);border:1px solid var(--line)}
.regles span{flex:none;width:30px;height:30px;border-radius:10px;display:grid;place-items:center;font-weight:700;color:#fff;background:#ff5b1f}
.regles b{color:#fff}.regles p{margin:2px 0 0;color:var(--mut);font-size:14.5px}
.faq details{border-bottom:1px solid var(--line);padding:12px 0}.faq summary{cursor:pointer;color:#fff;font-weight:600;list-style:none}
.faq summary::-webkit-details-marker{display:none}.faq summary::after{content:"+";float:right;color:var(--dim)}.faq details[open] summary::after{content:"–"}
.faq p{color:var(--mut);margin:8px 0 0}
/* Fiche modèle */
.hero-mod{display:grid;grid-template-columns:1.1fr .9fr;gap:28px;align-items:center;padding:8px 0 10px}
.hero-vis{position:relative;padding:20px}
.hero-vis::before{content:"";position:absolute;inset:-6%;border-radius:40%;background:radial-gradient(closest-side,color-mix(in srgb,var(--c) 30%,transparent),transparent);filter:blur(24px)}
.hero-vis figure{position:relative}
.hero-vis .car{position:relative;filter:drop-shadow(0 24px 30px rgba(0,0,0,.55))}
.tuiles{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:0 0 22px}
.tuiles div{padding:12px 14px;border-radius:16px;background:var(--card);border:1px solid var(--line);display:flex;flex-direction:column;gap:6px}
.tuiles small{font-family:Archivo,monospace;font-size:10px;letter-spacing:.14em;text-transform:uppercase;color:var(--dim)}
.tuiles b{color:#fff;font-size:14.5px;line-height:1.3}
.grille-art{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:36px;margin-top:34px;align-items:start}
.contenu h2{font-size:1.45rem;margin:38px 0 14px}.contenu h2:first-child{margin-top:0}
.gens{list-style:none;padding:0;margin:0;border-left:2px solid var(--line)}
.gens li{position:relative;padding:4px 0 14px 20px}.gens li::before{content:"";position:absolute;left:-7px;top:10px;width:12px;height:12px;border-radius:50%;background:var(--acc);box-shadow:0 0 0 4px rgba(255,106,43,.18)}
.gens b{display:block;color:#fff}.gens span{color:var(--mut)}
.avis{list-style:none;padding:0;margin:0;display:grid;gap:10px}
.avis li{display:flex;gap:12px;padding:14px;border-radius:16px;border:1px solid var(--line)}
.avis svg{flex:none;width:22px;height:22px;fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;margin-top:2px}
.avis b{color:#fff}.avis p{margin:3px 0 0;color:var(--mut);font-size:15px}
.avis.ok li{background:rgba(52,199,120,.06);border-color:rgba(52,199,120,.22)}.avis.ok svg{stroke:#4ade80}
.avis.ko li{background:rgba(255,170,40,.06);border-color:rgba(255,170,40,.22)}.avis.ko svg{stroke:#fbbf24}
.check{list-style:none;padding:0;margin:0;display:grid;gap:8px}
.check li{position:relative;padding-left:30px;color:var(--fg)}
.check li::before{content:"";position:absolute;left:0;top:3px;width:18px;height:18px;border-radius:6px;border:1.5px solid rgba(255,255,255,.25)}
.check li::after{content:"";position:absolute;left:6px;top:7px;width:6px;height:9px;border:solid var(--acc);border-width:0 2px 2px 0;transform:rotate(45deg)}
.puces{display:flex;flex-wrap:wrap;gap:8px}
.puce{text-decoration:none;font-size:13.5px;padding:7px 12px;border-radius:999px;background:var(--card);border:1px solid var(--line);color:var(--fg)}
.puce:hover{border-color:rgba(255,106,43,.5);color:#fff}
.avert{margin-top:34px;padding:14px 16px;border-radius:14px;background:rgba(255,255,255,.025);border:1px dashed var(--line);color:var(--dim);font-size:13.5px}
.cote{position:sticky;top:16px;display:grid;gap:14px}
.box{padding:18px;border-radius:20px;background:var(--card);border:1px solid var(--line)}
.cta-box{background:linear-gradient(160deg,color-mix(in srgb,var(--c) 18%,transparent),rgba(255,255,255,.02) 60%)}
.cta-titre{color:#fff;font-weight:650;font-size:20px;letter-spacing:-.02em;margin:0 0 14px}
.pile{display:grid;gap:8px}
/* Chercher une voiture */
.cherche{position:relative;display:flex;align-items:center;gap:8px;max-width:560px;padding:6px 6px 6px 16px;border-radius:18px;background:#141418;border:1px solid rgba(255,255,255,.16);z-index:5}
.cherche:focus-within{border-color:var(--acc);box-shadow:0 0 0 3px rgba(255,91,31,.18)}
.cherche>svg{flex:none;width:20px;height:20px;fill:none;stroke:var(--mut);stroke-width:2;stroke-linecap:round}
.cherche input{flex:1;min-width:0;height:46px;border:0;background:none;color:#fff;font:inherit;font-size:17px;outline:0}.cherche input::placeholder{color:var(--dim)}
.cherche .btn{border:0;font:inherit;font-weight:600;cursor:pointer;height:46px;box-shadow:none}
.cherche ul{position:absolute;left:0;right:0;top:calc(100% + 6px);margin:0;padding:6px;list-style:none;border-radius:16px;background:#18181c;border:1px solid rgba(255,255,255,.14);box-shadow:0 24px 50px -16px rgba(0,0,0,.9)}
.cherche li a{display:block;padding:10px 12px;border-radius:10px;color:#fff;text-decoration:none}.cherche li a:hover,.cherche li a.on{background:rgba(255,255,255,.08)}
.cherche li.vide{padding:10px 12px;color:var(--mut)}.cherche li.vide a{display:inline;padding:0;color:var(--acc)}
.rapides{margin:12px 0 26px}.hero-guide{align-items:start}
/* Choisir sa version */
.btn.second{background:rgba(255,255,255,.07);box-shadow:none;border:1px solid var(--line)}
.choix{margin:44px 0 0;scroll-margin-top:84px}.choix>.h-sec{margin-bottom:16px}
.onglets{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 18px}.choix:not(.js) .onglets,.choix:not(.js) .filtres,.choix.js .gen-t{display:none}
.ong{display:flex;align-items:center;gap:12px;padding:8px 18px 8px 8px;border-radius:16px;border:1px solid var(--line);background:var(--card);color:var(--mut);font:inherit;text-align:left;cursor:pointer}
.ong b{display:block;color:#fff;font-weight:600;font-size:15px;line-height:1.25}.ong small{font-size:13px}
.ong[aria-pressed=true]{border-color:var(--acc);background:rgba(255,91,31,.09)}.ong:hover{border-color:rgba(255,255,255,.28)}.ong[aria-pressed=true]:hover{border-color:var(--acc)}
.ph-ong{flex:none;width:72px;height:46px;margin:0;border-radius:10px;overflow:hidden;background:#141418}.ph-ong.vide{display:none}
.gen-t{color:#fff;font-size:1.25rem;margin:26px 0 12px}.gen-t small{color:var(--mut);font-weight:400}
.pic{flex:none;display:grid;place-items:center;width:30px;height:30px;border-radius:50%}.pic svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.pic.ok{color:#4ade80;background:rgba(74,222,128,.14)}.pic.moy{color:#fbbf24;background:rgba(251,191,36,.14)}.pic.ko{color:#f87171;background:rgba(248,113,113,.15)}.pic.na{color:#a1a1aa;background:rgba(161,161,170,.14)}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:0 0 20px}
.duo>div{display:flex;gap:12px;padding:16px;border-radius:18px;border:1px solid var(--line)}.duo .ok{background:rgba(74,222,128,.05);border-color:rgba(74,222,128,.22)}.duo .ko{background:rgba(248,113,113,.05);border-color:rgba(248,113,113,.22)}.duo .moy{background:rgba(251,191,36,.05);border-color:rgba(251,191,36,.22)}
.duo>div>div>b{display:block;color:#fff;line-height:30px}.duo ul{list-style:none;margin:2px 0 0;padding:0;color:var(--fg);font-size:15px}.duo li{padding:2px 0}.duo li.vide{color:var(--mut)}
.duo .pic{background-color:transparent}.duo>.ok{color:inherit}.duo .pic.ok{background:rgba(74,222,128,.14)}.duo .pic.ko{background:rgba(248,113,113,.15)}.duo .pic.moy{background:rgba(251,191,36,.14)}
.filtres{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:space-between;margin:0 0 6px}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chips button{height:40px;padding:0 15px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);font:inherit;font-size:14.5px;cursor:pointer}
.chips button[aria-pressed=true]{background:#fff;color:#0b0b0e;border-color:#fff;font-weight:600}
.filtres label{display:flex;align-items:center;gap:10px;color:var(--mut);font-size:14.5px}.filtres select{height:40px;padding:0 10px;border-radius:12px;border:1px solid rgba(255,255,255,.14);background:#141418;color:#fff;font:inherit;font-size:16px}
.aide{color:var(--mut);font-size:14px;margin:8px 0 10px}
.vers{border:1px solid var(--line);border-radius:20px;background:var(--card);overflow:hidden}.gen h4{color:#fff;font-size:1.05rem;margin:22px 0 10px}
.ver+.ver{border-top:1px solid var(--line)}.ver summary{display:flex;gap:14px;align-items:flex-start;padding:15px 16px;cursor:pointer;list-style:none}.ver summary::-webkit-details-marker{display:none}
.ver summary:hover{background:rgba(255,255,255,.025)}.ver summary:focus-visible,.chips button:focus-visible,.ong:focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
.v-txt{flex:1;min-width:0;display:flex;flex-direction:column}.v-nom{color:#fff;font-weight:650;font-size:16.5px;line-height:1.35}.v-nom em{font-style:normal;font-weight:400;color:var(--mut);white-space:nowrap}
.viser{display:inline-block;margin-left:8px;padding:1px 9px;border-radius:999px;background:#4ade80;color:#06210f;font-size:12px;font-weight:700;vertical-align:2px}
.v-meta{color:var(--mut);font-size:13.5px}.v-meta b{font-weight:600}.ok>summary .v-meta b,.leg b.ok{color:#4ade80}.moy>summary .v-meta b,.leg b.moy{color:#fbbf24}.ko>summary .v-meta b,.leg b.ko{color:#f87171}.leg b.na{color:var(--fg)}
.v-dit{color:var(--fg);font-size:15px;line-height:1.5;margin-top:4px;max-width:78ch}.chev{flex:none;width:20px;height:20px;margin-top:5px;fill:none;stroke:var(--dim);stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;transition:transform .2s}.ver[open] .chev{transform:rotate(180deg)}
.v-corps{padding:12px 16px 20px 60px}.preuve{margin:0 0 14px;color:var(--fg)}.preuve b{color:#fff}
.pts{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,290px),1fr));gap:18px 28px}
.pts b{color:#fff}.pts p{margin:2px 0 0;font-size:14.5px;line-height:1.5;color:var(--fg)}.pts .quoi{color:var(--mut)}.pts .test{margin-top:6px}.pts .test span{color:var(--acc);font-weight:600}
.v-src{display:flex;flex-wrap:wrap;gap:6px 20px;margin:16px 0 0;font-size:13.5px;color:var(--mut)}.v-src a{color:var(--acc);font-weight:600;text-decoration:none}.v-src .niv b{color:var(--fg)}.v-src .niv::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:7px;background:#7d8590}.v-src .niv.solide::before{background:#3ecf7a}.v-src .niv.simple::before{background:#ffb224}.v-src .ref a{color:var(--mut);font-weight:400}
.rien{padding:18px 16px;margin:0;color:var(--mut)}.choix .leg{margin-top:14px;max-width:110ch}.bilan{gap:14px}
@media (max-width:640px){.duo{grid-template-columns:1fr}.v-corps{padding-left:16px}.ver summary{padding:14px 12px;gap:12px}.onglets{flex-wrap:nowrap;overflow-x:auto;margin-inline:-16px;padding:0 16px 4px;scrollbar-width:none}.ong{flex:none}.filtres{justify-content:flex-start}}
/* Chiffres publics, tableaux, outil */
.ct{display:inline-flex;align-items:center;gap:7px;font-size:12.5px;font-weight:600;color:var(--fg)}.ct::before{content:"";width:8px;height:8px;border-radius:50%;background:#71717a;flex:none}
.ct.ok::before{background:#4ade80}.ct.moy::before{background:#fbbf24}.ct.ko::before{background:#f87171}.ct.na{color:var(--dim)}
.reponse{border-left:3px solid var(--acc);padding:2px 0 2px 16px;margin:0 0 22px}.reponse b{color:var(--acc);font-size:14px}.reponse p{margin:4px 0 0;color:#fff;font-size:1.05rem;line-height:1.55}
.tab{position:relative;overflow-x:auto;border:1px solid var(--line);border-radius:16px;background:var(--card)}
.tab table{width:100%;border-collapse:collapse;font-size:14.5px}.tab.large table{min-width:680px}
.tab th,.tab td{padding:12px 14px;text-align:left;vertical-align:top;border-bottom:1px solid var(--line)}.tab tbody tr:last-child>*{border-bottom:0}
.tab thead th{color:var(--mut);font-size:12.5px;font-weight:600}.tab tbody th{color:#fff;font-weight:600}.tab td{color:var(--mut)}.tab td b{color:#fff}
.tab small{display:block;color:var(--dim);font-size:12.5px;font-weight:400;margin-top:2px}.tab a{color:inherit}.tab tbody th a{text-decoration:none}.tab tbody th a:hover{color:var(--acc)}
.tab td.bon{color:#4ade80;font-weight:600}.tab td.mauvais{color:#fbbf24;font-weight:600}
.leg{font-size:13px;color:var(--dim);margin:8px 2px 0}.leg a,.texte a,.contenu p a,.sous a{color:var(--fg);text-underline-offset:3px}
.btn.mini{padding:7px 12px;font-size:13px;border-radius:10px;color:#fff!important;box-shadow:none}
.ref{font-size:10.5px;line-height:0;margin-left:3px}.ref a{color:var(--mut);text-decoration:none;padding:0 1px}.ref a:hover{color:var(--acc)}
.sources ol{margin:12px 0 0;padding-left:22px;color:var(--dim);font-size:13.5px;columns:2;column-gap:40px}.sources li{padding:3px 0;break-inside:avoid;scroll-margin-top:96px}.sources li:target{color:#fff}.sources a{color:var(--mut)}.sources a:hover{color:#fff}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.bref{display:grid;grid-template-columns:repeat(3,1fr);gap:0;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.bref div{display:flex;flex-direction:column;gap:2px;padding:16px 18px 16px 0}.bref div+div{border-left:1px solid var(--line);padding-left:18px}
.bref small{color:var(--acc);font-size:13px;font-weight:600}.bref b{color:#fff;font-size:17px;line-height:1.25}.bref span{color:var(--mut);font-size:14px}
.bloc.serre{margin:34px 0 0}.bloc.serre .h-sec{margin-bottom:14px}.texte{max-width:820px}.texte p{color:var(--mut)}.texte p b{color:#fff}.texte .check{margin:14px 0}
.rang-txt .attn{font-size:14px}.rang-txt .attn b{color:#fbbf24;font-weight:600}.rang{scroll-margin-top:96px}
.outil-lien{margin:14px 0 0}.outil-lien a{color:var(--acc)!important;font-weight:600;text-decoration:none}.outil-lien a:hover{text-decoration:underline}
.outil-form{display:grid;grid-template-columns:2fr 1fr 1fr 1fr auto;gap:12px;align-items:end;padding:18px;border-radius:20px;background:var(--card);border:1px solid var(--line);margin-top:8px}
.outil-form label{display:flex;flex-direction:column;gap:6px;font-size:13px;color:var(--mut);min-width:0}
.outil-form select,.outil-form input{width:100%;height:46px;padding:0 12px;border-radius:12px;border:1px solid rgba(255,255,255,.14);background:#141418;color:#fff;font:inherit;font-size:16px}
.outil-form select:focus-visible,.outil-form input:focus-visible{outline:2px solid var(--acc);outline-offset:1px}.outil-form .btn{height:46px;border:0;font:inherit;font-weight:600;cursor:pointer;justify-content:center}
.resultat{margin-top:14px;padding:20px;border-radius:20px;border:1px solid var(--line);background:var(--card);scroll-margin:96px}
.resultat.ko{border-color:rgba(248,113,113,.4);background:rgba(248,113,113,.06)}.resultat.moy{border-color:rgba(251,191,36,.4);background:rgba(251,191,36,.06)}.resultat.ok{border-color:rgba(74,222,128,.4);background:rgba(74,222,128,.06)}
.r-t{margin:0;color:#fff;font-size:1.35rem;font-weight:700;line-height:1.2}.r-s{margin:4px 0 14px;color:var(--mut)}
.resultat ul{list-style:none;margin:0;padding:0;display:grid;gap:12px}.resultat li b{display:block;color:#fff;font-size:14.5px}.resultat li span{color:var(--mut)}
.mots{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr));gap:14px}
.mot{padding:20px;border-radius:20px;background:var(--card);border:1px solid var(--line);scroll-margin-top:96px}.mot h2{margin:0 0 2px;font-size:1.2rem}.mot .cat{color:var(--dim);letter-spacing:0;text-transform:none;font-size:13px;margin:0 0 10px}
.mot p{margin:0 0 12px;color:var(--mut)}.mot dl{margin:0}.mot dt{color:#fff;font-weight:600;font-size:14px}.mot dd{margin:1px 0 10px;color:var(--mut);font-size:14.5px}
.etapes{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:14px;margin-top:20px}
.etape{padding:20px;border-radius:20px;background:var(--card);border:1px solid var(--line)}.etape h2{margin:0 0 10px;font-size:1.2rem}.etape ul{list-style:none;margin:0;padding:0}
.etape label{display:flex;gap:12px;padding:9px 0;cursor:pointer;color:var(--fg)}.etape input{flex:none;width:20px;height:20px;margin:3px 0 0;accent-color:#ff5b1f}.etape input:checked+span{color:var(--dim);text-decoration:line-through}
.hero-cl .btn{border:0;font:inherit;font-weight:600;cursor:pointer}
@media (max-width:900px){.outil-form{grid-template-columns:1fr 1fr}.outil-form label:first-child,.outil-form .btn{grid-column:1/-1}.sources ol{columns:1}}
@media (max-width:640px){.tab.large table{min-width:0;font-size:13.5px}.tab th,.tab td{padding:11px 10px}.tab.comp th:last-child,.tab.comp td:last-child{display:none}
  .empile thead{display:none}.empile table,.empile tbody,.empile tr,.empile th,.empile td{display:block}.empile tr{padding:14px;border-bottom:1px solid var(--line)}.empile tr:last-child{border-bottom:0}
  .empile tbody th,.empile td{border:0!important;padding:0 0 8px}.empile tbody th{font-size:16px}.empile td::before{content:attr(data-l);display:block;color:#fff;font-weight:600;font-size:13px}
  .bref{grid-template-columns:1fr}.bref div,.bref div+div{border-left:0;padding:12px 0}.bref div+div{border-top:1px solid var(--line)}.outil-form label:nth-of-type(4){grid-column:1/-1}}
@media print{body{background:#fff;color:#000}.lbo-cont,.lbo-spot,.halo,.fil,.pied,.bloc,.actions,.lead,.kicker{display:none!important}.etapes{display:block}.etape{border:0;padding:0;break-inside:avoid}.etape h2,h1,h1 span,.etape label{color:#000}.etape label{padding:3px 0}}
/* Classements */
.hero-cl{padding:8px 0 10px;max-width:860px}.crit{margin-top:4px}
.classement{list-style:none;padding:0;margin:30px 0 0;display:grid;gap:14px}
.rang{display:grid;grid-template-columns:54px 230px minmax(0,1fr) auto;gap:20px;align-items:center;padding:16px 20px;border-radius:22px;background:var(--card);border:1px solid var(--line)}
.rang:hover{border-color:color-mix(in srgb,var(--c) 45%,transparent)}
.num{font-size:34px;font-weight:700;letter-spacing:-.04em;background:linear-gradient(180deg,#fff,#71717a);-webkit-background-clip:text;background-clip:text;color:transparent;text-align:center}
.rang-vis{border-radius:14px}
.rang-txt h2{margin:0 0 4px;font-size:1.3rem}.rang-txt h2 a{text-decoration:none}.rang-txt h2 a:hover{color:var(--acc)}
.rang-txt p{margin:2px 0;color:var(--mut);font-size:15px}.version b{color:#fff;font-weight:600}
.rang-act{display:flex;flex-direction:column;align-items:flex-end;gap:2px}
.pied{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:28px;padding-top:36px!important;padding-bottom:40px!important;margin-top:40px!important;border-top:1px solid var(--line);color:var(--dim);font-size:14px}
.pied a{display:block;color:var(--mut);text-decoration:none;padding:3px 0}.pied a:hover{color:#fff}
.brand-pied{color:#fff;font-weight:600;font-size:16px;margin:0 0 6px}.titre-pied{color:#fff;font-weight:600;margin:0 0 6px}
@media (max-width:900px){
  .hero-guide,.hero-mod,.grille-art,.deux{grid-template-columns:1fr}
  .vitrine{display:none}.hero-vis{order:-1;width:100%;max-width:560px;margin:0 auto;padding:0}.hero-vis::before{inset:0}
  .cote{position:static}.pied{grid-template-columns:1fr}
  .rang{grid-template-columns:40px minmax(0,1fr);gap:12px;padding:14px}
  .rang-vis{grid-column:2;max-width:100%}.rang-txt{grid-column:1/-1}.rang-act{grid-column:1/-1;align-items:flex-start;flex-direction:row;gap:14px}
  .num{font-size:26px}
}
@media (max-width:560px){.tuiles{grid-template-columns:1fr 1fr}.tuiles .large{grid-column:1/-1}.hide-sm{display:none}}
"""


def page_credits() -> str:
    chemin = "/guide/credits-photos"
    titre = "Crédits photos du guide d'achat"
    desc = "Auteurs et licences des photos de voitures utilisées dans le guide d'achat La Bonne Occaz (Wikimedia Commons)."
    fil_html, fil_ld = fil(("Guide d'achat", "/guide/"), ("Crédits photos", None))
    lignes = "".join(f'<li>{photo(k, p["titre"], "ph-cred")}<div><b>{e(p["titre"].rsplit(".", 1)[0])}</b>'
                     f'<p>Auteur : {e(p["auteur"])} · Licence : <a href="{e(p["licence_url"])}" rel="noopener license">{e(p["licence"])}</a> · '
                     f'<a href="{e(p["page"])}" rel="noopener">Voir sur Wikimedia Commons</a></p></div></li>' for k, p in PHOTOS.items())
    corps = f"""
    {fil_html}
    <section class="hero-cl"><p class="kicker">Crédits</p><h1>Crédits photos</h1>
      <p class="lead">Les photos du guide proviennent de Wikimedia Commons et sont publiées sous licence libre Creative Commons
      par leurs auteurs, que nous remercions. Elles sont affichées sans modification. Les marques et modèles cités appartiennent
      à leurs constructeurs ; La Bonne Occaz n'est affilié à aucun d'eux.</p></section>
    <ul class="credits">{lignes}</ul>
"""
    return page(chemin, titre, desc, corps, [fil_ld]).replace('<meta name="viewport"', '<meta name="robots" content="noindex, follow" />\n  <meta name="viewport"')


def main() -> None:
    controle()
    SORTIE.mkdir(parents=True, exist_ok=True)
    (SORTIE / "guide.css").write_text(CSS.strip() + "\n" + ENTETE_CSS.strip() + "\n", encoding="utf-8")
    (SORTIE / "index.html").write_text(page_index(), encoding="utf-8")
    for m in MODELES:
        (SORTIE / f"{m['slug']}.html").write_text(page_modele(m), encoding="utf-8")
    for c in CLASSEMENTS:
        (SORTIE / f"{c['slug']}.html").write_text(page_classement(c), encoding="utf-8")
    (SORTIE / "credits-photos.html").write_text(page_credits(), encoding="utf-8")
    (SORTIE / "moteurs-a-eviter.html").write_text(page_moteurs(), encoding="utf-8")
    (SORTIE / "acheter-voiture-occasion.html").write_text(page_achat(), encoding="utf-8")
    print(f"{len(MODELES) + len(CLASSEMENTS) + 4} pages écrites dans {SORTIE}")


if __name__ == "__main__":
    main()
