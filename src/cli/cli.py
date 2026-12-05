"""
Module : cli.py

Description : Ce module définit la classe InterfaceCLI permettant
              d'utiliser AudioMetaTool en mode console.
              Elle permet d'extraire les métadonnées d'un fichier audio,
              d'explorer un dossier, de construire et sauvegarder une
              playlist XSPF et de lire les pistes audio.

Historique des versions :
    - 1.0 : Création de l'interface en ligne de commande.
    - 1.1 : Séparation des fonctionnalités en méthodes et ajout
            de la documentation.
    - 1.2 : Centralisation de la vérification des extensions des fichiers
            et amélioration de la gestion des arguments et des commandes.
    - 1.3 : Ajout des commandes pour lire une playlist XSPF et afficher les
            métadonnées d'un album

Auteurs : Burin Alexandre, Ammari Menaouer
Version : 1.3
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/cli/cli.py
Exécution : python -m src.cli.cli
"""

# Importation des modules
import sys
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname
import xml.etree.ElementTree as ET

from src.config.constantes import TAG_DEFAUT_PLAYLIST, LISTE_MACHINES_NON_DISTANTES, LISTE_TAGS_API_EXTRACT
from src.library.traitement.EditeurMetadonnees import EditeurMetadonnees
from src.library.traitement.RechercheAPI import RechercheAPI
from src.library.donnees.MetadonneesAudio import MetadonneesAudio

from argparse import ArgumentParser, Namespace, RawDescriptionHelpFormatter

from src.config.constantes import NOM_PLAYLIST_DEFAUT, CHEMIN_PLAYLIST_DEFAUT, DOSSIER_PLAYLIST_DEFAUT, \
    EXTENSIONS_AUTORISES, FICHIER_EXEMPLE_GUI, FICHIER_DESCRIPTION_CLI, TIMEOUT_LECTURE_AUDIO
from src.library.utilitaires.outils import lire_fichier
from src.library.donnees.PisteAudio import PisteAudio
from src.library.donnees.PlaylistAudioXSPF import PlaylistAudioXSPF
from src.library.traitement.LecteurAudio import LecteurAudio
from src.library.traitement.SerialiseurXSPF import SerialiseurXSPF
from src.library.traitement.PisteAudioBuilder import PisteAudioBuilder
from src.library.traitement.PlaylistAudioXSPFBuilder import PlaylistAudioXSPFBuilder

