"""
Module : FenetrePrincipale.py

Description :
    Ce module définit la classe FenetrePrincipale, qui permet de
    représenter et d'organiser l'interface graphique d'AudioMetaTool.

    La fenêtre principale est composée de quatre zones :
        - la barre latérale de navigation
        - la bibliothèque musicale
        - le panneau des métadonnées
        - le lecteur audio

    Les différentes zones sont organisées à l'aide de gestionnaires
    de disposition permettant le redimensionnement de l'interface.

Historique des versions :
    - 1.0 : Création de la fenêtre principale et organisation
            des différentes zones de l'interface graphique.
    - 1.1 : Ajout de la gestion des thèmes clair et sombre.
    - 1.2 : Intégration de la barre latérale et gestion
        des signaux de navigation et de changement de thème.
    - 1.3 : Intégration de la bibliothèque musicale
        et de la recherche des morceaux.
    - 1.4 : Intégration du panneau de métadonnées et des pochettes.
    - 1.5 : Intégration du lecteur audio et gestion de la lecture
        des morceaux sélectionnés.

    - 1.6 (04/12/2026) : Gestion des playlists et du glisser-déposer.
    - 1.7 (04/12/2026) : Suivi des modifications et sauvegarde manuelle.

    - 1.8 (04/12/2026) : Synchronisation des métadonnées modifiées.
    - 1.9 (04/12/2026) : Synchronisation des pochettes récupérées.

    - 1.10 (04/12/2026) : Finitions visuelles.

Auteur : Nassim BERRANDOU
Version : 1.10
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/FenetrePrincipale.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
from pathlib import Path
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit
from urllib.request import url2pathname

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QMainWindow,
    QSplitter,
    QShortcut,
    QVBoxLayout,
    QWidget,
)
from PyQt5.QtGui import QCloseEvent, QKeySequence

from src.library.donnees.PisteAudio import PisteAudio
from .widgets.BarreLecture import BarreLecture
from .widgets.BarreLaterale import BarreLaterale
from .widgets.TableauMorceaux import TableauMorceaux
from .widgets.PanneauMetadonnees import PanneauMetadonnees


class FenetrePrincipale(QMainWindow):
    """
    Représente la fenêtre principale de l'application AudioMetaTool.

    La classe permet de créer et d'organiser les différentes zones
    de l'interface graphique à l'aide des composants de PyQt5.

    Attributs d'instance :
        _conteneur (QWidget) : Widget central de la fenêtre.
        _theme (str) : Thème graphique actuellement utilisé.
        _barre_laterale (BarreLaterale) : Panneau de navigation.
        _bibliotheque (TableauMorceaux) : Bibliothèque musicale.
        _panneau_metadonnees (PanneauMetadonnees) : Panneau d'affichage des métadonnées.
        _barre_lecture (BarreLecture) : Panneau de contrôle de la lecture audio.
        _piste_courante (PisteAudio | None) : Piste actuellement en lecture.
        _piste_selectionnee (PisteAudio | None) : Piste sélectionnée.
        _playlists (dict[str, list[PisteAudio]]) : Playlists en mémoire.
        _destinations (dict[str, Path]) : Chemins de sauvegarde.
        _playlist_active (str | None) : Playlist affichée.
        _file_lecture (list[PisteAudio]) : Ordre de lecture.
        _playlists_modifiees (set[str]) : Playlists non sauvegardées.
        _raccourci_sauvegarde (QShortcut) : Raccourci Ctrl+S.

    Attributs de classe déclarés :
        Aucun déclaré.
    Attributs d’instance affectés dans la classe :
        _conteneur : QWidget
        _theme : str
        _piste_courante : PisteAudio | None
        _piste_selectionnee : PisteAudio | None
        _playlists_modifiees : set[str]
        _playlists : dict[str, list[PisteAudio]]
        _destinations : dict[str, Path]
        _playlist_active : str | None
        _file_lecture : list[PisteAudio]
        _raccourci_sauvegarde : QShortcut
        _barre_laterale : BarreLaterale
        _bibliotheque : TableauMorceaux
        _panneau_metadonnees : PanneauMetadonnees
        _barre_lecture : BarreLecture
    Prototypes déclarés :
        __init__(self) -> None
        _initialiser_interface(self) -> None
        _actualiser_metadonnees(self, piste: PisteAudio) -> None
        appliquer_theme(self, theme: str) -> None
        _changer_theme(self) -> None
        _changer_categorie(self, categorie: str) -> None
        _lire_piste(self, piste: PisteAudio) -> None
        _lire_precedent(self) -> None
        _lire_suivant(self) -> None
        _changer_piste(self, decalage: int) -> None
        closeEvent(self, evenement: QCloseEvent) -> None
        _selectionner_piste(self, piste: PisteAudio | None) -> None
        _lire_selection(self) -> None
        _nom_unique(self, nom: str) -> str
        _creer_playlist(self) -> None
        _playlist_defaut(self, pistes: list[PisteAudio], destination: Path) -> None
        _afficher_playlist(self, nom: str) -> None
        _ajouter_a_playlist(self, nom: str, chemin: str) -> None
        _playlist_exportee(self, nom: str, pistes: list[PisteAudio], destination: Path) -> None
        _ouvrir_playlist(self) -> None
        _marquer_modification(self, nom: str, modifiee: bool) -> None
    """

    def __init__(self) -> None:
        """
        Initialise la fenêtre principale de l'application.

        Définit les dimensions, le widget central et le thème
        graphique utilisé par l'application.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        super().__init__()

        # Configuration de la fenêtre principale
        self.setWindowTitle("AudioMetaTool")
        self.resize(1280, 800)
        self.setMinimumSize(900, 600)

        # Création du widget central
        self._conteneur: QWidget = QWidget()
        self.setCentralWidget(self._conteneur)

        # Définition du thème par défaut
        self._theme: str = "sombre"

        # Initialisation de l'interface graphique
        self._piste_courante: PisteAudio | None = None
        self._piste_selectionnee: PisteAudio | None = None
        self._playlists_modifiees: set[str] = set()
        self._playlists: dict[str, list[PisteAudio]] = {}
        self._destinations: dict[str, Path] = {}
        self._playlist_active: str | None = None
        self._file_lecture: list[PisteAudio] = []
        self._initialiser_interface()
        self._raccourci_sauvegarde = QShortcut(QKeySequence("Ctrl+S"), self)
        self._raccourci_sauvegarde.activated.connect(
            self._bibliotheque.enregistrer_playlist
        )

        # Application du thème graphique
        self.appliquer_theme(self._theme)
        self._conteneur.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self._conteneur.setFocus()

    def _initialiser_interface(self) -> None:
        """
        Initialise les différentes zones de l'interface graphique.

        Organise les panneaux dans un séparateur horizontal
        et place le lecteur audio en bas de la fenêtre.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        # Création de la disposition principale
        disposition = QVBoxLayout(self._conteneur)
        disposition.setContentsMargins(0, 0, 0, 0)
        disposition.setSpacing(0)

        # Création du séparateur horizontal
        separateur = QSplitter(Qt.Orientation.Horizontal)

        # Création de zone de navigation
        self._barre_laterale = BarreLaterale()

        self._barre_laterale.theme_demande.connect(self._changer_theme)
        self._barre_laterale.categorie_selectionnee.connect(self._changer_categorie)

        separateur.addWidget(self._barre_laterale)

        # Création de la bibliothèque musicale
        self._bibliotheque = TableauMorceaux()

        self._barre_laterale.recherche_modifiee.connect(
            self._bibliotheque.filtrer_morceaux
        )
        separateur.addWidget(self._bibliotheque)

        # Création du panneau de métadonnées
        self._panneau_metadonnees = PanneauMetadonnees()

        self._bibliotheque.piste_selectionnee.connect(
            self._panneau_metadonnees.afficher_piste
        )
        separateur.addWidget(self._panneau_metadonnees)

        # Configuration du redimensionnement
        separateur.setSizes([245, 705, 330])
        separateur.setChildrenCollapsible(False)
        separateur.setStretchFactor(1, 1)

        disposition.addWidget(separateur, 1)

        # Création du lecteur audio
        self._barre_lecture = BarreLecture()
        self._panneau_metadonnees.sauvegarde_demandee.connect(
            self._barre_lecture.liberer_fichier
        )

        self._bibliotheque.lecture_demandee.connect(self._lire_piste)
        self._barre_lecture.precedent_demande.connect(self._lire_precedent)
        self._barre_lecture.suivant_demande.connect(self._lire_suivant)
        self._bibliotheque.piste_selectionnee.connect(self._selectionner_piste)
        self._barre_lecture.lecture_selection_demandee.connect(self._lire_selection)

        self._barre_laterale.playlist_demandee.connect(self._creer_playlist)
        self._barre_laterale.ouverture_demandee.connect(self._ouvrir_playlist)
        self._barre_laterale.playlist_selectionnee.connect(self._afficher_playlist)
        self._barre_laterale.piste_deposee.connect(self._ajouter_a_playlist)
        self._bibliotheque.dossier_importe.connect(self._playlist_defaut)
        self._bibliotheque.playlist_exportee.connect(self._playlist_exportee)
        self._panneau_metadonnees.metadonnees_modifiees.connect(
            self._actualiser_metadonnees
        )
        self._panneau_metadonnees.pochette_modifiee.connect(
            self._barre_lecture.actualiser_metadonnees
        )
        disposition.addWidget(self._barre_lecture)

    def _actualiser_metadonnees(self, piste: PisteAudio) -> None:
        """
        Synchronise les vues et signale les playlists à réexporter.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        self._bibliotheque.actualiser_piste(piste)
        self._barre_lecture.actualiser_metadonnees(piste)
        for nom, pistes in self._playlists.items():
            if any(p.chemin_fichier == piste.chemin_fichier for p in pistes):
                self._marquer_modification(nom, True)

    def appliquer_theme(self, theme: str) -> None:
        """
        Applique un thème graphique à l'application.

        Charge la feuille de style QSS correspondant au thème
        sélectionné et l'applique à l'ensemble des widgets.

        :param theme: Nom du thème, clair ou sombre.
        :raises ValueError: Si le thème est inconnu.
        :raises OSError: Si la feuille de style est inaccessible.
        :raises RuntimeError: Si aucune application Qt n'est initialisée.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            theme : str
        Retour : None.
        """
        # Vérification du thème
        if theme not in ("clair", "sombre"):
            raise ValueError(f"Thème inconnu : {theme}")

        # Construction du chemin de la feuille de style
        chemin = Path(__file__).resolve().parent / "styles" / f"{theme}.qss"

        # Lecture de la feuille de style
        contenu = chemin.read_text(encoding="utf-8")

        # Application du thème
        application = QApplication.instance()
        if not isinstance(application, QApplication):
            raise RuntimeError("Aucune application Qt n'est initialisée.")

        application.setStyleSheet(contenu)

        self._theme = theme
        self._barre_laterale.actualiser_theme(theme)
        self._barre_lecture.appliquer_theme(theme)

    def _changer_theme(self) -> None:
        """
        Alterne entre les thèmes clair et sombre.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._theme == "sombre":
            nouveau_theme = "clair"
        else:
            nouveau_theme = "sombre"

        self.appliquer_theme(nouveau_theme)

    def _changer_categorie(self, categorie: str) -> None:
        """
        Actualise la catégorie musicale affichée.

        :param categorie: Nom de la catégorie sélectionnée.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            categorie : str
        Retour : None.
        """
        self._playlist_active = None
        self._bibliotheque.afficher_categorie(categorie)

    def _lire_piste(self, piste: PisteAudio) -> None:
        """
        Lance la lecture du morceau demandé.

        :param piste: Piste audio à lire.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        self._file_lecture = self._bibliotheque.obtenir_pistes()
        self._piste_courante = piste
        self._barre_lecture.lire_piste(piste)

    def _lire_precedent(self) -> None:
        """
        Lance la lecture du morceau précédent.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._changer_piste(-1)

    def _lire_suivant(self) -> None:
        """
        Lance la lecture du morceau suivant.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._changer_piste(1)

    def _changer_piste(self, decalage: int) -> None:
        """
        Change le morceau en cours de lecture.

        :param decalage: Déplacement dans la liste des pistes.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            decalage : int
        Retour : None.
        """
        pistes = self._file_lecture

        if not pistes:
            return

        if self._piste_courante is None:
            self._lire_piste(pistes[0])
            return

        if self._piste_courante not in pistes:
            return

        indice = pistes.index(self._piste_courante)
        nouvel_indice = indice + decalage

        if 0 <= nouvel_indice < len(pistes):
            self._piste_courante = pistes[nouvel_indice]
            self._barre_lecture.lire_piste(self._piste_courante)

    def closeEvent(self, evenement: QCloseEvent) -> None:
        """
        Arrête le lecteur lors de la fermeture de la fenêtre.

        :param evenement: Événement de fermeture Qt.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            evenement : QCloseEvent
        Retour : None.
        """
        if self._playlists_modifiees:
            noms = "\n".join(sorted(self._playlists_modifiees))
            reponse = QMessageBox.question(
                self,
                "Modifications non sauvegardées",
                f"Playlists non sauvegardées :\n{noms}\n\n"
                "Quitter sans enregistrer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reponse != QMessageBox.StandardButton.Yes:
                evenement.ignore()
                return
        self._barre_lecture.arreter()
        super().closeEvent(evenement)

    def _selectionner_piste(self, piste: PisteAudio | None) -> None:
        """
        Mémorise le morceau sélectionné dans la bibliothèque.

        :param piste: Piste audio sélectionnée ou None.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            piste : PisteAudio | None
        Retour : None.
        """
        self._piste_selectionnee = piste
        self._barre_lecture.actualiser_selection(piste)

    def _lire_selection(self) -> None:
        """
        Lance la lecture du morceau sélectionné.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._piste_selectionnee is not None:
            self._lire_piste(self._piste_selectionnee)

        elif self._piste_courante is not None:
            self._barre_lecture.lire_piste(self._piste_courante)

    def _nom_unique(self, nom: str) -> str:
        """
        Retourne un nom de playlist disponible.

        Signature documentaire :
        Arguments :
            nom : str
        Retour : str.
        """
        base, indice = nom, 2
        while nom in self._playlists:
            nom = f"{base} ({indice})"
            indice += 1
        return nom

    def _creer_playlist(self) -> None:
        """
        Crée une playlist vide en mémoire.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        nom, valide = QInputDialog.getText(self, "Nouvelle playlist", "Nom :")
        if valide and nom.strip():
            nom = self._nom_unique(nom.strip())
            self._playlists[nom] = []
            self._barre_laterale.ajouter_playlist(nom)
            self._marquer_modification(nom, True)
            self._afficher_playlist(nom)

    def _playlist_defaut(self, pistes: list[PisteAudio], destination: Path) -> None:
        """
        Constitue la playlist du dossier sans écrire sur le disque.

        Signature documentaire :
        Arguments :
            pistes : list[PisteAudio]
            destination : Path
        Retour : None.
        """
        nom = "Playlist par défaut"
        if nom in self._playlists_modifiees:
            reponse = QMessageBox.question(
                self,
                "Playlist par défaut",
                "Remplacer la playlist par défaut non sauvegardée ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reponse != QMessageBox.StandardButton.Yes:
                return
        self._playlists[nom] = pistes.copy()
        self._destinations[nom] = destination
        self._barre_laterale.ajouter_playlist(nom)
        self._marquer_modification(nom, True)
        if self._playlist_active == nom:
            self._afficher_playlist(nom)

    def _afficher_playlist(self, nom: str) -> None:
        """
        Affiche la playlist choisie dans la barre latérale.

        Signature documentaire :
        Arguments :
            nom : str
        Retour : None.
        """
        self._playlist_active = nom
        self._barre_laterale.selectionner_playlist(nom)
        self._bibliotheque.afficher_playlist(
            nom, self._playlists[nom], self._destinations.get(nom)
        )

    def _ajouter_a_playlist(self, nom: str, chemin: str) -> None:
        """
        Ajoute la piste déposée, sans doublon.

        Signature documentaire :
        Arguments :
            nom : str
            chemin : str
        Retour : None.
        """
        for piste in self._bibliotheque.obtenir_bibliotheque():
            if piste.chemin_fichier == chemin:
                if piste not in self._playlists[nom]:
                    self._playlists[nom].append(piste)
                    self._marquer_modification(nom, True)
                if self._playlist_active == nom:
                    self._afficher_playlist(nom)
                return

    def _playlist_exportee(
        self, nom: str, pistes: list[PisteAudio], destination: Path
    ) -> None:
        """
        Référence une playlist sauvegardée dans la navigation.

        Signature documentaire :
        Arguments :
            nom : str
            pistes : list[PisteAudio]
            destination : Path
        Retour : None.
        """
        if self._playlist_active is not None:
            self._destinations[self._playlist_active] = destination
            self._marquer_modification(self._playlist_active, False)
            self._afficher_playlist(self._playlist_active)
            return
        nom = self._nom_unique(nom)
        self._playlists[nom] = pistes
        self._destinations[nom] = destination
        self._barre_laterale.ajouter_playlist(nom)
        self._afficher_playlist(nom)

    def _ouvrir_playlist(self) -> None:
        """
        Charge les pistes locales d'un fichier XSPF dans leur ordre.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        fichier, _ = QFileDialog.getOpenFileName(
            self, "Ouvrir playlist", "", "Playlists XSPF (*.xspf)"
        )
        if not fichier:
            return
        destination = Path(fichier)
        ns = {"x": "http://xspf.org/ns/0/"}
        try:
            racine = ET.parse(destination).getroot()
            if racine.tag != "{http://xspf.org/ns/0/}playlist":
                raise ValueError("Format XSPF invalide.")
            chemins = []
            ignores = 0
            for piste in racine.findall("x:trackList/x:track", ns):
                uri = piste.findtext("x:location", default="", namespaces=ns)
                parties = urlsplit(uri)
                if parties.scheme == "file" and parties.netloc in ("", "localhost"):
                    chemin = Path(url2pathname(parties.path))
                elif not parties.scheme and uri and not parties.netloc:
                    chemin = destination.parent / url2pathname(parties.path)
                else:
                    ignores += 1
                    continue
                if (
                    chemin.suffix.lower() not in (".mp3", ".flac")
                    or not chemin.is_file()
                ):
                    ignores += 1
                    continue
                chemins.append(str(chemin.resolve()))
            pistes = self._bibliotheque.importer_chemins(chemins)
            ignores += len(chemins) - len(pistes)
            if not pistes:
                raise ValueError("Aucune piste locale compatible disponible.")
            nom = self._nom_unique(
                racine.findtext("x:title", default=destination.stem, namespaces=ns)
                or destination.stem
            )
            self._playlists[nom] = pistes
            self._destinations[nom] = destination
            self._barre_laterale.ajouter_playlist(nom)
            self._afficher_playlist(nom)
            if ignores:
                self._marquer_modification(nom, True)
                QMessageBox.warning(
                    self,
                    "Playlist partielle",
                    f"{ignores} piste(s) inaccessible(s) ou non compatible(s).",
                )
        except (ET.ParseError, OSError, ValueError) as erreur:
            QMessageBox.warning(self, "Erreur XSPF", str(erreur))

    def _marquer_modification(self, nom: str, modifiee: bool) -> None:
        """
        Mémorise et affiche l'état de sauvegarde d'une playlist.

        :param nom: Nom de la playlist.
        :param modifiee: État des modifications.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            nom : str
            modifiee : bool
        Retour : None.
        """
        if modifiee:
            self._playlists_modifiees.add(nom)
        else:
            self._playlists_modifiees.discard(nom)
        self._barre_laterale.indiquer_modification(nom, modifiee)
