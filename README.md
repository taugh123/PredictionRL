<p align="center"><img src="assets/icone.png" width="96" alt=""></p>

# Rokka

> Rokka s'appelait **Prediction RL** jusqu'à la version 1.4.0 : même programme, mêmes réglages, mêmes données.

**Français** · [English](README.en.md)

**Ta probabilité de gagner, en direct, dans Rocket League.** Gratuit, sans compte, sans publicité.

Au coup d'envoi de chaque partie classée, Rokka lit les joueurs du match et calcule ta chance de victoire
à partir de ton historique (ta forme du jour, et celle des joueurs déjà croisés aujourd'hui). Pendant le match, la proba évolue avec le score et le chrono, affichée par-dessus le
jeu. À la fin, le résultat est noté tout seul et le modèle apprend de tes games.

> Projet de fan non officiel, **non affilié à Psyonix ni à Epic Games**. Il utilise la
> [Stats API officielle](https://www.rocketleague.com/developer/stats-api) du jeu : rien n'est injecté dans
> Rocket League, aucun risque pour ton compte.

## Installation

1. Télécharge `Rokka-Setup-x.y.z.exe` depuis **[rokkagg.com](https://rokkagg.com)** : le site ne sert
   qu'un installateur dont la signature de l'éditeur est vérifiée. Il est aussi dans les [Releases](../../releases/latest).
   N'installe jamais un Rokka reçu par un autre chemin.
2. Lance-le. Windows peut afficher **« Windows a protégé votre ordinateur »** : le programme n'est pas signé
   (un certificat coûte de l'argent, comme pour beaucoup d'outils gratuits, BakkesMod compris). Clique sur
   **Informations complémentaires → Exécuter quand même**. Chaque installateur est fourni avec son empreinte SHA-256
   (`.sha256`) et signé par l'éditeur (`.sig`) : le programme installé refuse toute mise à jour qui ne porte pas cette signature.
3. C'est tout. Comme BakkesMod, **lance Rokka avant de jouer** (raccourci sur le Bureau ou menu
   Démarrer) : son icône apparaît à côté de l'horloge, il attend Rocket League en fond et se met à jour tout seul
   (quand le jeu est fermé). Il peut aussi démarrer avec Windows (clic droit sur l'icône).

Au premier lancement, il active la Stats API du jeu (si Rocket League était ouvert, relance-le une fois).

## Utilisation

Lance Rokka, puis une partie : rien d'autre à faire.

| | |
|---|---|
| **Icône près de l'horloge** | clic : menu ; clic droit : démarrer avec Windows, aide, copier le diagnostic, quitter. L'info-bulle dit si le jeu est détecté. Windows 11 la range d'abord dans la flèche « ^ » : glisse-la dans la barre pour la garder visible |
| **Overlay** | un anneau coupé en deux (ta part et celle d'en face) avec la proba en direct pendant les matchs et, dessous, la raison de son dernier mouvement (« +4 % Tir », « −12 % Danger de but », « Dernière minute »). Tu le poses dans l'une des 9 zones de l'écran avec le bouton « Placer » du menu (souris, ou touches 1 à 9 ; Entrée valide, Échap annule) |
| **Notifications** | une capsule en haut à gauche, qui disparaît seule : lancement, mise à jour trouvée, prête, installée |
| **F2** (F3 si BakkesMod est installé) | menu : **Match** (joueurs, forme du jour, pourquoi ; dès le coup d'envoi, le tableau du match : qui a fait quoi et qui a le plus pesé), **Overlay** (place, taille, opacité, ce qui s'affiche sous l'anneau), **Prédiction** (pseudo, réactivité, modèles), **Application** (mises à jour, langue, démarrage, diagnostic) |
| **Ctrl+Maj+O** | masquer / afficher l'overlay |

**Mode d'affichage** : l'overlay et le menu s'affichent en **fenêtré** ou **plein écran fenêtré**. En plein écran
*exclusif*, Windows ne laisse aucune fenêtre passer devant le jeu : utilise alors l'overlay Steam
(**Maj+Tab** → navigateur web → `127.0.0.1:8765/overlay` → épingler la fenêtre), qui s'affiche en jeu.

Seules les parties **classées** (1v1, 2v2, 3v3) sont suivies : prédites, affichées et enregistrées. En partie non
classée, rien ne s'affiche.

Le programme est en français ou en anglais (langue de Windows, modifiable dans le menu). Les **versions bêta**
(option du menu) donnent les nouveautés en avance.

## À quel point c'est fiable ?

Honnêtement :

- **Avant le match**, le programme ne connaît pas le MMR des joueurs (tracker.gg n'est plus appelé) : tout le monde
  compte au même niveau, et seuls la forme du jour, les matchs enchaînés, ton biais perso et l'heure départagent.
  L'avant-match reste donc proche de 50 % et ne prédit guère mieux que le hasard : c'est un point de départ.
- **Pendant le match**, la proba en direct (score + temps restant) est nettement plus précise que l'avant-match.
  Elle réagit aussi aux occasions : sur un tir ou une balle frappée vers le but, elle bouge quelques secondes, puis revient
  si rien ne se passe. Pendant une vraie occasion, le chiffre de l'anneau mêle la chance de marquer dans les 3 secondes :
  à ce moment-là, ce n'est plus tout à fait une proba de gagner.
- Rocket League reste un jeu très aléatoire : à 70 %, tu perds encore 3 fois sur 10.

## Vie privée

Tout reste sur ton PC (`%APPDATA%\PredictionRL`) : historique, modèle, réglages. Aucune donnée n'est envoyée
ailleurs qu'à GitHub (vérification des mises à jour). Pas de compte, pas de télémétrie.

## Problèmes fréquents

- **Rien ne s'affiche** : es-tu en plein écran exclusif ? (voir *Mode d'affichage*). Sinon, regarde le journal :
  `%APPDATA%\PredictionRL\journal.log`.
- **« Rocket League non détecté »** après une mise à jour du jeu : le programme réactive la Stats API tout seul ;
  relance Rocket League.
- **Signaler un problème** : clic droit sur l'icône → « Copier le diagnostic », puis ouvre un
  [ticket](../../issues/new/choose) et colle-le.
- **Désinstaller** : Paramètres Windows → Applications → Rokka. Tes données restent dans
  `%APPDATA%\PredictionRL` (supprime le dossier pour tout effacer).

## Licence

Gratuit, voir [LICENSE](LICENSE). « Rocket League » est une marque de Psyonix LLC.
