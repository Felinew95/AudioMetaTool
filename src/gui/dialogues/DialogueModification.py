"""
Module : DialogueModification.py
Description : Formulaire de modification des tags audio.
Auteur : Nassim BERRANDOU
Version : 1.0 (04/12/2026)
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/dialogues/DialogueModification.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""
from PyQt5.QtWidgets import (QDialog, QFormLayout, QLineEdit,
                             QDialogButtonBox, QMessageBox, QLabel)
from src.library.donnees.PisteAudio import PisteAudio


class DialogueModification(QDialog):
    """
    Formulaire des tags modifiables.

    Attributs :
        _champs (dict[str, QLineEdit]) : Champs de saisie.
        _initiales (dict[str, str]) : Valeurs initiales.

    Attributs de classe déclarés :
        Aucun déclaré.
    Attributs d’instance affectés dans la classe :
        _champs : dict[str, QLineEdit]
        _initiales : dict[str, str]
    Prototypes déclarés :
        __init__(self, piste: PisteAudio, parent=None) -> None
        obtenir_modifications(self) -> dict[str, str]
        accept(self) -> None
    """

    def __init__(self, piste: PisteAudio, parent=None) -> None:
        """
        Initialise le formulaire pour la piste sélectionnée.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
            parent : QWidget | None
        Retour : None.
        """
        super().__init__(parent)
        self.setWindowTitle("Modifier les métadonnées")
        self.setMinimumWidth(420)
        metas = piste.metadonnees
        champs = [("title", "Titre", metas.titre),
                  ("artist", "Artiste", metas.artiste),
                  ("album", "Album", metas.album),
                  ("genre", "Genre", metas.genre),
                  ("date", "Année", str(metas.annee or "")),
                  ("tracknumber", "Numéro de piste", str(metas.num_piste)),
                  ("albumartist", "Artiste de l'album", metas.artiste_album),
                  ("composer", "Compositeur", metas.compositeur)]
        self._champs: dict[str, QLineEdit] = {}
        self._initiales: dict[str, str] = {}
        formulaire = QFormLayout(self)
        for cle, nom, valeur in champs:
            champ = QLineEdit(valeur)
            champ.setAccessibleName(nom)
            libelle = QLabel(nom)
            libelle.setBuddy(champ)
            formulaire.addRow(libelle, champ)
            self._champs[cle] = champ
            self._initiales[cle] = valeur
        info = QLabel("Les modifications seront écrites dans le fichier audio.")
        info.setWordWrap(True)
        formulaire.addRow(info)
        boutons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        boutons.button(QDialogButtonBox.Save).setText("Enregistrer")
        boutons.button(QDialogButtonBox.Cancel).setText("Annuler")
        boutons.accepted.connect(self.accept)
        boutons.rejected.connect(self.reject)
        formulaire.addRow(boutons)

    def obtenir_modifications(self) -> dict[str, str]:
        """
        Retourne uniquement les tags dont la valeur a changé.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : dict[str, str].
        """
        return {cle: champ.text().strip() for cle, champ in self._champs.items()
                if champ.text().strip() != self._initiales[cle]}

    def accept(self) -> None:
        """
        Valide les champs numériques avant de fermer le formulaire.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        annee = self._champs["date"].text().strip()
        numero = self._champs["tracknumber"].text().strip()
        if ((annee and (not annee.isascii() or not annee.isdecimal()
                        or len(annee) != 4))
                or not numero.isascii() or not numero.isdecimal()
                or len(numero) > 9 or int(numero) < 1):
            QMessageBox.warning(self, "Saisie invalide",
                                "Indiquez une année sur quatre chiffres ou vide, "
                                "et un numéro de piste positif.")
            return
        super().accept()
