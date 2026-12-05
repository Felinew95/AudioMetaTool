"""
Module : main.py

Description :
    Ce module constitue le point d'entrée de l'interface graphique
    d'AudioMetaTool.

    Il permet d'initialiser l'application PyQt5, de créer la fenêtre
    principale et de lancer la boucle événementielle de l'application.

Historique des versions :
    - 1.0 : Création du point d'entrée de l'interface graphique.

Auteur : Nassim BERRANDOU
Version : 1.0
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/gui/main.py
Exécution : python -m src.gui.main
"""

# Importation des modules
import sys

from PyQt5.QtWidgets import QApplication

from .FenetrePrincipale import FenetrePrincipale


def main() -> int:
    """
    Initialise et lance l'application graphique.

    Crée une instance de QApplication ainsi que la fenêtre principale,
    puis démarre la boucle événementielle de l'application.

    :return: Code de retour de l'application graphique.

    Signature documentaire :
    Arguments :
        Aucun argument explicite.
    Retour : int.
    """
    application = QApplication(sys.argv)
    application.setApplicationName("AudioMetaTool")

    fenetre = FenetrePrincipale()
    fenetre.show()

    return application.exec_()


if __name__ == "__main__":
    sys.exit(main())