class InterfaceCLI:
    """
    Gère l'interface utilisateur en ligne de commandes.

    Cette classe permet d'analyser des fichiers audio, d'explorer des
    dossiers, de lire des fichiers audio et de modifier leurs tags
    à partir d'arguments fournis dans le terminal.

    Attributs de classe déclarés :
        NAMESPACE : dict[str, str]
    Attributs d’instance affectés dans la classe :
        _parser : ArgumentParser
        _builderPisteAudio : PisteAudioBuilder
        _builderPlaylist : PlaylistAudioXSPFBuilder
        _lecteur : LecteurAudio
    Prototypes déclarés :
        __init__(self) -> None
        _set_arguments(self) -> None
        _analyser(self, fichier: Path) -> None
        _explorer(self, dossier: Path, output: Path | None) -> None
        _jouer(self, chemin: Path) -> None
        _jouer_playlist(self, fichier: Path) -> None
        _afficher_album(self, fichier: Path) -> None
        _modifier_tags(self, args: Namespace) -> None
        _verifier_extension_fichier(self, chemin: Path) -> None
        executer(self, arguments: list[str] | None=None) -> int
    """

    NAMESPACE = {"x": "http://xspf.org/ns/0/"}

    def __init__(self) -> None:
        """
        Initialise l'interface en ligne de commandes.

        Configure le parseur d'arguments, initialise les builders
        nécessaires à l'analyse audio et à la création de playlists,
        puis définit les arguments disponibles.

        :return: None

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        # Initialisation du parseur
        self._parser: ArgumentParser = ArgumentParser(
            description=lire_fichier(str(FICHIER_DESCRIPTION_CLI)),
            formatter_class=RawDescriptionHelpFormatter,
            epilog = lire_fichier(str(FICHIER_EXEMPLE_GUI))
        )

        # Initialisation des builders
        self._builderPisteAudio: PisteAudioBuilder = PisteAudioBuilder()
        self._builderPlaylist: PlaylistAudioXSPFBuilder = PlaylistAudioXSPFBuilder(
            nom=NOM_PLAYLIST_DEFAUT,
            chemin_playlist=CHEMIN_PLAYLIST_DEFAUT,
            dossier=DOSSIER_PLAYLIST_DEFAUT
        )

        # Initialisation du lecteur
        self._lecteur: LecteurAudio

        # Initialise les arguments disponibles
        self._set_arguments()

    def _set_arguments(self) -> None:
        """
        Définit les arguments disponibles dans l'interface CLI.

        Configure les arguments permettant d'analyser un fichier audio,
        d'explorer un dossier, de lire un fichier ou de créer une playlist XSPF
        Les arguments principaux sont mutuellement exclusifs.

        :return: None

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        # Création d'un groupe d'arguments
        groupe = self._parser.add_mutually_exclusive_group(required=True)

        # Argument pour analyser un fichier audio
        groupe.add_argument("-f", "--file", type=Path,
                            help="Analyse un fichier audio de type MP3 ou FLAC")

        # Argument pour explorer un dossier et afficher les métadonnées des fichiers audio
        groupe.add_argument("-d", "--directory", type=Path,
                            help="Explorer un dossier et analyse les fichiers audios MP3 ou FLAC")

        # Argument pour la lecture d'un fichier audio ou d'une playlist
        groupe.add_argument("-p", "--play", type=Path,
                            help="Lire un fichier audio")

        # Argument pour afficher les informations et les paroles de l'album
        groupe.add_argument("--album", type=Path, help="Informations et paroles de l’album")

        # Argument pour modifier les tags du fichier
        groupe.add_argument("--modifier", type=Path, help="Modifier les tags du fichier")

        # Argument pour selectionner le tag à modifier
        self._parser.add_argument(
            "--tag",
            action="append",
            default=[],
            metavar="CLE=VALEUR",
            help="Tag à modifier (title, artist, album, genre, date, tracknumber, albumartist, composer)"
        )

        # Argument pour créer une playlist au format XSPF
        self._parser.add_argument("-o", "--output", type=Path,
                                  help="Fichier de playlist XSPF de sortie")

    def _analyser(self, fichier: Path) -> None:
        """
        Affiche les métadonnées d'une piste audio.

        Utilise PisteAudioBuilder pour construire une piste audio à partir
        du fichier indiqué, puis affiche ses métadonnées.

        :param fichier: Chemin du fichier audio à analyser.
        :return: None

        Signature documentaire :
        Arguments :
            fichier : Path
        Retour : None.
        """
        # Attribution du fichier en cours
        self._builderPisteAudio.fichier = fichier

        # Création de la piste audio avec les métadonnées
        piste: PisteAudio = self._builderPisteAudio.construire()

        # Affichage des métadonnées
        print(piste)

    def _explorer(self, dossier: Path, output: Path | None) -> None:
        """
        Explore un dossier et affiche les informations de la playlist créée.

        Utilise PlaylistAudioXSPFBuilder pour rechercher les fichiers audio
        et construire une playlist. Si un fichier de sortie est indiqué,
        on vérifie son extension puis enregistre la playlist au format XSPF
        si demandé.

        :param dossier: Chemin du dossier à explorer.
        :param output: Chemin du fichier XSPF de sortie, ou None si aucun
                       fichier ne doit être créé.
        :return: None
        :raises ValueError: Si le fichier de sortie ne possède pas
                            l'extension '.xspf'.

        Signature documentaire :
        Arguments :
            dossier : Path
            output : Path | None
        Retour : None.
        """
        # Création de la playlist
        if output is None:
            output: Path = Path(CHEMIN_PLAYLIST_DEFAUT)
        self._builderPlaylist = PlaylistAudioXSPFBuilder(dossier=dossier, nom=output.stem, chemin_playlist=str(output))
        self._builderPlaylist.dossier = dossier

        # Vérification du fichier de sortie
        if output is not None:
            if output.suffix.lower() != ".xspf":
                raise ValueError("Extension .xspf obligatoire")
            self._builderPlaylist.nom = output.stem
            self._builderPlaylist.chemin_playlist = str(output)

        # Création de la playlist
        playlist: PlaylistAudioXSPF = self._builderPlaylist.construire()

        # Affichage de la playlist
        print(playlist)

        if output:
            # Enregistre la playlist
            SerialiseurXSPF().serialiser(playlist, output)
            print("Playlist enregistrée :", output.absolute())

    def _jouer(self, chemin: Path) -> None:
        """
        Lit un fichier audio.

        Initialise un lecteur audio à partir du chemin indiqué, démarre
        la lecture et attend sa fin. En cas d'interruption par l'utilisateur,
        arrête proprement la lecture et relance l'interruption.

        :param chemin: Chemin du fichier audio à lire.
        :return: None
        :raises KeyboardInterrupt: Si la lecture est interrompue par l'utilisateur.

        Signature documentaire :
        Arguments :
            chemin : Path
        Retour : None.
        """
        # Affichage des métadonnées
        self._analyser(chemin)

        # Création du lecteur
        print("Lecture en cours...")
        self._lecteur = LecteurAudio(str(chemin))

        # Lancement de la lecture
        self._lecteur.start()

        try:
            # Joue la musique tant que le cœur est actif
            while self._lecteur.is_alive():
                # Attend au maximum 200 ms la fin du thread avant de vérifier son état.
                self._lecteur.join(TIMEOUT_LECTURE_AUDIO)
        except KeyboardInterrupt:
            self._lecteur.arreter()
            self._lecteur.join()
            raise

    def _jouer_playlist(self, fichier: Path) -> None:
        """
        Lit les pistes locales XSPF dans leur ordre.

        Parcourt une playlist XSPF et traite les pistes audio locales dans leur ordre
        d'apparition. Résout les chemins relatifs et ignore les URI non prises en charge
        ainsi que les pistes dont les fichiers sont introuvables.

        :param fichier: Chemin du fichier XSPF.
        :return: None
        Signature documentaire :
        Arguments :
            fichier : Path
        Retour : None.
        """
        # Transformation du fichier en arborescence XML
        racine = ET.parse(fichier).getroot()

        # Vérification du tag racine
        if racine.tag != TAG_DEFAUT_PLAYLIST:
            raise ValueError("Playlist XSPF invalide")

        nombre = 0
        for piste in racine.findall("x:trackList/x:track", self.NAMESPACE):
            # Recherche de la balise souhaitée et décomposition
            uri = urlsplit(piste.findtext("x:location", default="", namespaces=self.NAMESPACE))

            # Vérification si c'est un fichier local
            if uri.scheme == "file" and uri.netloc in LISTE_MACHINES_NON_DISTANTES:
                chemin: Path = Path(url2pathname(uri.path))

            # Construit le chemin relatif depuis le dossier de la playlist
            elif not uri.scheme and not uri.netloc and uri.path:
                chemin: Path = fichier.parent / url2pathname(uri.path)

            # On ignore les fichiers aux formats non pris en charge
            else:
                continue

            # Vérification du fichier
            if not chemin.is_file() or chemin.suffix.lower() not in EXTENSIONS_AUTORISES:
                print("Piste inaccessible :", chemin)
                continue

            # Lecture du fichier audio
            self._jouer(chemin)
            nombre += 1

        # S'il n'y a aucune piste disponible
        if not nombre:
            raise ValueError("Aucune piste locale compatible")

    def _afficher_album(self, fichier: Path) -> None:
        """
        Affiche les détails et recherche les paroles de toutes les pistes.

        Signature documentaire :
        Arguments :
            fichier : Path
        Retour : None.
        """
        # Construction de la piste audio
        self._builderPisteAudio.fichier = fichier
        piste: PisteAudio = self._builderPisteAudio.construire()

        # Recherche de l'album complet
        api: RechercheAPI = RechercheAPI()
        resultat = api.obtenir_album_complet(piste.metadonnees)

        # Vérification du résultat
        if resultat is None:
            raise ValueError("Album introuvable ou service indisponible")

        # Extraction de l'album et des détails
        album, details = resultat["album"], resultat["details"]
        print(album["titre"])

        # Affichage des métadonnées liées à l'album
        for cle in LISTE_TAGS_API_EXTRACT:
            print(cle, ":", details.get(cle) or "Inconnu")
        print("\n")

        # Affichage des pistes de l'album
        for index, piste in enumerate(resultat["pistes"], start=1):
            print(f"Titre : {piste['titre']}")
            print(f"Numéro de piste : {piste['numero']}")
            print(f"Durée : {piste['duree']}", end="\n\n")

            metas = MetadonneesAudio(
                piste["titre"],
                piste["artiste"],
                album["album"],
                "Inconnu",
                album["annee"],
                index,
                piste["duree"],
                album["artiste"],
                "Inconnu"
            )

            print(api.rechercher_paroles(metas) or "Paroles indisponibles ou morceau instrumental.")

    def _verifier_extension_fichier(self, chemin: Path) -> None:
        """
        Vérifie que le chemin est bien un fichier et
        possède une extension audio autorisée.

        :param chemin: Chemin à vérifier.
        :return: None

        Signature documentaire :
        Arguments :
            chemin : Path
        Retour : None.
        """
        # Vérification de l'existence du fichier
        if not chemin.exists():
            raise ValueError("Le chemin n'existe pas")

        # Vérification du fichier
        if not chemin.is_file():
            raise ValueError("Le chemin indiqué n'est pas un fichier")

        # Vérification de l'extension
        extension_fichier = chemin.suffix.lower()
        if extension_fichier not in EXTENSIONS_AUTORISES:
            self._parser.error(f"Extension {extension_fichier} non valide (.mp3 et .flac sont valides)")

    def executer(self, arguments: list[str]|None = None) -> int:
        """
        Exécute la commande demandée à partir des arguments fournis.

        Analyse les arguments, vérifie leur validité puis appelle la méthode
        correspondant à l'opération demandée. Gère également les interruptions
        et les erreurs rencontrées pendant l'exécution.

        :param arguments: Liste des arguments à traiter. Si None, utilise
                          les arguments transmis au programme.
        :return: Code de retour de l'exécution (0 si succès, 1 si erreur,
                 130 si interruption).

        Signature documentaire :
        Arguments :
            arguments : list[str] | None
        Retour : int.
        """

        # Arguments par défaut
        if arguments is None:
            arguments = sys.argv[1:]

        # Vérification d'au moins un argument
        if not arguments:
            self._parser.error(
                "Paramètres invalides. Utilisez -h pour afficher "
                "les aides du programme"
            )

        # Liste des arguments
        args: Namespace = self._parser.parse_args(arguments)

        try:
            # Vérification des arguments
            if args.output and not args.directory:
                raise ValueError("-o nécessite -d")
            if args.tag and not args.modifier:
                raise ValueError("--tag nécessite --modifier")

            if args.modifier:
                # Vérification des tags et modification
                if not args.tag:
                    raise ValueError("Indiquez au moins un --tag CLE=VALEUR")
                self._modifier_tags(args)

            # Affichage de l'album
            elif args.album:
                self._afficher_album(args.album)

            # Affichage d'un fichier audio
            elif args.file:
                self._verifier_extension_fichier(args.file)
                self._analyser(args.file)

            # Affichage des fichiers du dossier
            elif args.directory:
                self._explorer(args.directory, args.output)

            else:
                # Lecture d'un fichier xspf
                if args.play.suffix.lower() == ".xspf":
                    self._jouer_playlist(args.play)

                # Lecture d'une piste audio
                else:
                    self._verifier_extension_fichier(args.play)
                    self._jouer(args.play)
            return 0
        except KeyboardInterrupt:
            print("\nProgramme interrompu")
            return 130

        except Exception as e:
            print("Erreur :", e)
            return 1

    def _modifier_tags(self, args: Namespace) -> None:
        """
        Modifie les métadonnées d'un fichier audio à partir des tags fournis
        en arguments, puis enregistre les modifications et affiche la piste.

        :param args: Arguments contenant le chemin du fichier audio et les tags à modifier.
        :return: None
        """
        # Construction de la piste audio
        self._builderPisteAudio.fichier = args.modifier
        piste = self._builderPisteAudio.construire()

        # Récupération de la liste des modifications
        modifications = dict(tag.split("=", 1) for tag in args.tag)

        # Enregistrement des métadonnées
        EditeurMetadonnees.enregistrer(piste, modifications)

        # Affichage de la piste
        print(piste)

def main() -> int:
    """
    Initialise et lance l'interface en ligne de commandes.

    :return: Code de retour de l'exécution du programme.

    Signature documentaire :
    Arguments :
        Aucun argument explicite.
    Retour : int.
    """
    cli: InterfaceCLI = InterfaceCLI()
    return cli.executer()

# Lancement du programme
if __name__ == "__main__":
    sys.exit(main())