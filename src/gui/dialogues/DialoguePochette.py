"""
Module : DialoguePochette.py
Description : Recherche asynchrone et validation des pochettes Internet.
Auteur : Nassim BERRANDOU
Version : 1.0 (04/12/2026)
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/dialogues/DialoguePochette.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

from pathlib import Path
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import (
    QDialog,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
)
from src.library.donnees.PisteAudio import PisteAudio
from src.library.donnees.PochettePiste import PochettePiste
from src.library.traitement.RechercheAPI import RechercheAPI


class RecherchePochette(QThread):
    """
    Effectue les requêtes réseau hors du thread graphique.

    Attribut : _piste (PisteAudio), piste à rechercher.

    Attributs de classe déclarés :
        resultat : pyqtSignal
    Attributs d’instance affectés dans la classe :
        _piste : PisteAudio
    Prototypes déclarés :
        __init__(self, piste: PisteAudio, parent=None) -> None
        run(self) -> None
    """

    resultat = pyqtSignal(object, str)

    def __init__(self, piste: PisteAudio, parent=None) -> None:
        """
        Initialise la recherche pour la piste donnée.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
            parent : QWidget | None
        Retour : None.
        """
        super().__init__(parent)
        self._piste = piste

    def run(self) -> None:
        """
        Recherche l'album puis sa pochette sans modifier la piste.

        :return: None. Aucune valeur n'est retournée.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        try:
            api = RechercheAPI()
            metadonnees = self._piste.metadonnees

            # Recherche directe par album et artiste
            album = api.rechercher_album_direct(metadonnees)

            # Recherche alternative par morceau
            if not album:
                album = api.rechercher_album(metadonnees)

            if not album:
                self.resultat.emit(None, "Album introuvable ou service indisponible.")
                return

            pochette = api.rechercher_pochette(album["id_album"])

            if pochette is None:
                self.resultat.emit(
                    None, "Pochette introuvable ou service indisponible."
                )
                return

            self.resultat.emit(pochette, album["album"])

        except Exception as erreur:
            self.resultat.emit(None, str(erreur))


class DialoguePochette(QDialog):
    """
    Prévisualise la pochette et demande son acceptation.

    Attributs : _piste (PisteAudio), _pochette (PochettePiste | None),
    _image (QPixmap), _recherche (RecherchePochette), _etat (QLabel),
    _apercu (QLabel), _valider et _annuler (QPushButton).

    Attributs de classe déclarés :
        Aucun déclaré.
    Attributs d’instance affectés dans la classe :
        _piste : PisteAudio
        _pochette : NoneType
        _image : QPixmap
        _etat : QLabel
        _apercu : QLabel
        _annuler : QPushButton
        _valider : QPushButton
        _recherche : RecherchePochette
    Prototypes déclarés :
        __init__(self, piste: PisteAudio, parent=None) -> None
        _afficher_resultat(self, pochette: PochettePiste | None, message: str) -> None
        _terminer_recherche(self) -> None
        reject(self) -> None
        closeEvent(self, evenement) -> None
        _enregistrer(self) -> None
        obtenir_pochette(self) -> PochettePiste | None
    """

    def __init__(self, piste: PisteAudio, parent=None) -> None:
        """
        Construit la fenêtre et lance la recherche de la piste.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
            parent : QWidget | None
        Retour : None.
        """
        super().__init__(parent)
        self._piste = piste
        self._pochette = None
        self._image = QPixmap()
        self.setWindowTitle("Pochette Internet")
        self.setMinimumWidth(360)
        disposition = QVBoxLayout(self)
        self._etat = QLabel("Recherche en cours…")
        self._etat.setWordWrap(True)
        disposition.addWidget(self._etat)
        self._apercu = QLabel()
        self._apercu.setFixedSize(280, 280)
        self._apercu.setAlignment(Qt.AlignCenter)
        self._apercu.setAccessibleName("Aperçu de la pochette téléchargée")
        disposition.addWidget(self._apercu, alignment=Qt.AlignHCenter)
        boutons = QHBoxLayout()
        self._annuler = QPushButton("Annuler")
        self._valider = QPushButton("Valider et enregistrer")
        self._valider.setObjectName("boutonPrincipal")
        self._valider.setEnabled(False)
        self._annuler.setEnabled(False)
        self._annuler.clicked.connect(self.reject)
        self._valider.clicked.connect(self._enregistrer)
        boutons.addWidget(self._annuler)
        boutons.addWidget(self._valider)
        disposition.addLayout(boutons)
        self._recherche = RecherchePochette(piste, self)
        self._recherche.resultat.connect(self._afficher_resultat)
        self._recherche.finished.connect(self._terminer_recherche)
        self._recherche.start()

    def _afficher_resultat(self, pochette: PochettePiste | None, message: str) -> None:
        """
        Affiche le résultat réseau et vérifie que l'image est lisible.

        Signature documentaire :
        Arguments :
            pochette : PochettePiste | None
            message : str
        Retour : None.
        """
        self._etat.setText(message)
        if pochette is not None:
            if self._image.loadFromData(pochette.donnees):
                self._pochette = pochette
                self._apercu.setPixmap(
                    self._image.scaled(
                        self._apercu.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
                    )
                )
            else:
                self._etat.setText("Image téléchargée illisible.")

    def _terminer_recherche(self) -> None:
        """
        Réactive les commandes lorsque le thread est terminé.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._annuler.setEnabled(True)
        self._valider.setEnabled(self._pochette is not None)

    def reject(self) -> None:
        """
        Empêche la destruction du thread pendant une requête.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if not self._recherche.isRunning():
            super().reject()

    def closeEvent(self, evenement) -> None:
        """
        Ignore la fermeture pendant la recherche réseau.

        Signature documentaire :
        Arguments :
            evenement : événement Qt
        Retour : None.
        """
        if self._recherche.isRunning():
            evenement.ignore()
        else:
            super().closeEvent(evenement)

    def _enregistrer(self) -> None:
        """
        Enregistre l'image validée dans le dossier du morceau.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        destination = Path(self._piste.chemin_fichier).parent / "cover.png"
        if destination.exists():
            if (
                QMessageBox.question(
                    self,
                    "Confirmation",
                    "Remplacer cover.png ?",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.No,
                )
                != QMessageBox.Yes
            ):
                return
        if not self._image.save(str(destination), "PNG"):
            QMessageBox.warning(self, "Erreur", "Impossible d'enregistrer la pochette.")
            return
        self.accept()

    def obtenir_pochette(self) -> PochettePiste | None:
        """
        Retourne la pochette téléchargée, ou None en cas d'échec.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : PochettePiste | None.
        """
        return self._pochette
