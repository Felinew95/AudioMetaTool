"""
Module : BarreLaterale.py

Description :
    Ce module définit la classe BarreLaterale, qui représente
    le panneau de navigation de l'interface graphique.

    Elle permet de sélectionner une catégorie musicale,
    de rechercher des morceaux, de demander la création
    d'une playlist et de changer le thème graphique.

Historique des versions :
    - 1.0 : Création de la barre latérale de navigation.

    - 1.1 (04/12/2026) : Navigation et dépôt de pistes dans les playlists.
    - 1.2 (04/12/2026) : Indication des playlists non sauvegardées.

    - 1.3 (04/12/2026) : Finitions visuelles.

    - 1.4 (04/12/2026) : Retouches ergonomiques et visuelles.

Auteur : Nassim BERRANDOU
Version : 1.4
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/widgets/BarreLaterale.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
from PyQt5.QtCore import pyqtSignal, QSize
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt5.QtSvg import QSvgRenderer
from pathlib import Path
from PyQt5.QtWidgets import (
    QButtonGroup,
    QFrame,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)


class BoutonPlaylist(QPushButton):
    """
    Bouton de navigation acceptant le dépôt d'une piste audio.

    Attributs de classe déclarés :
        piste_deposee : pyqtSignal
    Attributs d’instance affectés dans la classe :
        Aucun déclaré.
    Prototypes déclarés :
        dragEnterEvent(self, evenement) -> None
        dropEvent(self, evenement) -> None
    """
    piste_deposee = pyqtSignal(str)

    def dragEnterEvent(self, evenement) -> None:
        """
        Accepte uniquement les pistes provenant du tableau.

        Signature documentaire :
        Arguments :
            evenement : événement Qt
        Retour : None.
        """
        if evenement.mimeData().hasFormat("application/x-audiometool-piste"):
            evenement.acceptProposedAction()

    def dropEvent(self, evenement) -> None:
        """
        Transmet le chemin déposé.

        Signature documentaire :
        Arguments :
            evenement : événement Qt
        Retour : None.
        """
        if evenement.mimeData().hasFormat("application/x-audiometool-piste"):
            chemin = bytes(evenement.mimeData().data("application/x-audiometool-piste")).decode("utf-8")
            self.piste_deposee.emit(chemin)
            evenement.acceptProposedAction()


class BarreLaterale(QFrame):
    """
    Représente la barre latérale de navigation d'AudioMetaTool.

    Attributs de classe :
        categorie_selectionnee (pyqtSignal) : Signal de navigation.
        recherche_modifiee (pyqtSignal) : Signal de recherche.
        playlist_demandee (pyqtSignal) : Signal de création de playlist.
        theme_demande (pyqtSignal) : Signal de changement de thème.

    Attributs d'instance :
        _disposition (QVBoxLayout) : Disposition de la barre latérale.
        _recherche (QLineEdit) : Champ de recherche.
        _groupe_navigation (QButtonGroup) : Groupe des boutons.
        _bouton_theme (QPushButton) : Bouton de changement de thème.

    Attributs de classe déclarés :
        categorie_selectionnee : pyqtSignal
        recherche_modifiee : pyqtSignal
        playlist_demandee : pyqtSignal
        ouverture_demandee : pyqtSignal
        playlist_selectionnee : pyqtSignal
        piste_deposee : pyqtSignal
        theme_demande : pyqtSignal
    Attributs d’instance affectés dans la classe :
        _disposition : QVBoxLayout
        _groupe_navigation : QButtonGroup
        _icones_navigation : dict
        _theme : str
        _recherche : QLineEdit
        _boutons_playlists : dict[str, QPushButton]
        _zone_playlists : QVBoxLayout
        _bouton_theme : QPushButton
    Prototypes déclarés :
        __init__(self) -> None
        _initialiser_interface(self) -> None
        _ajouter_section(self, nom: str) -> None
        _creer_bouton_navigation(self, categorie: str) -> QPushButton
        actualiser_theme(self, theme: str) -> None
        ajouter_playlist(self, nom: str) -> None
        selectionner_playlist(self, nom: str) -> None
        indiquer_modification(self, nom: str, modifiee: bool) -> None
        _associer_icone(self, bouton: QPushButton, nom: str) -> None
        _appliquer_icone(self, bouton: QPushButton, nom: str) -> None
    """

    # Déclaration des signaux
    categorie_selectionnee = pyqtSignal(str)
    recherche_modifiee = pyqtSignal(str)
    playlist_demandee = pyqtSignal()
    ouverture_demandee = pyqtSignal()
    playlist_selectionnee = pyqtSignal(str)
    piste_deposee = pyqtSignal(str, str)
    theme_demande = pyqtSignal()

    def __init__(self) -> None:
        """
        Initialise la barre latérale de navigation.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        super().__init__()

        # Configuration du panneau
        self.setObjectName("navigation")
        self.setAccessibleName("Barre latérale de navigation")
        self.setMinimumWidth(200)

        # Création de la disposition principale
        self._disposition = QVBoxLayout(self)
        self._disposition.setContentsMargins(12, 16, 12, 16)
        self._disposition.setSpacing(6)

        # Création du groupe de navigation
        self._groupe_navigation = QButtonGroup(self)
        self._groupe_navigation.setExclusive(True)

        # Création des composants graphiques
        self._icones_navigation = {}
        self._theme = "sombre"
        self._initialiser_interface()

    def _initialiser_interface(self) -> None:
        """
        Initialise les composants de la barre latérale.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        # Création du titre de l'application
        titre = QLabel("♫ AudioMetaTool")
        titre.setObjectName("titreApplication")

        self._disposition.addWidget(titre)
        self._disposition.addSpacing(10)

        # Création du champ de recherche
        self._recherche = QLineEdit()
        self._recherche.setPlaceholderText("Rechercher...")
        self._recherche.setAccessibleName("Rechercher des morceaux")
        self._recherche.setClearButtonEnabled(True)

        self._recherche.textChanged.connect(self.recherche_modifiee.emit)

        self._disposition.addWidget(self._recherche)
        self._disposition.addSpacing(16)

        # Création de la section bibliothèque
        self._ajouter_section("BIBLIOTHÈQUE")

        categories = (
            "Morceaux",
            "Albums",
            "Artistes",
            "Genres",
        )

        for categorie in categories:
            bouton = self._creer_bouton_navigation(categorie)

            if categorie == "Morceaux":
                bouton.setChecked(True)

        self._disposition.addSpacing(16)

        # Création de la section playlists
        self._ajouter_section("PLAYLISTS")

        bouton_playlist = QPushButton("Nouvelle playlist")
        self._associer_icone(bouton_playlist, "plus")
        bouton_playlist.setObjectName("boutonNavigation")
        bouton_playlist.setAccessibleName("Créer une playlist")

        bouton_playlist.clicked.connect(self.playlist_demandee.emit)

        self._disposition.addWidget(bouton_playlist)

        bouton_ouvrir = QPushButton("Ouvrir playlist")
        self._associer_icone(bouton_ouvrir, "folder")
        bouton_ouvrir.setObjectName("boutonNavigation")
        bouton_ouvrir.clicked.connect(lambda: self.ouverture_demandee.emit())
        self._disposition.addWidget(bouton_ouvrir)
        self._boutons_playlists: dict[str, QPushButton] = {}
        self._zone_playlists = QVBoxLayout()
        self._disposition.addLayout(self._zone_playlists)

        # Ajout d'un espace extensible
        self._disposition.addStretch()

        # Création du bouton de changement de thème
        self._bouton_theme = QPushButton("Thème clair")
        self._bouton_theme.setAccessibleName("Activer le thème clair")

        self._bouton_theme.clicked.connect(self.theme_demande.emit)

        self._disposition.addWidget(self._bouton_theme)

    def _ajouter_section(self, nom: str) -> None:
        """
        Ajoute un titre de section à la barre latérale.

        :param nom: Nom de la section.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            nom : str
        Retour : None.
        """
        titre = QLabel(nom)
        titre.setObjectName("titreSection")

        self._disposition.addWidget(titre)

    def _creer_bouton_navigation(self, categorie: str) -> QPushButton:
        """
        Crée un bouton de sélection d'une catégorie musicale.

        :param categorie: Nom de la catégorie musicale.
        :return: Bouton de navigation créé.

        Signature documentaire :
        Arguments :
            categorie : str
        Retour : QPushButton.
        """
        bouton = QPushButton(categorie)
        bouton.setObjectName("boutonNavigation")
        bouton.setAccessibleName(categorie)
        self._associer_icone(bouton, {"Morceaux": "music", "Albums": "disc", "Artistes": "user", "Genres": "list"}[categorie])
        bouton.setCheckable(True)

        # Ajout du bouton au groupe de navigation
        self._groupe_navigation.addButton(bouton)

        # Émission du signal de sélection
        bouton.clicked.connect(
            lambda checked: self.categorie_selectionnee.emit(categorie)
        )

        self._disposition.addWidget(bouton)

        return bouton

    def actualiser_theme(self, theme: str) -> None:
        """
        Actualise le bouton de changement de thème.

        :param theme: Nom du thème actuellement utilisé.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            theme : str
        Retour : None.
        """
        self._theme = theme
        for bouton, nom in self._icones_navigation.items():
            self._appliquer_icone(bouton, nom)
        if theme == "sombre":
            self._bouton_theme.setText("Thème clair")
            self._bouton_theme.setAccessibleName("Activer le thème clair")
        else:
            self._bouton_theme.setText("Thème sombre")
            self._bouton_theme.setAccessibleName("Activer le thème sombre")

    def ajouter_playlist(self, nom: str) -> None:
        """
        Ajoute un bouton de playlist s'il n'existe pas déjà.

        Signature documentaire :
        Arguments :
            nom : str
        Retour : None.
        """
        if nom in self._boutons_playlists:
            return
        bouton = BoutonPlaylist(nom)
        self._associer_icone(bouton, "list-music")
        bouton.setObjectName("boutonNavigation")
        bouton.setAccessibleName(f"Playlist {nom}")
        bouton.setCheckable(True)
        bouton.setAcceptDrops(True)
        bouton.clicked.connect(lambda: self.playlist_selectionnee.emit(nom))
        bouton.piste_deposee.connect(lambda chemin: self.piste_deposee.emit(nom, chemin))
        self._groupe_navigation.addButton(bouton)
        self._zone_playlists.addWidget(bouton)
        self._boutons_playlists[nom] = bouton

    def selectionner_playlist(self, nom: str) -> None:
        """
        Indique visuellement la playlist sélectionnée.

        Signature documentaire :
        Arguments :
            nom : str
        Retour : None.
        """
        self._boutons_playlists[nom].setChecked(True)

    def indiquer_modification(self, nom: str, modifiee: bool) -> None:
        """
        Indique si une playlist contient des modifications non sauvegardées.

        :param nom: Nom de la playlist.
        :param modifiee: État des modifications.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            nom : str
            modifiee : bool
        Retour : None.
        """
        bouton = self._boutons_playlists[nom]
        bouton.setText(nom + (" *" if modifiee else ""))
        etat = "non sauvegardée" if modifiee else "sauvegardée"
        bouton.setAccessibleName(f"Playlist {nom}, {etat}")
        bouton.setToolTip(f"Playlist {etat}")

    def _associer_icone(self, bouton: QPushButton, nom: str) -> None:
        """
        Associe une icône SVG au bouton de navigation.

        Signature documentaire :
        Arguments :
            bouton : QPushButton
            nom : str
        Retour : None.
        """
        self._icones_navigation[bouton] = nom
        self._appliquer_icone(bouton, nom)

    def _appliquer_icone(self, bouton: QPushButton, nom: str) -> None:
        """
        Colore une icône selon le thème et l'état de sélection.

        Signature documentaire :
        Arguments :
            bouton : QPushButton
            nom : str
        Retour : None.
        """
        dossier = Path(__file__).resolve().parent.parent / "icones"
        moteur = QSvgRenderer(str(dossier / (nom + ".svg")))
        icone = QIcon()
        for etat, couleur in ((QIcon.Off, "#F5F5F7" if self._theme == "sombre" else "#202024"), (QIcon.On, "#FF91AA" if self._theme == "sombre" else "#A71940")):
            image = QPixmap(20, 20)
            image.fill(QColor(0, 0, 0, 0))
            peintre = QPainter(image)
            moteur.render(peintre)
            peintre.setCompositionMode(QPainter.CompositionMode_SourceIn)
            peintre.fillRect(image.rect(), QColor(couleur))
            peintre.end()
            icone.addPixmap(image, QIcon.Normal, etat)
        bouton.setIcon(icone)
        bouton.setIconSize(QSize(20, 20))
