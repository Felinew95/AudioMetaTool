# Répartition des rôles — AudioMetaTool

**Version :** 2.0  
**Date :** 4 décembre 2026  
**Formation :** L3 Informatique — Mineure Python, 2026–2027  
**Membres :** Nassim BERRANDOU, Alexandre BURIN, Menaouer AMMARI

## 1. Organisation du projet

AudioMetaTool repose sur une bibliothèque métier commune, une interface en ligne de commande (CLI) et une interface graphique (GUI). La répartition ci-dessous présente les contributions techniques du trinôme pour le rendu final. Les modules développés conjointement sont identifiés dans le tableau de synthèse.

## 2. Contributions individuelles

### Nassim BERRANDOU

**Rôle principal :** développement de l'interface graphique et sérialisation XSPF.

- Conception de l'interface graphique avec PyQt5 : fenêtre principale, navigation, bibliothèque musicale, panneau de métadonnées et lecteur intégré.
- Réalisation des thèmes clair et sombre, des icônes et des améliorations d'accessibilité.
- Importation des fichiers et dossiers, recherche dans la bibliothèque et affichage des emplacements.
- Gestion graphique des playlists : création, glisser-déposer, sauvegarde et réouverture des fichiers XSPF.
- Développement de `SerialiseurXSPF` : génération XML, URI des fichiers et durées en millisecondes.
- Développement de `EditeurMetadonnees` et de la boîte de dialogue de modification des tags MP3 et FLAC.
- Affichage et sauvegarde des pochettes, recherche sur Internet et validation par l'utilisateur.
- Intégration graphique des informations d'album et des paroles ; contribution à `RechercheAPI` pour la recherche directe d'albums.
- Adaptation de `LecteurAudio` aux commandes de lecture non bloquantes du GUI.
- Tests de sérialisation, de playlists réelles et contribution aux tests d'extraction.
- Harmonisation des imports, documentation du code, README et document de répartition.

**Compétences mobilisées :** programmation événementielle, PyQt5, signaux et slots, QThread, QSS, accessibilité, XML/XSPF, Mutagen, intégration des API et tests automatiques.

### Alexandre BURIN

**Rôle principal :** modèle objet, configuration et développement de la CLI.

- Conception des classes `MetadonneesAudio`, `PisteAudio`, `PlaylistAudioXSPF` et `PochettePiste`.
- Centralisation des constantes et développement des fonctions utilitaires.
- Contribution aux classes `PisteAudioBuilder` et `PlaylistAudioXSPFBuilder`.
- Développement de l'interface en ligne de commande avec Menaouer AMMARI.
- Contribution au lecteur audio `LecteurAudio`.
- Tests des classes du modèle objet, de l'extraction des métadonnées et de la lecture audio.
- Documentation des classes et des méthodes développées.

**Compétences mobilisées :** programmation orientée objet, encapsulation, propriétés, validation des données, patron Builder, argparse, lecture audio et tests unitaires.

### Menaouer AMMARI

**Rôle principal :** extraction des métadonnées, exploration des fichiers et intégration des API externes.

- Développement de `ExplorateurAudio` pour le parcours récursif des dossiers.
- Extraction des métadonnées MP3 et FLAC avec Mutagen et récupération des pochettes intégrées.
- Contribution aux classes `PisteAudioBuilder` et `PlaylistAudioXSPFBuilder`.
- Développement du lecteur audio avec pygame, en collaboration avec Alexandre BURIN et Nassim BERRANDOU.
- Développement de l'interface en ligne de commande avec Alexandre BURIN, notamment les traitements et recherches par métadonnées.
- Développement de `RechercheAPI` : identification des albums avec MusicBrainz, récupération des pochettes avec Cover Art Archive et recherche des paroles avec LRCLIB.
- Gestion des erreurs réseau et tests automatiques des recherches API avec réponses simulées.
- Documentation des modules développés.

**Compétences mobilisées :** Mutagen, pathlib, patron Builder, threading, pygame, HTTP, JSON, API web et tests avec simulation de réponses réseau.

## 3. Répartition par module

| Module | Membres impliqués |
|---|---|
| `src/config/constantes.py` | Alexandre BURIN, Nassim BERRANDOU, Menaouer AMMARI |
| `src/library/donnees/` | Alexandre BURIN |
| `src/library/utilitaires/` | Alexandre BURIN |
| `ExplorateurAudio.py` | Menaouer AMMARI |
| `PisteAudioBuilder.py` | Menaouer AMMARI, Alexandre BURIN |
| `PlaylistAudioXSPFBuilder.py` | Menaouer AMMARI, Alexandre BURIN |
| `SerialiseurXSPF.py` | Nassim BERRANDOU |
| `EditeurMetadonnees.py` | Nassim BERRANDOU |
| `LecteurAudio.py` | Menaouer AMMARI, Alexandre BURIN, Nassim BERRANDOU |
| `RechercheAPI.py` | Menaouer AMMARI, Nassim BERRANDOU |
| `src/cli/` | Alexandre BURIN, Menaouer AMMARI |
| `src/gui/` | Nassim BERRANDOU |
| `src/tests_auto/` | Les trois membres |
| `README.md`, `doc/rapport/repartition.md` | Nassim BERRANDOU |

## 4. Répartition des tests

| Fichier | Membres impliqués |
|---|---|
| `tests_classes.py` | Alexandre BURIN |
| `test_extraction_metas.py` | Alexandre BURIN, Nassim BERRANDOU |
| `test_lecteur_audio.py` | Alexandre BURIN |
| `test_serialisation_xspf.py` | Nassim BERRANDOU |
| `test_playlist_reelle.py` | Nassim BERRANDOU |
| `test_recherche_api.py` | Menaouer AMMARI |
| `test_demo_avancement.py` | Nassim BERRANDOU |

## 5. Travail collectif

Le travail est organisé autour d'un dépôt GitHub partagé, de réunions hebdomadaires, d'un groupe Discord et d'un diagramme de Gantt. L'intégration des modules, la validation finale du logiciel et la préparation des livrables (rapport, documentation générée, vidéo de démonstration et diaporama) relèvent du trinôme.

Cette répartition identifie les contributions techniques et ne constitue pas une attestation de réussite de l'ensemble des tests ni d'achèvement des livrables.
