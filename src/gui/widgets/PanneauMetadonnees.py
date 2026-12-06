"""
Module : PanneauMetadonnees.py

Description :
    Affichage des métadonnées et de la pochette
    du morceau sélectionné dans la bibliothèque musicale.

Historique des versions :
    - 1.0 : Création du panneau de métadonnées.
    - 1.1 (04/12/2026) : Modification des tags.

    - 1.2 (04/12/2026) : Recherche et validation des pochettes Internet.

    - 1.3 (04/12/2026) : Consultation des albums et paroles.

    - 1.4 (04/12/2026) : Finitions visuelles.

    - 1.5 (04/12/2026) : Retouches ergonomiques et visuelles.

Auteur : Nassim BERRANDOU
Version : 1.5
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/widgets/PanneauMetadonnees.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
from pathlib import Path

from PyQt5.QtCore import Qt, pyqtSignal
from src.gui.dialogues.DialoguePochette import DialoguePochette
from src.gui.dialogues.DialogueAlbum import DialogueAlbum
from mutagen import MutagenError
from src.gui.dialogues.DialogueModification import DialogueModification
from src.library.traitement.EditeurMetadonnees import EditeurMetadonnees
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QFormLayout,
    QScrollArea,
    QWidget,
    QMessageBox,
)

from src.library.donnees.PisteAudio import PisteAudio


class PanneauMetadonnees(QFrame):
    """
    Panneau graphique présentant les informations d'une piste audio.

    Attributs d'instance :
        _piste (PisteAudio | None) : Piste actuellement sélectionnée.
        _pochette (QLabel) : Zone d'affichage de la pochette.
        _titre (QLabel) : Titre du morceau.
        _artiste (QLabel) : Nom de l'artiste.
        _champs (dict[str, QLabel]) : Libellés des métadonnées.
        _bouton_pochette (QPushButton) : Bouton de sauvegarde.

    Attributs de classe déclarés :
        metadonnees_modifiees : pyqtSignal
        pochette_modifiee : pyqtSignal
    Attributs d’instance affectés dans la classe :
        _piste : PisteAudio | None
        _champs : dict[str, QLabel]
        _pochette : QLabel
        _titre : QLabel
        _artiste : QLabel
        _bouton_modifier : QPushButton
        _bouton_album : QPushButton
        _bouton_pochette : QPushButton
        _bouton_rechercher : QPushButton
    Prototypes déclarés :
        __init__(self) -> None
        _initialiser_interface(self) -> None
        afficher_piste(self, piste: PisteAudio | None) -> None
        _afficher_album(self) -> None
        _modifier_metadonnees(self) -> None
        _afficher_pochette(self, piste: PisteAudio) -> None
        _rechercher_pochette(self) -> None
        _enregistrer_pochette(self) -> None
        _formater_duree(duree: float | int) -> str
    """

    metadonnees_modifiees = pyqtSignal(object)
    pochette_modifiee = pyqtSignal(object)
    sauvegarde_demandee = pyqtSignal(object)

    def __init__(self) -> None:
        """
        Initialise le panneau de métadonnées.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        super().__init__()

        self.setObjectName("metadonnees")
        self.setAccessibleName("Panneau de métadonnées")
        self.setMinimumWidth(240)

        self._piste: PisteAudio | None = None
        self._champs: dict[str, QLabel] = {}

        self._initialiser_interface()
        self.afficher_piste(None)

    def _initialiser_interface(self) -> None:
        """
        Crée les composants graphiques du panneau.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        disposition = QVBoxLayout(self)
        disposition.setContentsMargins(16, 16, 16, 16)

        titre = QLabel("Métadonnées")
        titre.setObjectName("titrePanneau")
        disposition.addWidget(titre)

        # Création d'une zone défilante
        zone_defilement = QScrollArea()
        zone_defilement.setWidgetResizable(True)
        zone_defilement.setFrameShape(QFrame.Shape.NoFrame)

        contenu = QWidget()
        contenu.setObjectName("contenuMetadonnees")

        disposition_contenu = QVBoxLayout(contenu)
        disposition_contenu.setContentsMargins(0, 8, 10, 8)
        disposition_contenu.setSpacing(8)

        # Création de la zone de pochette
        self._pochette = QLabel("Aucune pochette")
        self._pochette.setObjectName("pochetteAlbum")
        self._pochette.setFixedSize(220, 220)
        self._pochette.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._pochette.setAccessibleName("Pochette du morceau")

        disposition_contenu.addWidget(
            self._pochette,
            alignment=Qt.AlignmentFlag.AlignHCenter,
        )

        # Informations principales
        self._titre = QLabel()
        self._titre.setObjectName("titreMorceau")
        self._titre.setWordWrap(True)

        self._artiste = QLabel()
        self._artiste.setObjectName("artisteMorceau")
        self._artiste.setWordWrap(True)

        disposition_contenu.addWidget(self._titre)
        disposition_contenu.addWidget(self._artiste)

        # Création du formulaire de métadonnées
        formulaire = QFormLayout()
        formulaire.setSpacing(6)
        formulaire.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)

        noms_champs = (
            "Album",
            "Format",
            "Genre",
            "Année",
            "Durée",
            "Numéro de piste",
            "Artiste de l'album",
            "Compositeur",
            "Taille",
        )

        for nom in noms_champs:
            libelle = QLabel(nom)
            libelle.setObjectName("libelleMetadonnee")

            valeur = QLabel("—")
            valeur.setWordWrap(True)
            valeur.setAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            valeur.setAccessibleName(nom)
            valeur.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

            self._champs[nom] = valeur
            formulaire.addRow(libelle, valeur)

        disposition_contenu.addLayout(formulaire)

        self._bouton_modifier = QPushButton("Modifier les métadonnées")
        self._bouton_modifier.clicked.connect(self._modifier_metadonnees)
        disposition.addWidget(self._bouton_modifier)

        self._bouton_album = QPushButton("Informations de l'album")
        self._bouton_album.clicked.connect(self._afficher_album)
        disposition.addWidget(self._bouton_album)

        # Bouton de sauvegarde de la pochette
        self._bouton_pochette = QPushButton("Enregistrer la pochette")
        self._bouton_pochette.setAccessibleName(
            "Enregistrer la pochette dans le dossier du morceau"
        )
        self._bouton_pochette.clicked.connect(self._enregistrer_pochette)

        self._bouton_rechercher = QPushButton("Rechercher une pochette")
        self._bouton_rechercher.clicked.connect(self._rechercher_pochette)
        disposition.addWidget(self._bouton_rechercher)
        disposition.addWidget(self._bouton_pochette)
        disposition_contenu.addStretch()

        zone_defilement.setWidget(contenu)
        disposition.insertWidget(1, zone_defilement, 1)

    def afficher_piste(self, piste: PisteAudio | None) -> None:
        """
        Actualise les informations du morceau sélectionné.

        :param piste: Piste audio sélectionnée ou None.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            piste : PisteAudio | None
        Retour : None.
        """
        self._piste = piste
        self._bouton_modifier.setEnabled(piste is not None)
        self._bouton_album.setEnabled(piste is not None)
        self._bouton_rechercher.setEnabled(False)

        if piste is None:
            self._titre.setText("Aucun morceau sélectionné")
            self._artiste.clear()
            self._pochette.clear()
            self._pochette.setText("Aucune pochette")

            for champ in self._champs.values():
                champ.setText("—")

            self._bouton_pochette.setEnabled(False)
            return

        metas = piste.metadonnees

        self._titre.setText(metas.titre or "Titre inconnu")
        self._artiste.setText(metas.artiste or "Artiste inconnu")

        valeurs = {
            "Album": metas.album,
            "Format": Path(piste.chemin_fichier).suffix[1:].upper(),
            "Genre": metas.genre,
            "Année": str(metas.annee) if metas.annee else "—",
            "Durée": self._formater_duree(metas.duree),
            "Numéro de piste": str(metas.num_piste),
            "Artiste de l'album": metas.artiste_album,
            "Compositeur": metas.compositeur,
            "Taille": f"{piste.taille:.2f} Mo",
        }

        for nom, valeur in valeurs.items():
            self._champs[nom].setText(valeur or "—")

        self._afficher_pochette(piste)

    def _afficher_album(self) -> None:
        """
        Ouvre les informations Internet de la piste sélectionnée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._piste is not None:
            DialogueAlbum(self._piste.metadonnees, self).exec_()

    def _modifier_metadonnees(self) -> None:
        """
        Ouvre le formulaire et enregistre les tags modifiés.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        piste = self._piste
        if piste is None:
            return
        dialogue = DialogueModification(piste, self)
        if not dialogue.exec_():
            return
        modifications = dialogue.obtenir_modifications()
        if not modifications:
            return
        try:
            self.sauvegarde_demandee.emit(piste)
            EditeurMetadonnees.enregistrer(piste, modifications)
        except (OSError, ValueError, MutagenError) as erreur:
            QMessageBox.warning(self, "Erreur de sauvegarde", str(erreur))
            return
        self.afficher_piste(piste)
        self.metadonnees_modifiees.emit(piste)
        QMessageBox.information(self, "Métadonnées", "Tags enregistrés.")

    def _afficher_pochette(self, piste: PisteAudio) -> None:
        """
        Affiche la pochette intégrée au fichier audio.

        :param piste: Piste audio sélectionnée.
        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        self._pochette.clear()
        image = QPixmap()

        if piste.pochette is not None and piste.pochette.donnees:
            if image.loadFromData(piste.pochette.donnees):
                image = image.scaled(
                    self._pochette.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )

                self._pochette.setPixmap(image)
                self._bouton_pochette.setEnabled(True)
                return

        self._pochette.setText("Aucune pochette")
        self._bouton_pochette.setEnabled(False)
        self._bouton_rechercher.setEnabled(True)

    def _rechercher_pochette(self) -> None:
        """
        Recherche, valide et enregistre une pochette manquante.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        piste = self._piste
        if piste is None:
            return
        dialogue = DialoguePochette(piste, self)
        if not dialogue.exec_():
            return
        pochette = dialogue.obtenir_pochette()
        if pochette is not None:
            piste.pochette = pochette
            self.afficher_piste(piste)
            self.pochette_modifiee.emit(piste)

    def _enregistrer_pochette(self) -> None:
        """
        Enregistre la pochette dans le dossier du fichier audio.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._piste is None:
            return

        pochette = self._piste.pochette

        if pochette is None or not pochette.donnees:
            return

        image = QPixmap()

        if not image.loadFromData(pochette.donnees):
            QMessageBox.warning(
                self,
                "Erreur",
                "La pochette est illisible.",
            )
            return

        dossier = Path(self._piste.chemin_fichier).parent
        destination = dossier / "cover.png"

        if destination.exists():
            reponse = QMessageBox.question(
                self,
                "Confirmation",
                "Une pochette existe déjà. La remplacer ?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )

            if reponse != QMessageBox.StandardButton.Yes:
                return

        if image.save(str(destination), "PNG"):
            QMessageBox.information(
                self,
                "Pochette enregistrée",
                f"Pochette enregistrée dans :\n{destination}",
            )
        else:
            QMessageBox.warning(
                self,
                "Erreur",
                "Impossible d'enregistrer la pochette.",
            )

    @staticmethod
    def _formater_duree(duree: float | int) -> str:
        """
        Convertit une durée en heures, minutes et secondes.

        :param duree: Durée exprimée en secondes.
        :return: Durée formatée sous forme de chaîne.

        Signature documentaire :
        Arguments :
            duree : float | int
        Retour : str.
        """
        heures, reste = divmod(int(duree), 3600)
        minutes, secondes = divmod(reste, 60)

        if heures:
            return f"{heures}:{minutes:02d}:{secondes:02d}"

        return f"{minutes:02d}:{secondes:02d}"
