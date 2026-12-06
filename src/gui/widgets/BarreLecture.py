"""
Module : BarreLecture.py

Description :
    Interface graphique permettant de contrôler la lecture
    des morceaux audio de la bibliothèque musicale.

Historique des versions :
    - 1.0 : Création du lecteur audio graphique.
    - 1.1 : Gestion de la lecture par simple sélection,
            activation conditionnelle des boutons et
            amélioration de la progression audio.
    - 1.2 : Intégration des icônes SVG Lucide et adaptation
            automatique des couleurs au thème graphique.

    - 1.3 (04/12/2026) : Actualisation des métadonnées du lecteur.
    - 1.4 (04/12/2026) : Actualisation des pochettes du lecteur.

    - 1.5 (04/12/2026) : Finitions visuelles.

Auteur : Nassim BERRANDOU
Version : 1.5
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/widgets/BarreLecture.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
from pathlib import Path

import pygame

from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QSize
from PyQt5.QtGui import QPixmap, QIcon, QPainter, QColor
from PyQt5.QtSvg import QSvgRenderer
from PyQt5.QtWidgets import (
    QFrame,
    QLabel,
    QPushButton,
    QSlider,
    QProgressBar,
    QHBoxLayout,
    QVBoxLayout,
    QMessageBox,
)

from src.library.donnees.PisteAudio import PisteAudio
from src.library.traitement.LecteurAudio import LecteurAudio


class BarreLecture(QFrame):
    """
    Barre graphique de contrôle de la lecture audio.

    Attributs de classe :
        precedent_demande (pyqtSignal) : Demande du morceau précédent.
        suivant_demande (pyqtSignal) : Demande du morceau suivant.
        lecture_selection_demandee (pyqtSignal) : Demande de lecture
            du morceau sélectionné.

    Attributs d'instance :
        _piste (PisteAudio | None) : Morceau courant.
        _lecteur (LecteurAudio | None) : Lecteur audio métier.
        _en_pause (bool) : État de pause de la lecture.
        _volume (float) : Volume sonore.
        _duree (int) : Durée totale du morceau.
        _theme (str) : Thème graphique actuellement utilisé.
        _lecture_active (bool) : État actif de la lecture.
        _dossier_icones (Path) : Dossier contenant les icônes SVG.
        _minuteur (QTimer) : Minuteur de rafraîchissement.
        _pochette (QLabel) : Pochette du morceau.
        _titre (QLabel) : Titre du morceau.
        _artiste (QLabel) : Artiste du morceau.
        _bouton_precedent (QPushButton) : Morceau précédent.
        _bouton_lecture (QPushButton) : Contrôle de lecture.
        _bouton_suivant (QPushButton) : Morceau suivant.
        _icone_volume (QLabel) : Icône du volume sonore.
        _progression (QProgressBar) : Progression de la lecture.
        _temps_ecoule (QLabel) : Temps de lecture écoulé.
        _temps_total (QLabel) : Durée totale affichée.

    Attributs de classe déclarés :
        precedent_demande : pyqtSignal
        suivant_demande : pyqtSignal
        lecture_selection_demandee : pyqtSignal
    Attributs d’instance affectés dans la classe :
        _piste : PisteAudio | None
        _lecteur : LecteurAudio | None
        _en_pause : bool
        _volume : float
        _duree : int
        _theme : str
        _lecture_active : bool
        _dossier_icones : Path
        _minuteur : QTimer
        _pochette : QLabel
        _titre : QLabel
        _artiste : QLabel
        _bouton_precedent : QPushButton
        _bouton_lecture : QPushButton
        _bouton_suivant : QPushButton
        _icone_volume : QLabel
        _temps_ecoule : QLabel
        _temps_total : QLabel
        _progression : QProgressBar
    Prototypes déclarés :
        __init__(self) -> None
        _initialiser_interface(self) -> None
        _creer_pixmap(self, nom: str, couleur: str, taille: int=24) -> QPixmap
        _creer_icone(self, nom: str, couleur: str, taille: int=24) -> QIcon
        appliquer_theme(self, theme: str) -> None
        actualiser_metadonnees(self, piste: PisteAudio) -> None
        actualiser_selection(self, piste: PisteAudio | None) -> None
        lire_piste(self, piste: PisteAudio) -> None
        _afficher_pochette(self, piste: PisteAudio) -> None
        _afficher_icone_musique(self) -> None
        _basculer_lecture(self) -> None
        _actualiser_bouton(self, lecture: bool) -> None
        _modifier_volume(self, valeur: int) -> None
        _actualiser_progression(self) -> None
        arreter(self) -> None
        _formater_duree(duree: int) -> str
    """

    # Déclaration des signaux
    precedent_demande = pyqtSignal()
    suivant_demande = pyqtSignal()
    lecture_selection_demandee = pyqtSignal()

    def __init__(self) -> None:
        """
        Initialise la barre de lecture.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        super().__init__()

        # Configuration du lecteur
        self.setObjectName("lecteur")
        self.setAccessibleName("Lecteur audio")
        self.setMinimumHeight(110)

        # Initialisation des données
        self._piste: PisteAudio | None = None
        self._lecteur: LecteurAudio | None = None
        self._en_pause: bool = False
        self._volume: float = 0.7
        self._duree: int = 0

        # Configuration graphique
        self._theme: str = "sombre"
        self._lecture_active: bool = False
        self._dossier_icones: Path = Path(__file__).resolve().parent.parent / "icones"

        # Configuration du minuteur
        self._minuteur = QTimer(self)
        self._minuteur.setInterval(250)
        self._minuteur.timeout.connect(self._actualiser_progression)

        self._initialiser_interface()
        self.appliquer_theme(self._theme)

    def _initialiser_interface(self) -> None:
        """
        Construit les composants du lecteur audio.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        disposition = QHBoxLayout(self)
        disposition.setContentsMargins(16, 8, 16, 8)
        disposition.setSpacing(8)

        ligne = QHBoxLayout()
        commandes = QHBoxLayout()
        centre = QVBoxLayout()
        droite = QHBoxLayout()

        # Informations du morceau
        self._pochette = QLabel()
        self._pochette.setObjectName("pochetteLecteur")
        self._pochette.setFixedSize(52, 52)
        self._pochette.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._pochette.setAccessibleName("Pochette du morceau en lecture")

        ligne.addWidget(self._pochette)

        informations = QVBoxLayout()

        self._titre = QLabel("Aucun morceau")
        self._titre.setObjectName("titreLecteur")
        self._titre.setWordWrap(True)

        self._artiste = QLabel("")
        self._artiste.setObjectName("artisteLecteur")

        informations.addWidget(self._titre)
        informations.addWidget(self._artiste)

        ligne.addLayout(informations, 1)

        # Bouton précédent
        self._bouton_precedent = QPushButton()
        self._bouton_precedent.setObjectName("boutonPrecedent")
        self._bouton_precedent.setIconSize(QSize(22, 22))
        self._bouton_precedent.setAccessibleName("Morceau précédent")
        self._bouton_precedent.setToolTip("Morceau précédent")
        self._bouton_precedent.setEnabled(False)
        self._bouton_precedent.clicked.connect(lambda: self.precedent_demande.emit())

        # Bouton de lecture
        self._bouton_lecture = QPushButton()
        self._bouton_lecture.setObjectName("boutonLecture")
        self._bouton_lecture.setIconSize(QSize(24, 24))
        self._bouton_lecture.setAccessibleName("Lire")
        self._bouton_lecture.setToolTip("Lire")
        self._bouton_lecture.setEnabled(False)
        self._bouton_lecture.clicked.connect(self._basculer_lecture)

        # Bouton suivant
        self._bouton_suivant = QPushButton()
        self._bouton_suivant.setObjectName("boutonSuivant")
        self._bouton_suivant.setIconSize(QSize(22, 22))
        self._bouton_suivant.setAccessibleName("Morceau suivant")
        self._bouton_suivant.setToolTip("Morceau suivant")
        self._bouton_suivant.setEnabled(False)
        self._bouton_suivant.clicked.connect(lambda: self.suivant_demande.emit())

        commandes.addStretch()
        commandes.addWidget(self._bouton_precedent)
        commandes.addWidget(self._bouton_lecture)
        commandes.addWidget(self._bouton_suivant)
        commandes.addStretch()
        centre.addLayout(commandes)

        droite.addStretch(1)

        # Icône du volume
        self._icone_volume = QLabel()
        self._icone_volume.setFixedSize(24, 24)
        self._icone_volume.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icone_volume.setAccessibleName("Volume")
        self._icone_volume.setToolTip("Volume sonore")

        droite.addWidget(self._icone_volume)

        # Contrôle du volume
        volume = QSlider(Qt.Orientation.Horizontal)
        volume.setRange(0, 100)
        volume.setValue(70)
        volume.setMaximumWidth(110)
        volume.setAccessibleName("Volume sonore")
        volume.valueChanged.connect(self._modifier_volume)

        droite.addWidget(volume)

        # Barre de progression
        ligne_progression = QHBoxLayout()

        self._temps_ecoule = QLabel("00:00")
        self._temps_total = QLabel("00:00")

        self._progression = QProgressBar()
        self._progression.setRange(0, 1)
        self._progression.setValue(0)
        self._progression.setTextVisible(False)
        self._progression.setAccessibleName("Progression du morceau")

        ligne_progression.addWidget(self._temps_ecoule)
        ligne_progression.addWidget(self._progression, 1)
        ligne_progression.addWidget(self._temps_total)

        centre.addLayout(ligne_progression)
        disposition.addLayout(ligne, 1)
        disposition.addLayout(centre, 2)
        disposition.addLayout(droite, 1)

    def _creer_pixmap(self, nom: str, couleur: str, taille: int = 24) -> QPixmap:
        """
        Charge et colore une icône vectorielle SVG.

        :param nom: Nom du fichier SVG.
        :param couleur: Couleur hexadécimale de l'icône.
        :param taille: Dimensions de l'icône en pixels.
        :return: Image de l'icône.

        Signature documentaire :
        Arguments :
            nom : str
            couleur : str
            taille : int
        Retour : QPixmap.
        """
        chemin = self._dossier_icones / nom
        moteur = QSvgRenderer(str(chemin))

        image = QPixmap(taille, taille)
        image.fill(Qt.GlobalColor.transparent)

        if not moteur.isValid():
            return image

        # Rendu de l'icône vectorielle
        peintre = QPainter(image)
        moteur.render(peintre)

        # Application de la couleur
        peintre.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        peintre.fillRect(image.rect(), QColor(couleur))
        peintre.end()

        return image

    def _creer_icone(self, nom: str, couleur: str, taille: int = 24) -> QIcon:
        """
        Crée une icône adaptée aux différents états d'un bouton.

        :param nom: Nom du fichier SVG.
        :param couleur: Couleur de l'icône active.
        :param taille: Dimensions de l'icône en pixels.
        :return: Icône Qt.

        Signature documentaire :
        Arguments :
            nom : str
            couleur : str
            taille : int
        Retour : QIcon.
        """
        icone = QIcon()

        # État normal
        icone.addPixmap(
            self._creer_pixmap(nom, couleur, taille),
            QIcon.Mode.Normal,
        )

        # État désactivé
        icone.addPixmap(
            self._creer_pixmap(nom, "#85858F", taille),
            QIcon.Mode.Disabled,
        )

        return icone

    def appliquer_theme(self, theme: str) -> None:
        """
        Adapte les couleurs des icônes au thème graphique.

        :param theme: Nom du thème, clair ou sombre.
        :raises ValueError: Si le thème est inconnu.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            theme : str
        Retour : None.
        """
        if theme not in ("clair", "sombre"):
            raise ValueError(f"Thème inconnu : {theme}")

        self._theme = theme

        if theme == "sombre":
            couleur = "#F5F5F7"
            couleur_secondaire = "#B5B5BF"
        else:
            couleur = "#202024"
            couleur_secondaire = "#62626B"

        # Actualisation des commandes
        self._bouton_precedent.setIcon(self._creer_icone("precedent.svg", couleur, 22))

        self._bouton_suivant.setIcon(self._creer_icone("suivant.svg", couleur, 22))

        self._icone_volume.setPixmap(
            self._creer_pixmap("volume.svg", couleur_secondaire, 24)
        )

        self._actualiser_bouton(self._lecture_active)

        # Actualisation de la pochette
        if self._piste is not None:
            self._afficher_pochette(self._piste)
        else:
            self._afficher_icone_musique()

    def actualiser_metadonnees(self, piste: PisteAudio) -> None:
        """
        Actualise le titre et l'artiste sans relancer la lecture.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        if (
            self._piste is not None
            and self._piste.chemin_fichier == piste.chemin_fichier
        ):
            self._titre.setText(piste.metadonnees.titre)
            self._artiste.setText(piste.metadonnees.artiste)
            self._afficher_pochette(piste)

    def actualiser_selection(self, piste: PisteAudio | None) -> None:
        """
        Actualise la disponibilité du bouton de lecture.

        :param piste: Piste sélectionnée dans la bibliothèque.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            piste : PisteAudio | None
        Retour : None.
        """
        self._bouton_lecture.setEnabled(piste is not None or self._piste is not None)

    def lire_piste(self, piste: PisteAudio) -> None:
        """
        Démarre la lecture d'un morceau.

        :param piste: Piste audio à lire.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        self.arreter()

        try:
            self._lecteur = LecteurAudio(str(piste.chemin_fichier))
            self._lecteur.demarrer()
            self._lecteur.regler_volume(self._volume)

        except (pygame.error, OSError) as erreur:
            self.arreter()

            QMessageBox.warning(
                self,
                "Erreur de lecture",
                str(erreur),
            )
            return

        # Actualisation du morceau courant
        self._piste = piste
        self._en_pause = False

        metas = piste.metadonnees

        self._titre.setText(metas.titre or "Titre inconnu")
        self._artiste.setText(metas.artiste or "Artiste inconnu")

        # Actualisation de la durée
        self._duree = int(metas.duree)

        self._progression.setRange(0, max(1, self._duree))
        self._progression.setValue(0)

        self._temps_ecoule.setText("00:00")
        self._temps_total.setText(self._formater_duree(self._duree))

        self._afficher_pochette(piste)

        # Activation des commandes
        self._bouton_lecture.setEnabled(True)
        self._bouton_precedent.setEnabled(True)
        self._bouton_suivant.setEnabled(True)

        self._actualiser_bouton(True)

        # Démarrage du minuteur
        self._minuteur.start()

    def _afficher_pochette(self, piste: PisteAudio) -> None:
        """
        Affiche la pochette du morceau en lecture.

        :param piste: Piste audio courante.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : None.
        """
        self._pochette.clear()

        image = QPixmap()

        if piste.pochette is not None and piste.pochette.donnees:
            if image.loadFromData(piste.pochette.donnees):
                self._pochette.setPixmap(
                    image.scaled(
                        self._pochette.size(),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
                return

        self._afficher_icone_musique()

    def _afficher_icone_musique(self) -> None:
        """
        Affiche une icône musicale en l'absence de pochette.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        couleur = "#FF6485" if self._theme == "sombre" else "#BD244B"

        self._pochette.setPixmap(self._creer_pixmap("musique.svg", couleur, 26))

    def _basculer_lecture(self) -> None:
        """
        Alterne entre lecture, pause et reprise.

        Si aucune lecture n'est en cours, demande la lecture
        du morceau sélectionné dans la bibliothèque.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._lecteur is None:
            self.lecture_selection_demandee.emit()
            return

        if self._en_pause:
            self._lecteur.reprendre()
            self._en_pause = False
            self._actualiser_bouton(True)
            self._minuteur.start()

        else:
            self._lecteur.pause()
            self._en_pause = True
            self._actualiser_bouton(False)
            self._minuteur.stop()

    def _actualiser_bouton(self, lecture: bool) -> None:
        """
        Actualise l'icône et le libellé du bouton de lecture.

        :param lecture: État actif de la lecture.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            lecture : bool
        Retour : None.
        """
        self._lecture_active = lecture

        nom = "pause.svg" if lecture else "lecture.svg"
        libelle = "Mettre en pause" if lecture else "Lire"

        couleur = "#1C1C1E" if self._theme == "sombre" else "#FFFFFF"

        self._bouton_lecture.setIcon(self._creer_icone(nom, couleur, 24))

        self._bouton_lecture.setAccessibleName(libelle)
        self._bouton_lecture.setToolTip(libelle)

    def _modifier_volume(self, valeur: int) -> None:
        """
        Modifie le volume sonore.

        :param valeur: Volume compris entre 0 et 100.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            valeur : int
        Retour : None.
        """
        self._volume = valeur / 100

        if self._lecteur is not None:
            self._lecteur.regler_volume(self._volume)

    def _actualiser_progression(self) -> None:
        """
        Actualise le temps de lecture et la progression.

        Demande automatiquement la lecture du morceau
        suivant lorsque la lecture est terminée.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        if self._lecteur is None or self._en_pause:
            return

        # Vérification de la fin du morceau
        if not self._lecteur.est_en_lecture():
            self.arreter()

            self._progression.setValue(self._duree)
            self._temps_ecoule.setText(self._formater_duree(self._duree))

            self.suivant_demande.emit()
            return

        # Récupération de la position de lecture
        position = min(
            self._duree,
            int(self._lecteur.obtenir_position()),
        )

        self._progression.setValue(position)
        self._temps_ecoule.setText(self._formater_duree(position))

    def arreter(self) -> None:
        """
        Arrête la lecture audio et le minuteur.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._minuteur.stop()

        if self._lecteur is not None:
            self._lecteur.arreter()
            self._lecteur = None

        self._en_pause = False
        self._actualiser_bouton(False)

        self._progression.setValue(0)
        self._temps_ecoule.setText("00:00")

    def liberer_fichier(self, piste: PisteAudio) -> None:
        """
        Libère le fichier audio avant la modification de ses tags.

        :param piste: Piste audio à modifier.
        :return: None.
        """
        if (
            self._piste is not None
            and self._piste.chemin_fichier == piste.chemin_fichier
        ):
            self.arreter()

    @staticmethod
    def _formater_duree(duree: int) -> str:
        """
        Convertit une durée en heures, minutes et secondes.

        :param duree: Durée exprimée en secondes.
        :return: Durée formatée.

        Signature documentaire :
        Arguments :
            duree : int
        Retour : str.
        """
        heures, reste = divmod(duree, 3600)
        minutes, secondes = divmod(reste, 60)

        if heures:
            return f"{heures}:{minutes:02d}:{secondes:02d}"

        return f"{minutes:02d}:{secondes:02d}"
