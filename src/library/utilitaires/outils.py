"""
Module : outils.py

Description : Ce module regroupe des fonctions utilitaires indépendantes
              de la logique métier de l'application AudioMetaTool.

Historique des versions :
    - 1.0 : Création du module et ajout de la fonction de conversion
            d'une durée en heures, minutes et secondes.

Auteur : Alexandre BURIN
Version : 1.0
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/library/utilitaires/outils.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

def convertir_duree(duree: float | int) -> tuple[int, int, int]:
    """
    Convertit une durée exprimée en secondes en heures, minutes et secondes.

    :param duree: Durée à convertir, exprimée en secondes.
    :return: Tuple contenant les heures, les minutes et les secondes.

    Signature documentaire :
    Arguments :
        duree : float | int
    Retour : tuple[int, int, int].
    """
    heures: int = int(duree) // 3600
    reste: int = int(duree) % 3600
    minutes: int = reste // 60
    secondes: int = reste % 60

    return heures, minutes, secondes

def lire_fichier(fichier: str) -> str:
    """
    Lit et retourne le contenu d'un fichier texte.

    :param fichier: Chemin vers le fichier à lire.
    :return: Contenu intégral du fichier.

    Signature documentaire :
    Arguments :
        fichier : str
    Retour : str.
    """
    with open(fichier, "r", encoding="utf-8") as fichier:
        return fichier.read()