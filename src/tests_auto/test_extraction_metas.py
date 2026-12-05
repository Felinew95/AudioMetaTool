"""
Module : test_extraction_metas.py

Description : Ce module permet de tester le fonctionnement de l'extraction
              des métadonnées et des pochettes des fichiers audio, ainsi que
              la création d'une playlist XSPF à partir des fichiers trouvés
              dans un dossier et ses sous-dossiers.

              Il vérifie le bon fonctionnement de PlaylistAudioXSPFBuilder
              en construisant une playlist et en affichant son contenu.

Historique des versions :
    - 1.0 : Création du module de test.
    - 1.1 : Utilisation de trouver_dossier_musique() pour cibler un dossier
            audio dédié au lieu d'explorer tout le projet

Auteurs : Alexandre BURIN, Nassim BERRANDOU
Version : 1.1
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/tests_auto/test_extraction_metas.py
Exécution : python -m src.tests_auto.test_extraction_metas
"""

# Importation des modules
from src.config.constantes import trouver_dossier_musique
from src.library.traitement.PlaylistAudioXSPFBuilder import PlaylistAudioXSPFBuilder

def test_extraction_metas() -> None:
    """
    Teste le fonctionnement de l'extraction des métadonnées et des pochettes
    des fichiers audio, ainsi que la création d'une playlist XSPF à partir
    des fichiers trouvés dans un dossier et ses sous-dossiers.

    Cette fonction vérifie le bon fonctionnement de PlaylistAudioXSPFBuilder
    en construisant une playlist et en affichant son contenu.

    Signature documentaire :
    Arguments :
        Aucun argument explicite.
    Retour : None.
    """
    try:
        # Résolution du dossier de musique
        dossier = trouver_dossier_musique()

        # Création de la playlist
        playlist_builder = PlaylistAudioXSPFBuilder(
            dossier, "Ma playlist", "./maplaylist.xspf"
        )
        playlist = playlist_builder.construire()

        # Affichage de la playlist
        print(playlist)
    except Exception as e:
        print(e)

# Lancement du programme
if __name__ == "__main__":
    test_extraction_metas()
