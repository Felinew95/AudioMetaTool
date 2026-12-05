"""
Module : __init__.py

Package donnees : classes de représentation des données audio.

Expose les classes principales du modèle objet :
    - MetadonneesAudio    : métadonnées textuelles d'un fichier audio.
    - PochettePiste       : pochette (image) associée à une piste.
    - PisteAudio          : fichier audio (chemin, taille, métadonnées, pochette).
    - PlaylistAudioXSPF   : playlist au format XSPF.
    - LecteurAudio        : gestion de la lecture des fichiers audio.

Historique des versions :
    - 1.0 : Création du package et exportation des classes principales.
    - 1.1 : Ajout de l'importation de la classe LecteurAudio.
    - 1.2 : Ajout de l'exportation explicite des classes et documentation du package.
Auteurs : Nassim Berrandou, Alexandre Burin
Version : 1.2
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/library/donnees/__init__.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""
