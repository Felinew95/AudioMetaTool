# AudioMetaTool

<img alt="Logo AudioMetaTool" src="https://github.com/user-attachments/assets/8785fc71-e57a-495f-bcaf-9b6325e203c7" />

AudioMetaTool est une application Python permettant d'extraire, de consulter et de modifier les métadonnées des fichiers audio **MP3** et **FLAC**, de gérer des playlists au format **XSPF** (XML Shareable Playlist Format) et de lire des morceaux de musique.

Le logiciel propose une interface graphique (GUI) et une interface en ligne de commande (CLI), reposant sur une bibliothèque métier commune.

Projet réalisé dans le cadre de la mineure Python de la L3 Informatique, année universitaire 2026–2027.

## Groupe projet 2

- Nassim BERRANDOU
- Alexandre BURIN
- Menaouer AMMARI

## Membres du projet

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

### Alexandre BURIN

**Rôle principal :** modèle objet, configuration et développement de la CLI.

- Conception des classes `MetadonneesAudio`, `PisteAudio`, `PlaylistAudioXSPF` et `PochettePiste`, avec encapsulation des données, propriétés, validations et représentations textuelles.
- Mise en place de `PisteAudioBuilder` et contribution à `PlaylistAudioXSPFBuilder` avec le patron Builder.
- Centralisation de la configuration dans `src/config/constantes.py` : extensions autorisées, chemins, noms de playlists, délais et adresses des API.
- Développement des fonctions utilitaires, notamment `convertir_duree()` pour afficher les durées et `lire_fichier()` pour les ressources textuelles.
- Modification des chemins relatifs du projet et centralisation de la résolution du dossier musical avec fallback automatique.
- Gestion de l'affichage de la durée totale des playlists et conversion des durées en heures, minutes et secondes.
- Développement de l'interface en ligne de commande `InterfaceCLI` avec Menaouer AMMARI : analyse des fichiers, exploration des dossiers, génération des playlists, lecture et affichage des albums.
- Contribution au lecteur audio `LecteurAudio`, notamment avec pygame, l'exécution dans un thread et les commandes de lecture.
- Ajout des tests des classes du modèle objet, de l'extraction des métadonnées et du lecteur audio.
- Organisation des fichiers de test CSV et des playlists générées dans `src/tests_auto/`.
- Documentation des classes, méthodes et modules développés.

### Menaouer AMMARI

**Rôle principal :** extraction des métadonnées, exploration des fichiers et intégration des API externes.

- Développement de `ExplorateurAudio` pour le parcours récursif des dossiers.
- Extraction des métadonnées MP3 et FLAC avec Mutagen et récupération des pochettes intégrées.
- Contribution aux classes `PisteAudioBuilder` et `PlaylistAudioXSPFBuilder`.
- Développement du lecteur audio avec pygame, en collaboration avec Alexandre BURIN et Nassim BERRANDOU.
- Développement de l'interface en ligne de commande avec Alexandre BURIN, notamment les traitements et recherches par métadonnées.
- Développement de `RechercheAPI` : identification des albums avec MusicBrainz, récupération des pochettes avec Cover Art Archive et recherche des paroles avec LRCLIB.
- Définition des arguments `argparse`, des options de la CLI et des traitements associés aux commandes.
- Gestion des erreurs réseau et tests automatiques des recherches API avec réponses simulées.
- Documentation des modules développés.
- Création du diagramme de Gantt du projet.

La répartition détaillée des contributions est disponible dans [doc/rapport/repartition.md](doc/rapport/repartition.md).

## Fonctionnalités

### Fonctionnalités communes

- Extraction des métadonnées ID3 (MP3) et Vorbis Comment (FLAC).
- Exploration récursive des dossiers et contrôle des extensions et des types MIME.
- Consultation et modification des métadonnées avec sauvegarde dans les fichiers audio.
- Création et exportation de playlists XSPF, dont `default_playlist.xspf`.
- Lecture de morceaux et de playlists enregistrées.
- Recherche des informations d'un album et des paroles disponibles pour ses morceaux.

### Interface graphique

