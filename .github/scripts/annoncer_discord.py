"""Annonce une version dans le salon #announcements du Discord de la communauté, avec ses notes (français puis anglais).

Ce fichier est autonome (bibliothèque standard seulement) : il est copié dans le dépôt PUBLIC (.github/scripts/) par
release_locale.ps1, AVANT la création de la release, et c'est le workflow annonce-discord.yml de ce dépôt public qui le lance
quand la release y est publiée (les minutes de GitHub Actions y sont gratuites, et rien du programme n'y est lu : seulement le
texte de la release).

    python annoncer_discord.py          (tout vient de variables d'environnement)

  DISCORD_ANNONCES_WEBHOOK   secret : l'adresse du webhook de #announcements
  TAG, NOTES, URL, PRERELEASE   la release : son tag (v1.2.1), son texte, son adresse, "true" pour une bêta
  SITE_URL (facultatif)      https://domaine : ajoute les boutons vers le site
  DISCORD_ROLE_VERSIONS (facultatif)   identifiant du rôle « Release notifications », prévenu par l'annonce
  GITHUB_REPOSITORY, GITHUB_SHA   donnés par GitHub Actions : la bannière est lue dans ce commit du dépôt public

Le message suit l'habillage du serveur (13/11/2026) : un cadre « composants V2 » de Discord avec la bannière animée NEWS
(assets/banniere-news.gif du dépôt public, depuis le 10/12/2026 ; avant : banniere-nouveautes.png, fixe), un titre, les notes en français et en anglais, puis des boutons. Sans bannière
(fichier absent, GitHub injoignable), l'annonce part quand même, sans image.

Ne bloque JAMAIS une release : sans webhook, pour une version bêta ou si Discord ne répond pas, il le dit et sort sans erreur.
Audit de décembre 2026 (F-35) : une release n'est annoncée que si son installateur porte une signature Ed25519 valide d'une clé
du projet (CLES_PUBLIQUES, les mêmes que mise_a_jour.CLES_PUBLIQUES, figées par un test), vérifiée sur le .sha256 et le .sig de
la release, téléchargés depuis GitHub. Sinon (release publiée avec un compte ou un jeton GitHub volé, fichiers absents ou
illisibles), rien n'est envoyé : une fausse release, que les programmes et le site refusent, n'est pas annoncée à la communauté.
Le webhook est un secret : il n'est jamais affiché, ni dans les messages ni dans les erreurs.
"""
import base64
import binascii
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.request

WEBHOOK = re.compile(r"https://discord\.com/api/webhooks/[0-9]+/[A-Za-z0-9_-]+")
SITE = re.compile(r"https://[A-Za-z0-9.-]+(:[0-9]{1,5})?")
SEPARATEUR_ANGLAIS = "\n**English**\n"
# un message en composants V2 accepte 4000 caractères de texte EN TOUT : 1600 par langue laisse la place du titre et de la mention
LIMITE_DESCRIPTION = 1600
COMPOSANTS_V2 = 1 << 15
MARQUE = 0xC05CF0           # le milieu du dégradé violet -> rose, comme tous les cadres du serveur
BANNIERE = "assets/banniere-news.gif"
AGENT = "PredictionRL-annonces"

# Clés publiques du projet, les mêmes que mise_a_jour.CLES_PUBLIQUES (tests/test_annonces_discord.py le vérifie) ; la vérification
# ci-dessous est celle du site (site/serveur/app.py, ed25519_valide), en Python standard : ce script est copié tel quel dans le
# dépôt public.
CLES_PUBLIQUES = ("9e6aeb12c1ee57a9f6b3e6bf1afd61e8d94c0f6059ec9e474149af045b50b4f3",)
TAILLE_MAX_SIGNE = 2000         # le .sha256 et le .sig ne font que quelques dizaines d'octets

