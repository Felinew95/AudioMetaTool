"""
Module : DialogueAlbum.py
Description : Consultation asynchrone des informations et paroles d'un album.
Auteur : Nassim BERRANDOU
Version : 1.1 (04/12/2026)
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/dialogues/DialogueAlbum.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""


from PyQt5.QtCore import QThread, Qt, pyqtSignal
from PyQt5.QtWidgets import (
    QDialog,
    QLabel,
    QListWidget,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
)

from src.library.donnees.MetadonneesAudio import MetadonneesAudio
from src.library.traitement.RechercheAPI import RechercheAPI


class RechercheAlbum(QThread):
    """
    Recherche l'album et les paroles hors du thread graphique.

    Attribut d'instance : _metadonnees (MetadonneesAudio), piste de référence.

    Attributs de classe déclarés :
        album_trouve : pyqtSignal
        paroles_trouvees : pyqtSignal
        etat : pyqtSignal
    Attributs d’instance affectés dans la classe :
        _metadonnees : MetadonneesAudio
    Prototypes déclarés :
        __init__(self, metadonnees: MetadonneesAudio, parent=None) -> None
        run(self) -> None
    """

    album_trouve = pyqtSignal(object)
    paroles_trouvees = pyqtSignal(int, str)
    etat = pyqtSignal(str)

    def __init__(self, metadonnees: MetadonneesAudio, parent=None) -> None:
        """
        Initialise la recherche à partir des métadonnées fournies.

        Signature documentaire :
        Arguments :
            metadonnees : MetadonneesAudio
            parent : QWidget | None
        Retour : None.
        """
        super().__init__(parent)
        self._metadonnees = metadonnees

    def run(self) -> None:
        """
        Récupère les détails de l'édition et les paroles de chaque piste.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        try:
            api = RechercheAPI()
            resultat = api.obtenir_album_complet(self._metadonnees)
            if resultat is None:
                self.etat.emit("Album introuvable ou service indisponible.")
                return
            album, details, pistes = resultat["album"], resultat["details"], resultat["pistes"]
            self.album_trouve.emit(
                {"album": album, "details": details, "pistes": pistes}
            )
            for index, piste in enumerate(pistes):
                if self.isInterruptionRequested():
                    self.etat.emit("Recherche des paroles interrompue.")
                    return
                self.etat.emit(f"Recherche des paroles : {index + 1}/{len(pistes)}")
                metas = MetadonneesAudio(
                    piste["titre"],
                    piste["artiste"],
                    album["album"],
                    "Inconnu",
                    album.get("annee") or 0,
                    index + 1,
                    piste["duree"],
                    album["artiste"],
                    "Inconnu",
                )
                paroles = api.rechercher_paroles(metas)
                self.paroles_trouvees.emit(
                    index, paroles or "Paroles indisponibles ou morceau instrumental."
                )
            self.etat.emit(f"Recherche terminée — {len(pistes)} morceau(x).")
        except Exception as erreur:
            self.etat.emit(f"Erreur de recherche : {erreur}")