- Bibliothèque musicale avec recherche, miniatures et consultation des chemins des fichiers.
- Création de playlists personnalisées par glisser-déposer et réouverture des fichiers XSPF.
- Affichage et sauvegarde des pochettes intégrées.
- Recherche des pochettes manquantes sur Internet, aperçu et validation avant sauvegarde.
- Lecteur audio intégré : lecture, pause, précédent, suivant, volume et progression.
- Thèmes clair et sombre, navigation au clavier et libellés accessibles.

## Installation

### Prérequis

- Python 3.12 recommandé (environnement de développement : Python 3.12.10).
- pip.
- Une sortie audio pour la lecture et une connexion Internet pour les recherches externes.

Depuis la racine du projet, créer un environnement virtuel :

```bash
python -m venv .venv
```

Activation sous Windows (PowerShell) :

```powershell
.\.venv\Scripts\Activate.ps1
```

Activation sous Linux ou macOS :

```bash
source .venv/bin/activate
```

Installer les dépendances :

```bash
python -m pip install -r requirements.txt
```

| Bibliothèque | Utilisation                                        |
| ------------- | -------------------------------------------------- |
| mutagen (1.48.1)      | Extraction et modification des métadonnées audio |
| pygame (2.6.1)       | Lecture audio                                      |
| pandas (3.1.2)      | Exploitation des données CSV de test              |
| PyQt5 (5.15.11)       | Interface graphique                                |
| PyQt5-sip (12.15.0)    | Liaison entre Python et Qt                         |

Les versions des dépendances sont fixées dans `requirements.txt`. Toutes les commandes suivantes sont à exécuter depuis la racine du projet.

## Utilisation du GUI

```bash
python -m src.gui.main
```

1. Importer un fichier MP3/FLAC ou un dossier musical.
2. Sélectionner un morceau pour consulter ses métadonnées et sa pochette.
3. Lancer la lecture avec le lecteur intégré.
4. Créer une playlist personnalisée et y déposer les morceaux souhaités, ou sélectionner la playlist par défaut issue d'un dossier importé.
5. Enregistrer la playlist au format XSPF ou ouvrir une playlist existante.
6. Utiliser les actions du panneau de métadonnées pour modifier les tags, enregistrer une pochette ou consulter les informations de l'album.

La playlist par défaut du GUI est constituée lors de l'importation du dossier ; utiliser la commande d'enregistrement pour créer le fichier XSPF sur le disque.

## Utilisation de la CLI

Afficher l'aide :

```bash
python -m src.cli.cli -h
```

| Option                  | Description                                          |
| ----------------------- | ---------------------------------------------------- |
| `-h`, `--help`      | Afficher l'aide                                      |
| `-f`, `--file`      | Analyser un fichier audio                            |
| `-d`, `--directory` | Explorer un dossier et générer une playlist        |
| `-o`, `--output`    | Choisir le fichier XSPF de sortie (avec `-d`)      |
| `-p`, `--play`      | Lire un fichier audio ou une playlist XSPF           |
| `--modifier`          | Modifier les métadonnées d'un fichier audio        |
| `--tag CLE=VALEUR`    | Indiquer un tag à modifier (option répétable)     |
| `--album`             | Consulter les informations et les paroles d'un album |

### Exemples

Analyser un fichier :

```bash
python -m src.cli.cli -f "musique_test/Sofiane-Pamart-Medellin.flac"
```

Explorer un dossier et générer `musique_test/default_playlist.xspf` :

```bash
python -m src.cli.cli -d musique_test
```

Choisir le nom de la playlist :

```bash
python -m src.cli.cli -d musique_test -o ma_playlist.xspf
```

Lire un morceau ou une playlist :

```bash
python -m src.cli.cli -p "musique_test/Sofiane-Pamart-Medellin.flac"
python -m src.cli.cli -p musique_test/default_playlist.xspf
```

Modifier les tags (utiliser de préférence une copie du fichier original) :

```bash
python -m src.cli.cli --modifier "musique_test/Sofiane-Pamart-Medellin.flac" --tag "album=PLANET" --tag "artist=Sofiane Pamart"
```

Clés acceptées : `title`, `artist`, `album`, `genre`, `date`, `tracknumber`, `albumartist`, `composer`.

Consulter les informations et les paroles d'un album :

