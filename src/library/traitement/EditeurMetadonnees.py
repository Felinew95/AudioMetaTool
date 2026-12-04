"""Module : EditeurMetadonnees.py
Description : Écriture des tags MP3 et FLAC.
Auteur : Nassim BERRANDOU
Version : 1.0 (04/12/2026)
"""

from pathlib import Path
from mutagen.mp3 import EasyMP3
from mutagen.flac import FLAC

from src.library.donnees.PisteAudio import PisteAudio
from src.library.traitement.PisteAudioBuilder import PisteAudioBuilder


class EditeurMetadonnees:
    """Enregistre les tags modifiés sans remplacer les autres tags."""

    @staticmethod
    def enregistrer(piste: PisteAudio, modifications: dict[str, str]) -> None:
        """Écrit les tags puis actualise la piste existante.

        :param piste: Piste audio à modifier.
        :param modifications: Dictionnaire des tags modifiés.
        :raises ValueError: Format ou tag non pris en charge.
        :raises OSError: Erreur d'accès au fichier.
        :return: None.
        """
        fichier = Path(piste.chemin_fichier)
        autorises = {"title", "artist", "album", "genre", "date",
                     "tracknumber", "albumartist", "composer"}
        if not modifications.keys() <= autorises:
            raise ValueError("Tag non pris en charge.")
        if not modifications:
            return
        if fichier.suffix.lower() == ".mp3":
            audio = EasyMP3(str(fichier))
        elif fichier.suffix.lower() == ".flac":
            audio = FLAC(str(fichier))
        else:
            raise ValueError("Format audio non pris en charge.")
        if audio.tags is None:
            audio.add_tags()
        for cle, valeur in modifications.items():
            if not valeur or (cle == "date" and valeur == "0"):
                if cle in audio:
                    del audio[cle]
            else:
                audio[cle] = [valeur]
        audio.save()
        constructeur = PisteAudioBuilder()
        constructeur.fichier = fichier
        actualisee = constructeur.construire()
        piste.metadonnees = actualisee.metadonnees
        piste.taille = actualisee.taille
        piste.pochette = actualisee.pochette
