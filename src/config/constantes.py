"""
Module : constantes.py

Description : Ce module centralise les constantes utilisées dans le projet
              AudioMetaTool, notamment les extensions des fichiers audio,
              les dossiers de test, les paramètres du lecteur audio
              et les adresses des services API externes.

              Il fournit également une fonction utilitaire permettant de
              localiser le dossier de musique de test.

Historique des versions :
    - 1.0 : Création du module et définition des constantes initiales.
    - 1.1 : Ajout des constantes de dossiers de musique et de la fonction
            trouver_dossier_musique().
    - 1.2 : Suppression de la constante FICHIERS_AUDIO et ajout des
            constantes NOM_PLAYLIST_DEFAUT, NOM_PLAYLIST_TEST_AVANCEMENT
            et TIMEOUT_ARRET_AUDIO.
    - 1.3 : Ajout des constantes utilisées par les services API externes
            MusicBrainz, Cover Art Archive et LRCLIB.

Auteurs : Alexandre BURIN, Nassim BERRANDOU, Ammari Menaouer
Version : 1.3
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/config/constantes.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
from pathlib import Path

# Formats audio disponibles
EXTENSIONS_AUTORISES: tuple[str, str] = (".mp3", ".flac")

# Dossier de musique non versionné utilisé pour les tests
DOSSIER_MUSIQUE_TEST: Path = Path("musique_test").resolve()

# Dossier contenant les fichiers audio de test versionnés
DOSSIER_MUSIQUE_FALLBACK_TEST: Path = Path(".").resolve()

# Fréquence de rafraîchissement du lecteur audio en Hz
FREQUENCE_RAFRAICHISSEMENT: int = 10

# Nom par défaut de la playlist générée
NOM_PLAYLIST_DEFAUT: str = "playlist/default_playlist.xspf"

# Chemin par défaut de la playlist générée
CHEMIN_PLAYLIST_DEFAUT: str = "default_playlist.xspf"

# Dossier par défaut pour la lecture des fichiers audio
DOSSIER_PLAYLIST_DEFAUT: Path = Path("./").resolve()

# Nom de la playlist générée pour le point d'avancement
NOM_PLAYLIST_TEST_AVANCEMENT: str = "playlist/test_demo.xspf"

# Taille du fichier en Mo
TAILLE_FICHIER_MO: int = 1_000_000

# Fichier pour le test des classes
FICHIER_TEST_CLASSES: str = "csv/tests_classes.csv"

# Délai maximal pour l'arrêt du thread audio en secondes
TIMEOUT_ARRET_AUDIO: int = 2

# Délai pour la lecture audio en secondes
TIMEOUT_LECTURE_AUDIO: float | int = 0.2

# Fichier contenant la description de l'interface CLI
FICHIER_DESCRIPTION_CLI: Path = Path("./rsc/description_cli.txt")

# Fichier contenant les exemples de commandes
FICHIER_EXEMPLE_GUI: Path = Path("./rsc/exemples_cli.txt")

# Adresse de l'API MusicBrainz pour la recherche des albums
URL_MUSICBRAINZ: str = "https://musicbrainz.org/ws/2/recording"

# Adresse de Cover Art Archive pour la recherche des pochettes
URL_COVER_ART: str = "https://coverartarchive.org/release"

# Adresse de l'API LRCLIB pour la recherche des paroles
URL_LRCLIB: str = "https://lrclib.net/api/get"

# Délai maximal d'une requête API en secondes
TIMEOUT_API: int = 10

# Taille maximale d'une réponse API en octets (5 Mo)
TAILLE_MAX_REPONSE_API: int = 5 * 1024 * 1024

# Nom complet de la balise racine d'une playlist XSPF (namespace + nom de balise)
TAG_DEFAUT_PLAYLIST: str = "{http://xspf.org/ns/0/}playlist"

# Noms des machines locales
LISTE_MACHINES_NON_DISTANTES: tuple = ("", "localhost")

# Noms des tags pour afficher les albums
LISTE_TAGS_API_EXTRACT: tuple = ("date", "country", "status")

def trouver_dossier_musique() -> Path:
    """
    Trouve le dossier contenant les fichiers audio à utiliser.

    Priorité :
        1. musique_test/ (fichiers audio non versionnés)
        2. src/tests_auto/ (fichiers audio de test versionnés)

    :return: Chemin du dossier à utiliser.

    Signature documentaire :
    Arguments :
        Aucun argument explicite.
    Retour : Path.
    """
    if DOSSIER_MUSIQUE_TEST.is_dir():
        return DOSSIER_MUSIQUE_TEST

    return DOSSIER_MUSIQUE_FALLBACK_TEST