class DialogueAlbum(QDialog):
    """
    Présente les informations de l'album et les paroles sélectionnées.

    Attributs : _recherche (RechercheAlbum), _paroles (dict[int, str]),
    _liste (QListWidget), _texte (QPlainTextEdit), _infos et _etat (QLabel),
    _fermer (QPushButton).

    Attributs de classe déclarés :
        Aucun déclaré.
    Attributs d’instance affectés dans la classe :
        _paroles : dict[int, str]
        _infos : QLabel
        _liste : QListWidget
        _texte : QPlainTextEdit
        _etat : QLabel
        _fermer : QPushButton
        _recherche : RechercheAlbum
    Prototypes déclarés :
        __init__(self, metadonnees: MetadonneesAudio, parent=None) -> None
        _afficher_album(self, resultat: dict) -> None
        _recevoir_paroles(self, index: int, paroles: str) -> None
        _afficher_paroles(self, index: int) -> None
        _terminer(self) -> None
        reject(self) -> None
        closeEvent(self, evenement) -> None
    """

    def __init__(self, metadonnees: MetadonneesAudio, parent=None) -> None:
        """
        Construit le dialogue et démarre les requêtes réseau.

        Signature documentaire :
        Arguments :
            metadonnees : MetadonneesAudio
            parent : QWidget | None
        Retour : None.
        """
        super().__init__(parent)
        self.setWindowTitle("Informations de l'album")
        self.resize(800, 520)
        self._paroles: dict[int, str] = {}
        disposition = QVBoxLayout(self)
        self._infos = QLabel("Recherche de l'album…")
        self._infos.setTextFormat(Qt.PlainText)
        self._infos.setWordWrap(True)
        self._infos.setTextInteractionFlags(Qt.TextSelectableByMouse)
        disposition.addWidget(self._infos)
        colonnes = QHBoxLayout()
        self._liste = QListWidget()
        self._liste.setAccessibleName("Morceaux de l'album")
        self._texte = QPlainTextEdit()
        self._texte.setReadOnly(True)
        self._texte.setAccessibleName("Paroles du morceau sélectionné")
        self._texte.setPlainText("Sélectionnez un morceau.")
        colonnes.addWidget(self._liste, 2)
        colonnes.addWidget(self._texte, 3)
        disposition.addLayout(colonnes)
        self._etat = QLabel("Connexion à MusicBrainz…")
        self._etat.setTextFormat(Qt.PlainText)
        self._etat.setWordWrap(True)
        disposition.addWidget(self._etat)
        self._fermer = QPushButton("Interrompre la recherche")
        disposition.addWidget(self._fermer)
        self._liste.currentRowChanged.connect(self._afficher_paroles)
        self._fermer.clicked.connect(self.reject)
        self._recherche = RechercheAlbum(metadonnees, self)
        self._recherche.album_trouve.connect(self._afficher_album)
        self._recherche.paroles_trouvees.connect(self._recevoir_paroles)
        self._recherche.etat.connect(self._etat.setText)
        self._recherche.finished.connect(self._terminer)
        self._recherche.start()

    def _afficher_album(self, resultat: dict) -> None:
        """
        Affiche les détails et les pistes de l'édition trouvée.

        Signature documentaire :
        Arguments :
            resultat : dict
        Retour : None.
        """
        album, details = resultat["album"], resultat["details"]
        labels = ", ".join(
            x.get("label", {}).get("name", "")
            for x in details.get("label-info", [])
            if x.get("label")
        )
        formats = ", ".join(
            dict.fromkeys(
                x.get("format") or "Inconnu" for x in details.get("media", [])
            )
        )
        self._infos.setText(
            f'{album["album"]} — {album["artiste"]}\n'
            f'Date : {details.get("date") or "Inconnue"} | Pays : {details.get("country") or "Inconnu"}\n'
            f'Label : {labels or "Inconnu"} | Format : {formats or "Inconnu"}\n'
            f'Statut : {details.get("status") or "Inconnu"} | Code-barres : {details.get("barcode") or "Inconnu"}\n'
            f'{len(resultat["pistes"])} morceau(x) — MusicBrainz / LRCLIB'
        )
        for piste in resultat["pistes"]:
            minutes, secondes = divmod(int(piste["duree"]), 60)
            self._liste.addItem(
                f'{piste["numero"]} — {piste["titre"]} ({minutes}:{secondes:02d})'
            )
        if self._liste.count():
            self._liste.setCurrentRow(0)

    def _recevoir_paroles(self, index: int, paroles: str) -> None:
        """
        Mémorise les paroles et actualise la sélection si nécessaire.

        Signature documentaire :
        Arguments :
            index : int
            paroles : str
        Retour : None.
        """
        self._paroles[index] = paroles
        if self._liste.currentRow() == index:
            self._afficher_paroles(index)

    def _afficher_paroles(self, index: int) -> None:
        """
        Affiche les paroles de la piste sélectionnée.

        Signature documentaire :
        Arguments :
            index : int
        Retour : None.
        """
        self._texte.setPlainText(
            self._paroles.get(index, "Paroles en attente de recherche.")
        )

    def _terminer(self) -> None:
        """
        Autorise la fermeture après la fin des requêtes.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._fermer.setText("Fermer")
        self._fermer.setEnabled(True)
        for index in range(self._liste.count()):
            self._paroles.setdefault(index, "Recherche non aboutie.")
        if self._liste.currentRow() >= 0:
            self._afficher_paroles(self._liste.currentRow())

    def reject(self) -> None:
        """
        Demande l'interruption sans détruire un thread actif.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._recherche.isRunning():
            self._recherche.requestInterruption()
            self._fermer.setEnabled(False)
            self._etat.setText("Interruption après la requête en cours…")
        else:
            super().reject()

    def closeEvent(self, evenement) -> None:
        """
        Attend la fin de la requête avant d'autoriser la fermeture.

        Signature documentaire :
        Arguments :
            evenement : événement Qt
        Retour : None.
        """
        if self._recherche.isRunning():
            self.reject()
            evenement.ignore()
        else:
            super().closeEvent(evenement)
