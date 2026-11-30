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

Auteur : Nassim BERRANDOU
Version : 1.3
"""

# Importation des modules
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from .widgets.BarreLaterale import BarreLaterale
from .widgets.TableauMorceaux import TableauMorceaux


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
    """

    def __init__(self) -> None:
        """
        Initialise la fenêtre principale de l'application.

        Définit les dimensions, le widget central et le thème
        graphique utilisé par l'application.

        :return: None. Aucune valeur n'est retournée.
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
        self._initialiser_interface()

        # Application du thème graphique
        self.appliquer_theme(self._theme)

    def _initialiser_interface(self) -> None:
        """
        Initialise les différentes zones de l'interface graphique.

        Organise les panneaux dans un séparateur horizontal
        et place le lecteur audio en bas de la fenêtre.

        :return: None. Aucune valeur n'est retournée.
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

        separateur.addWidget(self._creer_zone("Métadonnées", "metadonnees"))

        # Configuration du redimensionnement
        separateur.setSizes([220, 760, 300])
        separateur.setChildrenCollapsible(False)
        separateur.setStretchFactor(1, 1)

        disposition.addWidget(separateur, 1)

        # Création du lecteur audio
        lecteur = self._creer_zone("Lecteur audio", "lecteur")
        lecteur.setMinimumHeight(90)

        disposition.addWidget(lecteur)

    def _creer_zone(self, nom: str, identifiant: str) -> QFrame:
        """
        Crée une zone temporaire de l'interface graphique.

        Attribue un identifiant graphique et un nom accessible
        permettant de reconnaître la zone.

        :param nom: Nom de la zone graphique.
        :param identifiant: Identifiant utilisé par le QSS.
        :return: Objet QFrame représentant la zone graphique.
        """
        # Création de la zone graphique
        zone = QFrame()
        zone.setObjectName(identifiant)
        zone.setAccessibleName(nom)

        # Création de la disposition
        disposition = QHBoxLayout(zone)

        # Création du libellé
        titre = QLabel(nom)
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)

        disposition.addWidget(titre)

        return zone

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

    def _changer_theme(self) -> None:
        """
        Alterne entre les thèmes clair et sombre.

        :return: None. Aucune valeur n'est retournée.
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
        """
        self._bibliotheque.afficher_categorie(categorie)
