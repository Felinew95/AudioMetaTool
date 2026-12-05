"""
Module : TableauMorceaux.py

Description :
    Ce module définit la classe TableauMorceaux, qui permet
    d'importer et d'afficher les fichiers audio de la bibliothèque.

    La classe utilise les composants métier d'AudioMetaTool
    pour explorer les dossiers et extraire les métadonnées.

Historique des versions :
    - 1.0 : Création du tableau, importation des fichiers
            audio et recherche des morceaux.
    - 1.1 (04/12/2026) : Génération et export des playlists XSPF.

    - 1.2 (04/12/2026) : Affichage des playlists et glisser-déposer.
    - 1.3 (04/12/2026) : Sauvegarde manuelle et nom de fichier adapté.

    - 1.4 (04/12/2026) : Actualisation des pistes après modification.

    - 1.6 (04/12/2026) : Finitions visuelles.

    - 1.7 (04/12/2026) : Retouches ergonomiques et visuelles.

    - 1.8 (05/12/2026) : Navigation par album, artiste et genre.

Auteur : Nassim BERRANDOU
Version : 1.8
Révision documentaire : 05/12/2026.
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/widgets/TableauMorceaux.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
from pathlib import Path
from PyQt5.QtCore import QMimeData
from PyQt5.QtGui import QDrag, QIcon, QPixmap, QPainter, QColor, QPainterPath
from PyQt5.QtCore import QSize, QRectF
from typing import cast

from mutagen import MutagenError
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QAbstractItemView,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from src.library.donnees.PisteAudio import PisteAudio
from src.library.donnees.PlaylistAudioXSPF import PlaylistAudioXSPF
from src.library.traitement.SerialiseurXSPF import SerialiseurXSPF
from src.library.traitement.ExplorateurAudio import ExplorateurAudio
from src.library.traitement.PisteAudioBuilder import PisteAudioBuilder


class TableauGlissable(QTableWidget):
    """
    Tableau permettant de glisser une piste vers une playlist.

    Attributs de classe déclarés :
        Aucun déclaré.
    Attributs d’instance affectés dans la classe :
        Aucun déclaré.
    Prototypes déclarés :
        startDrag(self, supportedActions) -> None
    """

    def startDrag(self, supportedActions) -> None:
        """
        Transmet le chemin de la piste sélectionnée.

        Signature documentaire :
        Arguments :
            supportedActions : non annoté
        Retour : None.
        """
        cellule = self.item(self.currentRow(), 0)
        if cellule is None:
            return
        piste = cellule.data(Qt.ItemDataRole.UserRole)
        donnees = QMimeData()
        donnees.setData("application/x-audiometool-piste", str(piste.chemin_fichier).encode("utf-8"))
        glissement = QDrag(self)
        glissement.setMimeData(donnees)
        glissement.exec_(Qt.DropAction.CopyAction)


class TableauMorceaux(QFrame):
    """
    Représente la bibliothèque musicale de l'application.

    Attributs de classe :
        piste_selectionnee (pyqtSignal) : Signal de sélection.
        lecture_demandee (pyqtSignal) : Signal de lecture.

    Attributs d'instance :
        _pistes (list[PisteAudio]) : Liste des pistes importées.
        _disposition (QVBoxLayout) : Disposition principale.
        _titre (QLabel) : Titre de la catégorie musicale.
        _compteur (QLabel) : Nombre de morceaux affichés.
        _tableau (QTableWidget) : Tableau des morceaux.
        _recherche (str) : Texte de recherche actuel.

    Attributs de classe déclarés :
        dossier_importe : pyqtSignal
        playlist_exportee : pyqtSignal
        piste_selectionnee : pyqtSignal
        lecture_demandee : pyqtSignal
    Attributs d’instance affectés dans la classe :
        _pistes : list[PisteAudio]
        _recherche : str
        _playlist : list[PisteAudio] | None
        _destination : Path | None
        _categorie : str
        _groupe : str | None
        _groupes : QTableWidget
        _retour : QPushButton
        _bouton_export : QPushButton
        _disposition : QVBoxLayout
        _titre : QLabel
        _compteur : QLabel
        _tableau : TableauGlissable
    Prototypes déclarés :
        __init__(self) -> None
        _initialiser_interface(self) -> None
        _importer_fichiers(self) -> None
        _importer_dossier(self) -> None
        _enregistrer_playlist(self, pistes: list[PisteAudio], destination: Path) -> None
        enregistrer_playlist(self) -> None
        _ajouter_pistes(self, fichiers: list[str]) -> None
        _actualiser_tableau(self) -> None
        _cle_groupe(self, piste: PisteAudio) -> str
        _correspond_recherche(self, piste: PisteAudio) -> bool
        _actualiser_groupes(self) -> None
        _ouvrir_groupe(self, ligne: int, colonne: int) -> None
        _retour_groupes(self) -> None
        actualiser_piste(self, piste: PisteAudio) -> None
        filtrer_morceaux(self, recherche: str) -> None
        afficher_categorie(self, categorie: str) -> None
        _selectionner_piste(self) -> None
        _demander_lecture(self, ligne: int, colonne: int) -> None
        _formater_duree(duree: float | int) -> str
        obtenir_pistes(self) -> list[PisteAudio]
        afficher_playlist(self, nom: str, pistes: list[PisteAudio], destination: Path | None=None) -> None
        obtenir_bibliotheque(self) -> list[PisteAudio]
        importer_chemins(self, chemins: list[str]) -> list[PisteAudio]
    """

    # Déclaration des signaux
    dossier_importe = pyqtSignal(object, object)
    playlist_exportee = pyqtSignal(str, object, object)
    piste_selectionnee = pyqtSignal(object)
    lecture_demandee = pyqtSignal(object)

    def __init__(self) -> None:
        """
        Initialise la bibliothèque musicale.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        super().__init__()

        # Configuration du panneau
        self.setObjectName("bibliotheque")
        self.setAccessibleName("Bibliothèque musicale")

        # Initialisation des données
        self._pistes: list[PisteAudio] = []
        self._recherche: str = ""
        self._playlist: list[PisteAudio] | None = None
        self._destination: Path | None = None
        self._categorie: str = "Morceaux"
        self._groupe: str | None = None

        # Création de la disposition principale
        self._disposition = QVBoxLayout(self)
        self._disposition.setContentsMargins(20, 20, 20, 20)
        self._disposition.setSpacing(12)

        self._initialiser_interface()

    def _initialiser_interface(self) -> None:
        """
        Initialise les composants de la bibliothèque.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        # Création du titre
        self._titre = QLabel("Morceaux")
        self._titre.setObjectName("titrePrincipal")

        self._disposition.addWidget(self._titre)

        # Création du compteur
        self._compteur = QLabel("0 morceau")
        self._compteur.setObjectName("compteurMorceaux")

        self._disposition.addWidget(self._compteur)

        # Création de la barre d'actions
        actions = QHBoxLayout()

        bouton_fichiers = QPushButton("Importer fichiers")
        bouton_fichiers.setObjectName("boutonPrincipal")
        bouton_fichiers.setAccessibleName("Importer des fichiers audio")
        bouton_fichiers.clicked.connect(self._importer_fichiers)

        bouton_dossier = QPushButton("Importer dossier")
        bouton_dossier.setAccessibleName("Importer un dossier de musique")
        bouton_dossier.clicked.connect(self._importer_dossier)

        actions.addWidget(bouton_fichiers)
        actions.addWidget(bouton_dossier)
        bouton_export = QPushButton("Enregistrer XSPF")
        bouton_export.setAccessibleName("Enregistrer les pistes au format XSPF")
        bouton_export.clicked.connect(self.enregistrer_playlist)
        actions.addWidget(bouton_export)
        self._bouton_export = bouton_export
        actions.addStretch()

        self._disposition.addLayout(actions)

        self._retour = QPushButton("Retour aux catégories")
        self._retour.clicked.connect(self._retour_groupes)
        self._disposition.addWidget(self._retour)
        self._retour.hide()

        self._groupes = QTableWidget(0, 2)
        self._groupes.setAccessibleName("Liste des catégories musicales")
        self._groupes.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._groupes.setSelectionBehavior(QAbstractItemView.SelectRows)
        self._groupes.setSelectionMode(QAbstractItemView.SingleSelection)
        self._groupes.setAlternatingRowColors(True)
        self._groupes.setShowGrid(False)
        self._groupes.verticalHeader().hide()
        self._groupes.verticalHeader().setDefaultSectionSize(56)
        self._groupes.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self._groupes.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self._groupes.cellActivated.connect(self._ouvrir_groupe)
        self._disposition.addWidget(self._groupes, 1)
        self._groupes.hide()

        # Création du tableau
        self._tableau = TableauGlissable()
        self._tableau.setDragEnabled(True)
        self._tableau.setDragDropMode(QAbstractItemView.DragDropMode.DragOnly)
        self._tableau.setAccessibleName("Liste des morceaux")
        self._tableau.setColumnCount(5)

        self._tableau.setHorizontalHeaderLabels(["Titre", "Artiste", "Format", "Durée", "Emplacement"])

        self._tableau.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        self._tableau.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self._tableau.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

        self._tableau.setAlternatingRowColors(True)
        self._tableau.setShowGrid(False)
        entete_verticale = cast(QHeaderView, self._tableau.verticalHeader())
        entete_verticale.setVisible(False)
        entete_verticale.setDefaultSectionSize(56)
        self._tableau.setIconSize(QSize(38, 38))

        # Configuration des dimensions des colonnes
        entete = cast(QHeaderView, self._tableau.horizontalHeader())

        entete.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self._tableau.setWordWrap(False)
        self._tableau.setTextElideMode(Qt.ElideRight)
        entete.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        entete.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        entete.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        entete.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        entete.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)

        # Connexion des événements du tableau
        self._tableau.itemSelectionChanged.connect(self._selectionner_piste)

        self._tableau.cellDoubleClicked.connect(self._demander_lecture)

        self._disposition.addWidget(self._tableau, 1)

    def _importer_fichiers(self) -> None:
        """
        Ouvre une boîte de dialogue de sélection de fichiers.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        fichiers, _ = QFileDialog.getOpenFileNames(
            self,
            "Importer des fichiers audio",
            "",
            "Fichiers audio (*.mp3 *.flac *.MP3 *.FLAC)",
        )

        if fichiers:
            self._ajouter_pistes(fichiers)

    def _importer_dossier(self) -> None:
        """
        Explore récursivement un dossier sélectionné.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        dossier = QFileDialog.getExistingDirectory(
            self,
            "Importer un dossier de musique",
        )

        if not dossier:
            return

        try:
            explorateur = ExplorateurAudio(Path(dossier))
            fichiers = explorateur.extraire_fichiers_musique()

        except (OSError, ValueError) as erreur:
            QMessageBox.warning(
                self,
                "Erreur d'exploration",
                str(erreur),
            )
            return

        if not fichiers:
            QMessageBox.information(
                self,
                "Dossier vide",
                "Aucun fichier audio compatible trouvé.",
            )
            return

        self._ajouter_pistes(fichiers)

        # La playlist par défaut contient uniquement les pistes du dossier.
        chemins = {Path(fichier).resolve() for fichier in fichiers}
        pistes = [
            piste for piste in self._pistes
            if Path(piste.chemin_fichier).resolve() in chemins
        ]
        if pistes:
            self.dossier_importe.emit(pistes, Path(dossier) / "default_playlist.xspf")

    def _enregistrer_playlist(
        self, pistes: list[PisteAudio], destination: Path
    ) -> None:
        """
        Construit et sérialise une playlist avec les composants métier.

        :param pistes: Pistes à enregistrer, dans leur ordre actuel.
        :param destination: Chemin du fichier XSPF.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            pistes : list[PisteAudio]
            destination : Path
        Retour : None.
        """
        try:
            playlist = PlaylistAudioXSPF(self._titre.text() if self._playlist is not None else destination.stem, str(destination))
            for piste in pistes:
                playlist.ajouter_piste(piste)
            SerialiseurXSPF().serialiser(playlist, destination)
        except (OSError, ValueError) as erreur:
            QMessageBox.warning(self, "Erreur XSPF", str(erreur))
            return

        self.playlist_exportee.emit(playlist.nom, pistes.copy(), destination)
        QMessageBox.information(
            self, "Playlist enregistrée",
            f"{len(pistes)} morceau(x) enregistré(s) dans :\n{destination}",
        )

    def enregistrer_playlist(self) -> None:
        """
        Enregistre les pistes affichées dans un fichier XSPF.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        pistes = self.obtenir_pistes()
        if not pistes:
            QMessageBox.information(
                self, "Bibliothèque vide", "Importez d'abord des morceaux."
            )
            return

        nom = self._titre.text() if self._playlist is not None else (self._groupe or "bibliotheque")
        for caractere in '<>:"/\\|?*':
            nom = nom.replace(caractere, "_")
        nom = nom.strip().rstrip(".") or "playlist"
        if not nom.lower().endswith(".xspf"):
            nom += ".xspf"
        fichier, _ = QFileDialog.getSaveFileName(
            self, "Enregistrer la playlist", str(self._destination or Path(nom)),
            "Playlists XSPF (*.xspf)",
            options=QFileDialog.Option.DontConfirmOverwrite,
        )
        if not fichier:
            return

        destination = Path(fichier)
        if destination.suffix.lower() != ".xspf":
            destination = Path(str(destination) + ".xspf")
        if destination.exists():
            reponse = QMessageBox.question(
                self, "Playlist existante",
                f"Remplacer {destination.name} ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reponse != QMessageBox.StandardButton.Yes:
                return
        self._enregistrer_playlist(pistes, destination)

    def _ajouter_pistes(self, fichiers: list[str]) -> None:
        """
        Construit les pistes et les ajoute à la bibliothèque.

        Ignore les fichiers déjà présents et signale les
        erreurs rencontrées pendant l'importation.

        :param fichiers: Liste des chemins des fichiers audio.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            fichiers : list[str]
        Retour : None.
        """
        erreurs: list[str] = []

        chemins_existants = {
            Path(piste.chemin_fichier).resolve() for piste in self._pistes
        }

        for fichier in fichiers:
            try:
                chemin = Path(fichier).resolve()

                if chemin in chemins_existants:
                    continue

                # Construction de la piste audio
                builder = PisteAudioBuilder()
                builder.fichier = chemin
                piste = builder.construire()

                self._pistes.append(piste)
                chemins_existants.add(chemin)

            except (OSError, ValueError, MutagenError) as erreur:
                erreurs.append(f"{Path(fichier).name} : {erreur}")

        self._actualiser_tableau()

        # Affichage des erreurs éventuelles
        if erreurs:
            QMessageBox.warning(
                self,
                "Erreurs d'importation",
                "\n".join(erreurs),
            )

    def _actualiser_tableau(self) -> None:
        """
        Actualise le tableau selon les pistes et la recherche.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        vue_groupes = self._categorie != "Morceaux" and self._groupe is None
        self._groupes.setVisible(vue_groupes)
        self._tableau.setVisible(not vue_groupes)
        self._retour.setVisible(self._groupe is not None)
        self._bouton_export.setEnabled(not vue_groupes)
        self._tableau.setRowCount(0)
        if vue_groupes:
            self.piste_selectionnee.emit(None)
            self._actualiser_groupes()
            return
        duree_totale = 0

        for piste in self.obtenir_pistes():
            metas = piste.metadonnees

            if not self._correspond_recherche(piste):
                continue

            # Création d'une nouvelle ligne
            ligne = self._tableau.rowCount()
            self._tableau.insertRow(ligne)

            # Création des cellules
            titre = QTableWidgetItem(metas.titre)
            duree_totale += max(0, metas.duree)
            image = QPixmap()
            if piste.pochette.donnees:
                image.loadFromData(piste.pochette.donnees)
            if image.isNull():
                image = QPixmap(38, 38)
                image.fill(QColor("#52677B"))
                peintre = QPainter(image)
                peintre.setPen(QColor("#FFFFFF"))
                peintre.drawText(image.rect(), Qt.AlignmentFlag.AlignCenter, "♫")
                peintre.end()
            miniature = QPixmap(38, 38)
            miniature.fill(Qt.transparent)
            peintre = QPainter(miniature)
            peintre.setRenderHint(QPainter.Antialiasing)
            masque = QPainterPath()
            masque.addRoundedRect(QRectF(0, 0, 38, 38), 6, 6)
            peintre.setClipPath(masque)
            image = image.scaled(38, 38, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            peintre.drawPixmap((38 - image.width()) // 2, (38 - image.height()) // 2, image)
            peintre.end()
            titre.setIcon(QIcon(miniature))
            titre.setToolTip(metas.titre)
            artiste = QTableWidgetItem(metas.artiste)

            extension = Path(piste.chemin_fichier).suffix
            format_audio = QTableWidgetItem(extension.lstrip(".").upper())

            duree = QTableWidgetItem(self._formater_duree(metas.duree))

            # Association de la piste à la ligne
            titre.setData(Qt.ItemDataRole.UserRole, piste)

            self._tableau.setItem(ligne, 0, titre)
            self._tableau.setItem(ligne, 1, artiste)
            self._tableau.setItem(ligne, 2, format_audio)
            self._tableau.setItem(ligne, 3, duree)
            chemin = Path(piste.chemin_fichier)
            emplacement = QTableWidgetItem(str(Path(chemin.parent.name) / chemin.name))
            emplacement.setData(Qt.AccessibleTextRole, piste.chemin_fichier)
            emplacement.setToolTip(piste.chemin_fichier)
            self._tableau.setItem(ligne, 4, emplacement)

        # Actualisation du compteur
        nombre = self._tableau.rowCount()
        pluriel = "x" if nombre > 1 else ""

        self._compteur.setText(f"{nombre} morceau{pluriel} · {int(duree_totale // 60)} min")

    def actualiser_piste(self, piste: PisteAudio) -> None:
        """
        Reconstruit le tableau et restaure la sélection si visible.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        self._actualiser_tableau()
        for ligne in range(self._tableau.rowCount()):
            cellule = self._tableau.item(ligne, 0)
            if cellule.data(Qt.ItemDataRole.UserRole).chemin_fichier == piste.chemin_fichier:
                self._tableau.selectRow(ligne)
                return
        self.piste_selectionnee.emit(None)

    def filtrer_morceaux(self, recherche: str) -> None:
        """
        Filtre les morceaux selon le texte de recherche.

        :param recherche: Texte recherché par l'utilisateur.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            recherche : str
        Retour : None.
        """
        self._recherche = recherche.strip().casefold()
        self._actualiser_tableau()

    def afficher_categorie(self, categorie: str) -> None:
        """
        Affiche la bibliothèque ou la liste des groupes de la catégorie.

        :param categorie: Nom de la catégorie sélectionnée.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            categorie : str
        Retour : None.
        """
        self._playlist = None
        self._destination = None
        self._categorie = categorie
        self._groupe = None
        self._titre.setText(categorie)
        self._actualiser_tableau()

    def _cle_groupe(self, piste: PisteAudio) -> str:
        """Retourne le nom du groupe (str) de la piste (PisteAudio)."""
        metas = piste.metadonnees
        if self._categorie == "Albums":
            return metas.album.strip() or "Album inconnu"
        if self._categorie == "Artistes":
            return metas.artiste.strip() or "Artiste inconnu"
        return metas.genre.strip() or "Genre inconnu"

    def _correspond_recherche(self, piste: PisteAudio) -> bool:
        """Indique (bool) si la piste (PisteAudio) correspond à la recherche."""
        metas = piste.metadonnees
        informations = " ".join((metas.titre, metas.artiste, metas.album, metas.genre))
        return self._recherche in informations.casefold()

    def _actualiser_groupes(self) -> None:
        """Affiche les groupes et leurs nombres de pistes correspondant à la recherche."""
        groupes: dict[str, int] = {}
        for piste in self._pistes:
            if self._correspond_recherche(piste):
                nom = self._cle_groupe(piste)
                groupes[nom] = groupes.get(nom, 0) + 1
        self._groupes.setRowCount(0)
        self._groupes.setHorizontalHeaderLabels([self._categorie, "Morceaux"])
        for nom, nombre in sorted(groupes.items(), key=lambda element: element[0].casefold()):
            ligne = self._groupes.rowCount()
            self._groupes.insertRow(ligne)
            self._groupes.setItem(ligne, 0, QTableWidgetItem(nom))
            self._groupes.setItem(ligne, 1, QTableWidgetItem(str(nombre)))
        self._compteur.setText(f"{len(groupes)} · Double-cliquez ou appuyez sur Entrée pour ouvrir")

    def _ouvrir_groupe(self, ligne: int, colonne: int) -> None:
        """Ouvre le groupe de la ligne (int) activée, quelle que soit la colonne (int)."""
        cellule = self._groupes.item(ligne, 0)
        if cellule is None:
            return
        self._groupe = cellule.text()
        self._titre.setText(f"{self._categorie} — {self._groupe}")
        self._actualiser_tableau()
        self._tableau.setFocus()

    def _retour_groupes(self) -> None:
        """Revient à la liste des groupes de la catégorie active."""
        self.afficher_categorie(self._categorie)
        self._groupes.setFocus()

    def _selectionner_piste(self) -> None:
        """
        Émet la piste actuellement sélectionnée.
        Émet None lorsqu'aucune piste n'est sélectionnée.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if not self._tableau.selectedItems():
            self.piste_selectionnee.emit(None)
            return

        ligne = self._tableau.currentRow()
        cellule = self._tableau.item(ligne, 0)

        if cellule is not None:
            piste = cellule.data(Qt.ItemDataRole.UserRole)
            self.piste_selectionnee.emit(piste)

    def _demander_lecture(self, ligne: int, colonne: int) -> None:
        """
        Émet une demande de lecture après un double-clic.

        :param ligne: Indice de la ligne sélectionnée.
        :param colonne: Indice de la colonne sélectionnée.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            ligne : int
            colonne : int
        Retour : None.
        """
        cellule = self._tableau.item(ligne, 0)

        if cellule is not None:
            piste = cellule.data(Qt.ItemDataRole.UserRole)
            self.lecture_demandee.emit(piste)

    @staticmethod
    def _formater_duree(duree: float | int) -> str:
        """
        Convertit une durée en minutes et secondes.

        :param duree: Durée du morceau en secondes.
        :return: Durée formatée sous la forme MM:SS.

        Signature documentaire :
        Arguments :
            duree : float | int
        Retour : str.
        """
        minutes, secondes = divmod(int(duree), 60)

        return f"{minutes:02d}:{secondes:02d}"

    def obtenir_pistes(self) -> list[PisteAudio]:
        """
        Retourne les pistes de la bibliothèque musicale.

        :return: Copie de la liste des pistes importées.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : list[PisteAudio].
        """
        if self._playlist is not None:
            return self._playlist.copy()
        if self._categorie == "Morceaux":
            return self._pistes.copy()
        if self._groupe is None:
            return []
        return [piste for piste in self._pistes if self._cle_groupe(piste) == self._groupe]

    def afficher_playlist(self, nom: str, pistes: list[PisteAudio], destination: Path | None = None) -> None:
        """
        Affiche les pistes de la playlist et mémorise sa destination.

        Signature documentaire :
        Arguments :
            nom : str
            pistes : list[PisteAudio]
            destination : Path | None
        Retour : None.
        """
        self._categorie = "Morceaux"
        self._groupe = None
        self._playlist = pistes
        self._destination = destination
        self._titre.setText(nom)
        self._actualiser_tableau()

    def obtenir_bibliotheque(self) -> list[PisteAudio]:
        """
        Retourne toutes les pistes importées, indépendamment de la vue.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : list[PisteAudio].
        """
        return self._pistes.copy()

    def importer_chemins(self, chemins: list[str]) -> list[PisteAudio]:
        """
        Importe les chemins et retourne les pistes disponibles dans leur ordre.

        Signature documentaire :
        Arguments :
            chemins : list[str]
        Retour : list[PisteAudio].
        """
        self._ajouter_pistes(chemins)
        index = {Path(p.chemin_fichier).resolve(): p for p in self._pistes}
        return [index[Path(c).resolve()] for c in chemins if Path(c).resolve() in index]