_P = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_D = -121665 * pow(121666, _P - 2, _P) % _P
_RACINE_DE_MOINS_UN = pow(2, (_P - 1) // 4, _P)


def _additionner(a, b):
    # deux points de la courbe, en coordonnées étendues (X, Y, Z, T)
    x1, y1, z1, t1 = a
    x2, y2, z2, t2 = b
    e1, e2 = (y1 - x1) * (y2 - x2) % _P, (y1 + x1) * (y2 + x2) % _P
    e3, e4 = t1 * 2 * _D * t2 % _P, z1 * 2 * z2 % _P
    e, f, g, h = e2 - e1, e4 - e3, e4 + e3, e2 + e1
    return e * f % _P, g * h % _P, f * g % _P, e * h % _P


def _multiplier(scalaire, point):
    resultat = (0, 1, 1, 0)     # l'élément neutre
    while scalaire > 0:
        if scalaire & 1:
            resultat = _additionner(resultat, point)
        point = _additionner(point, point)
        scalaire >>= 1
    return resultat


def _egaux(a, b):
    return (a[0] * b[2] - b[0] * a[2]) % _P == 0 and (a[1] * b[2] - b[1] * a[2]) % _P == 0


def _abscisse(y, signe):
    if y >= _P:
        return None
    x2 = (y * y - 1) * pow(_D * y * y + 1, _P - 2, _P) % _P
    if x2 == 0:
        return None if signe else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P:
        x = x * _RACINE_DE_MOINS_UN % _P
    if (x * x - x2) % _P:
        return None
    return _P - x if (x & 1) != signe else x


def _point(octets):
    y = int.from_bytes(octets, "little")
    signe, y = y >> 255, y & ((1 << 255) - 1)
    x = _abscisse(y, signe)
    return None if x is None else (x, y, 1, x * y % _P)


_GY = 4 * pow(5, _P - 2, _P) % _P
_G = (_abscisse(_GY, 0), _GY, 1, _abscisse(_GY, 0) * _GY % _P)


def ed25519_valide(cle, message, signature):
    """Vrai si `signature` (64 octets) est celle de `message` par la clé privée de `cle` (32 octets)."""
    if len(cle) != 32 or len(signature) != 64:
        return False
    a, r = _point(cle), _point(signature[:32])
    s = int.from_bytes(signature[32:], "little")
    if a is None or r is None or s >= _L:
        return False
    h = int.from_bytes(hashlib.sha512(signature[:32] + cle + message).digest(), "little") % _L
    return _egaux(_multiplier(s, _G), _additionner(r, _multiplier(h, a)))


def release_signee(env, version, ouvrir=urllib.request.urlopen):
    """Vrai si l'installateur de la release a une empreinte signée par une clé du projet (même message que le programme)."""
    depot, tag = env.get("GITHUB_REPOSITORY", "").strip(), env.get("TAG", "").strip()
    if not (re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", depot) and re.fullmatch(r"v?[0-9A-Za-z.-]+", tag)):
        return False
    nom = f"PredictionRL-Setup-{version}.exe"
    base = f"https://github.com/{depot}/releases/download/{tag}/{nom}"
    try:
        lus = []
        for suffixe in (".sha256", ".sig"):
            with ouvrir(urllib.request.Request(base + suffixe, headers={"User-Agent": AGENT}), timeout=20) as reponse:
                lus.append(reponse.read(TAILLE_MAX_SIGNE + 1).decode("ascii"))
        empreinte, signature = (lus[0].split() or [""])[0].lower(), lus[1]
        if any(len(x) > TAILLE_MAX_SIGNE for x in lus) or not re.fullmatch(r"[0-9a-f]{64}", empreinte):
            return False
        signature = base64.b64decode(signature.strip(), validate=True)
    except (urllib.error.URLError, OSError, ValueError, binascii.Error, UnicodeDecodeError):
        return False
    message = f"{nom} sha256:{empreinte}".encode("ascii")
    return any(ed25519_valide(bytes.fromhex(cle), message, signature) for cle in CLES_PUBLIQUES)


def analyser(notes):
    """Texte d'une release -> (français, anglais ou None). Le pied de page « Installateur… » (après ---) est retiré."""
    notes = (notes or "").replace("\r\n", "\n").split("\n---\n")[0].strip()
    francais, _, anglais = notes.partition(SEPARATEUR_ANGLAIS)
    return francais.strip(), anglais.strip() or None


def couper(texte, lien):
    if len(texte) <= LIMITE_DESCRIPTION:
        return texte
    suite = f"[Tout lire / Read more]({lien})" if lien else "…"
    return texte[:LIMITE_DESCRIPTION].rsplit("\n", 1)[0] + "\n…\n" + suite


def charge(version, fr, en, lien, site=None, role=None, banniere=None):
    """Le message : un cadre orange (bannière, titre, notes EN puis FR, boutons). Jamais de mention hors du rôle donné."""
    def texte(contenu):
        return {"type": 10, "content": contenu}

    def trait():
        return {"type": 14, "divider": True, "spacing": 1}

    def bouton(libelle, adresse):
        return {"type": 2, "style": 5, "label": libelle, "url": adresse}

    titre = (f"## Rokka {version} is out · est sortie\n"     # anglais puis français, comme tout le Discord (10/12/2026)
             "Updates itself once Rocket League is closed.\n"
             "Se met à jour tout seul dès que Rocket League est fermé.")
    if role:      # le rôle « Release notifications » n'est pas mentionnable par les membres : seul ce message le prévient
        titre = f"<@&{role}>\n{titre}"
    cadre = ([{"type": 12, "items": [{"media": {"url": banniere}}]}] if banniere else []) + [texte(titre)]
    if en:
        cadre += [trait(), texte("### What's new\n" + couper(en, lien))]
    cadre += [trait(), texte("### Nouveautés\n" + couper(fr, lien))]
    boutons = []
    if site:     # télécharger à la main, toutes les nouveautés, la documentation
        boutons += [bouton("Télécharger · Download", f"{site}/"), bouton("Nouveautés · What's new", f"{site}/nouveautes.html"),
                    bouton("Documentation", f"{site}/documentation.html")]
    if lien:
        boutons.append(bouton("GitHub notes · Notes GitHub", lien))
    if boutons:
        cadre.append({"type": 1, "components": boutons})
    mentions = {"parse": [], "roles": [role]} if role else {"parse": []}
    return {"flags": COMPOSANTS_V2, "components": [{"type": 17, "accent_color": MARQUE, "components": cadre}],
            "allowed_mentions": mentions}


def adresse_banniere(env, ouvrir=urllib.request.urlopen):
    """L'adresse de la bannière dans le commit de la release (dépôt public), si elle y est ; sinon None : l'annonce part sans image."""
    depot, commit = env.get("GITHUB_REPOSITORY", "").strip(), env.get("GITHUB_SHA", "").strip()
    if not (re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", depot) and re.fullmatch(r"[0-9a-f]{40}", commit)):
        return None
    adresse = f"https://raw.githubusercontent.com/{depot}/{commit}/{BANNIERE}"
    try:
        with ouvrir(urllib.request.Request(adresse, method="HEAD", headers={"User-Agent": AGENT}), timeout=10) as reponse:
            return adresse if reponse.status == 200 else None
    except (urllib.error.URLError, OSError, ValueError):
        return None


def envoyer(webhook, donnees, ouvrir=urllib.request.urlopen):
    # « with_components » : sans lui, Discord refuse les composants d'un webhook qui n'appartient pas à une application.
    # « wait » : Discord répond seulement une fois le message créé (ou refusé) ; sans lui, il a déjà répondu 204 sans que le message
    # n'apparaisse (essai du 13/11/2026)
    requete = urllib.request.Request(webhook + "?with_components=true&wait=true", data=json.dumps(donnees).encode("utf-8"), method="POST",
                                     headers={"Content-Type": "application/json", "User-Agent": AGENT})
    with ouvrir(requete, timeout=20) as reponse:
        return reponse.status


def main(env=None, ouvrir=urllib.request.urlopen):
    env = os.environ if env is None else env
    webhook = env.get("DISCORD_ANNONCES_WEBHOOK", "").strip()
    if not webhook:
        print("Annonce Discord ignorée : DISCORD_ANNONCES_WEBHOOK n'est pas défini.")
        return 0
    if not WEBHOOK.fullmatch(webhook):
        print("Annonce Discord ignorée : DISCORD_ANNONCES_WEBHOOK n'est pas une adresse de webhook Discord.")
        return 0
    version = env.get("TAG", "").strip().lstrip("v")
    if not re.fullmatch(r"[0-9]+(\.[0-9]+)*(-[0-9A-Za-z.]+)?", version):
        print("Annonce Discord ignorée : TAG n'est pas un numéro de version.")
        return 0
    if env.get("PRERELEASE", "").lower() == "true" or "-" in version:
        print(f"Annonce Discord ignorée : {version} est une version bêta.")
        return 0
    fr, en = analyser(env.get("NOTES"))
    if not fr:
        print(f"Annonce Discord ignorée : pas de notes pour {version}.")
        return 0
    if not release_signee(env, version, ouvrir):
        print(f"Annonce Discord ignorée : l'installateur de {version} n'est pas signé par la clé du projet (ou ses fichiers sont illisibles).")
        return 0
    lien = env.get("URL", "").strip()
    if not re.fullmatch(r"https://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/releases/tag/[A-Za-z0-9._-]+", lien):
        lien = None
    site = env.get("SITE_URL", "").strip().rstrip("/")
    if site and not SITE.fullmatch(site):
        print("Adresse du site ignorée dans l'annonce : SITE_URL doit être de la forme https://domaine.")
        site = None
    role = env.get("DISCORD_ROLE_VERSIONS", "").strip()
    if role and not role.isdigit():
        print("Rôle ignoré dans l'annonce : DISCORD_ROLE_VERSIONS doit être un identifiant numérique.")
        role = None
    banniere = adresse_banniere(env, ouvrir)
    if not banniere:
        print(f"Bannière introuvable ({BANNIERE}) : l'annonce part sans image.")
    try:
        envoyer(webhook, charge(version, fr, en, lien, site or None, role or None, banniere), ouvrir)
    except (urllib.error.URLError, OSError, ValueError) as e:        # jamais l'adresse du webhook dans le message
        print(f"Annonce Discord non envoyée : {type(e).__name__}.")
        return 0
    print(f"Annonce Discord envoyée pour {version}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