```bash
python -m src.cli.cli --album "musique_test/Sofiane-Pamart-Medellin.flac"
```

Les actions principales sont mutuellement exclusives. La lecture en CLI peut être interrompue avec Ctrl+C.

## Architecture du projet

```text
AudioMetaTool/
├── doc/
│   ├── demonstration/       # Vidéo de démonstration
│   ├── diaporama/           # Support de soutenance
│   ├── documentation/       # Documentation technique
│   └── rapport/             # Documents du projet
├── musique_test/            # Fichiers audio de test
├── src/
│   ├── config/              # Constantes de configuration
│   ├── library/
│   │   ├── donnees/         # Modèle objet
│   │   ├── traitement/      # Services métier
│   │   └── utilitaires/     # Fonctions utilitaires
│   ├── cli/                 # Interface en ligne de commande
│   ├── gui/
│   │   ├── dialogues/       # Boîtes de dialogue
│   │   ├── widgets/         # Composants graphiques
│   │   ├── styles/          # Thèmes QSS
│   │   └── icones/          # Icônes SVG
│   └── tests_auto/          # Tests et données de test
├── LICENSE                 # Licence GNU GPL v3
├── requirements.txt
└── README.md
```

Le modèle objet repose notamment sur `PisteAudio`, `MetadonneesAudio`, `PochettePiste` et `PlaylistAudioXSPF`. Les classes de traitement assurent l'exploration, la construction des objets audio et playlists, la sérialisation XML, la lecture, l'édition des tags et les recherches externes. Les interfaces GUI et CLI exploitent ces services communs.

## Tests

Les scripts de test se trouvent dans `src/tests_auto/`. Ils peuvent être lancés individuellement depuis la racine :

```bash
python -m src.tests_auto.tests_classes
python -m src.tests_auto.test_extraction_metas
python -m src.tests_auto.test_serialisation_xspf
python -m src.tests_auto.test_playlist_reelle
python -m src.tests_auto.test_lecteur_audio
python -m unittest src.tests_auto.test_recherche_api
```

| Script                         | Objet du test                                         |
| ------------------------------ | ----------------------------------------------------- |
| `tests_classes.py`           | Classes du modèle objet                              |
| `test_extraction_metas.py`   | Extraction des métadonnées                          |
| `test_serialisation_xspf.py` | Sérialisation XSPF à partir de données CSV         |
| `test_playlist_reelle.py`    | Construction de playlists à partir de fichiers audio |
| `test_lecteur_audio.py`      | Lecture audio                                         |
| `test_recherche_api.py`      | Recherches API avec réponses simulées               |

Certains tests nécessitent les fichiers audio de test et une sortie audio fonctionnelle. Les tests de lecture peuvent nécessiter une interaction de l'utilisateur.

### Validation XSPF

Les playlists utilisent le standard XSPF. Pour vérifier un fichier généré, utiliser le [validateur XSPF](https://validator.xspf.org/), en y soumettant le contenu du fichier XML.

Les playlists contenant des chemins absolus doivent être régénérées si les fichiers audio sont déplacés vers une autre machine.

## Services et ressources externes

- [MusicBrainz](https://musicbrainz.org/) : identification et informations des albums.
- [Cover Art Archive](https://coverartarchive.org/) : récupération des pochettes.
- [LRCLIB](https://lrclib.net/) : recherche des paroles.
- [Lucide](https://lucide.dev/) : icônes SVG et inspiration graphique. Licences ISC et MIT : [fichier de licence](src/gui/icones/LICENSE.txt).

La disponibilité et l'exhaustivité des résultats dépendent des services externes et des métadonnées des fichiers. Les paroles peuvent être indisponibles, notamment pour les morceaux instrumentaux.

## Documentation et licence

Les documents du projet sont organisés dans le dossier `doc/`. Les modules, classes et méthodes sont documentés dans le code source.

La documentation technique générée avec Doxygen est destinée au dossier `doc/documentation/`.

## Licence

AudioMetaTool est distribué sous licence **GNU General Public License v3.0 (GPL-3.0-only)**. Le texte intégral de la licence figure dans le fichier [LICENSE](LICENSE).

Les ressources et bibliothèques externes restent soumises à leurs licences respectives.
