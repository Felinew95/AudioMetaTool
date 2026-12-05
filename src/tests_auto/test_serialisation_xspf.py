"""
Module : test_serialisation_xspf.py

Description :
    Ce module permet de tester le fonctionnement de la classe SerialiseurXSPF
    en générant un fichier XSPF à partir des données de test contenues dans
    le fichier CSV tests_classes.csv.

    Le fichier généré peut ensuite être validé sur le site officiel
    https://validator.xspf.org/ pour vérifier sa conformité.

Historique des versions :
    - 1.0 : Création du module de test pour la sérialisation XSPF.

Auteur : Nassim BERRANDOU
Version : 1.0
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/tests_auto/test_serialisation_xspf.py
Exécution : python -m src.tests_auto.test_serialisation_xspf
"""

# Importation des modules
from pathlib import Path

from src.config.constantes import FICHIER_TEST_CLASSES
from src.library.traitement.SerialiseurXSPF import SerialiseurXSPF
from src.tests_auto.tests_classes import creer_playlist_csv


def test_serialisation_xspf() -> None:
    """
    Teste la sérialisation d'une playlist au format XSPF.

    Charge une playlist de test à partir du fichier CSV, la sérialise
    dans un fichier XSPF, puis affiche le contenu généré pour permettre
    sa validation manuelle sur https://validator.xspf.org/.

    :return: None. Aucune valeur n'est retournée.

    Signature documentaire :
    Arguments :
        Aucun argument explicite.
    Retour : None.
    """
    # Création de la playlist de test à partir du CSV
    playlist = creer_playlist_csv(FICHIER_TEST_CLASSES)

    # Sérialisation vers un fichier XSPF
    chemin_sortie = Path("playlist/test_playlist.xspf")
    serialiseur = SerialiseurXSPF()
    serialiseur.serialiser(playlist, chemin_sortie)

    # Affichage du résultat
    print(f"\nPlaylist générée : {chemin_sortie}")
    print(f"Nombre de pistes : {playlist.nombre_pistes}")
    print(f"Durée totale    : {playlist.duree_totale:.1f} sec\n")

    # Affichage du contenu du fichier
    print("=== Contenu du fichier XSPF ===")
    print(chemin_sortie.read_text(encoding="utf-8"))

# Lancement du programme
if __name__ == "__main__":
    test_serialisation_xspf()
