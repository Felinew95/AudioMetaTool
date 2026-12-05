"""
Module : RechercheAPI.py

Description : Ce module définit la classe RechercheAPI permettant de
              rechercher les albums, les paroles et les pochettes des
              pistes audio à partir de services externes.

Historique des versions :
    - 1.0 : Création de la classe RechercheAPI (Ammari Menaouer).
    - 1.1 : Ajout de la recherche directe d'un album
      par son nom et son artiste, indépendamment du titre et de
      la durée du morceau (Berrandou Nassim).

Auteurs : Ammari Menaouer, Berrandou Nassim
Version : 1.2
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/library/traitement/RechercheAPI.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
import json
from http.client import HTTPException
from time import sleep
from urllib.parse import urlencode
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from uuid import UUID

from src.config.constantes import (
    URL_MUSICBRAINZ,
    URL_COVER_ART,
    URL_LRCLIB,
    TIMEOUT_API,
    TAILLE_MAX_REPONSE_API,
)

from src.library.donnees.MetadonneesAudio import MetadonneesAudio
from src.library.donnees.PisteAudio import PisteAudio
from src.library.donnees.PochettePiste import PochettePiste


class RechercheAPI:
    """
    Classe permettant de rechercher des informations
    complémentaires sur une piste audio.

    Attributs de classe déclarés :
        Aucun déclaré.
    Attributs d’instance affectés dans la classe :
        _agent : str
    Prototypes déclarés :
        __init__(self, contact: str='') -> None
        _requete(self, url: str, accept: str) -> tuple[bytes, str] | None
        _requete_json(self, url: str, parametres: dict) -> dict | None
        _connue(self, valeur: str) -> bool
        rechercher_album(self, metadonnees: MetadonneesAudio) -> dict | None
        rechercher_paroles(self, metadonnees: MetadonneesAudio) -> str | None
        rechercher_album_direct(self, metadonnees: MetadonneesAudio) -> dict | None
        obtenir_album_complet(self, metadonnees: MetadonneesAudio) -> dict | None
        rechercher_pochette(self, id_album: str) -> PochettePiste | None
        enrichir_piste(self, piste: PisteAudio) -> dict
    """

    def __init__(self, contact: str = "") -> None:
        """
        Initialise le client des API.

        :param contact: Adresse de contact du projet.

        Signature documentaire :
        Arguments :
            contact : str
        Retour : None.
        """
        self._agent = "AudioMetaTool/1.0"

        if contact:
            self._agent += f" ({contact})"

    def _requete(self, url: str, accept: str) -> tuple[bytes, str] | None:
        """
        Envoie une requête HTTP GET.

        :param url: Adresse de la ressource.
        :param accept: Type de contenu attendu.
        :return: Données et type MIME de la réponse, ou None.

        Signature documentaire :
        Arguments :
            url : str
            accept : str
        Retour : tuple[bytes, str] | None.
        """
        for tentative in range(2):
            if url.startswith("https://musicbrainz.org/ws/2/"):
                sleep(1.1)
            try:
                requete = Request(url, headers={"User-Agent": self._agent, "Accept": accept})
                with urlopen(requete, timeout=TIMEOUT_API) as reponse:
                    donnees = reponse.read(TAILLE_MAX_REPONSE_API + 1)
                    if len(donnees) > TAILLE_MAX_REPONSE_API:
                        return None
                    return donnees, reponse.headers.get_content_type()
            except HTTPError as erreur:
                if erreur.code not in (429, 500, 502, 503, 504):
                    return None
            except (OSError, HTTPException):
                pass
            except ValueError:
                return None
            if tentative == 0:
                sleep(2)
        return None

    def _requete_json(self, url: str, parametres: dict) -> dict | None:
        """
        Récupère la réponse JSON d'une API.

        :param url: Adresse de l'API.
        :param parametres: Paramètres de recherche.
        :return: Dictionnaire des résultats, ou None.

        Signature documentaire :
        Arguments :
            url : str
            parametres : dict
        Retour : dict | None.
        """
        reponse = self._requete(url + "?" + urlencode(parametres), "application/json")

        if reponse is None:
            return None

        try:
            donnees = json.loads(reponse[0])

            if isinstance(donnees, dict):
                return donnees

        except ValueError:
            return None

        return None

    def _connue(self, valeur: str) -> bool:
        """
        Vérifie si une métadonnée est renseignée.

        :param valeur: Valeur de la métadonnée.
        :return: True si la valeur est connue, False sinon.

        Signature documentaire :
        Arguments :
            valeur : str
        Retour : bool.
        """
        return valeur.strip().lower() not in ("", "inconnu")

    def rechercher_album(self, metadonnees: MetadonneesAudio) -> dict | None:
        """
        Recherche les informations d'un album dans MusicBrainz.

        :param metadonnees: Métadonnées de la piste.
        :return: Informations de l'album, ou None.

        Signature documentaire :
        Arguments :
            metadonnees : MetadonneesAudio
        Retour : dict | None.
        """
        if not self._connue(metadonnees.titre):
            return None

        if not self._connue(metadonnees.artiste):
            return None

        titre = metadonnees.titre
        artiste = metadonnees.artiste

        recherche = f'recording:"{titre}" AND artist:"{artiste}"'

        parametres = {"query": recherche, "fmt": "json", "limit": 10}

        donnees = self._requete_json(URL_MUSICBRAINZ, parametres)

        if not donnees:
            return None

        # Recherche de la piste correspondante
        for piste in donnees.get("recordings", []):

            if piste.get("title", "").strip().lower() != titre.strip().lower():
                continue

            credit = ""

            for a in piste.get("artist-credit", []):
                credit += a.get("name", "") + a.get("joinphrase", "")

            if credit.strip().lower() != artiste.strip().lower():
                continue

            # Vérification de la durée de la piste
            duree = piste.get("length")

            if isinstance(duree, (int, float)) and metadonnees.duree > 0:
                if abs(duree / 1000 - metadonnees.duree) > 5:
                    continue

            # Recherche de l'album
            for album in piste.get("releases", []):

                nom = album.get("title", "")

                if not nom or not album.get("id"):
                    continue

                if self._connue(metadonnees.album):
                    if nom.strip().lower() != metadonnees.album.strip().lower():
                        continue

                date = album.get("date") or ""
                annee = 0

                if date[:4].isdigit():
                    annee = int(date[:4])

                return {
                    "titre": piste["title"],
                    "artiste": credit,
                    "album": nom,
                    "annee": annee,
                    "id_album": album["id"],
                }

        return None

    def rechercher_paroles(self, metadonnees: MetadonneesAudio) -> str | None:
        """
        Recherche les paroles d'une piste dans LRCLIB.

        :param metadonnees: Métadonnées de la piste.
        :return: Paroles de la piste, ou None.

        Signature documentaire :
        Arguments :
            metadonnees : MetadonneesAudio
        Retour : str | None.
        """
        if not self._connue(metadonnees.titre):
            return None

        if not self._connue(metadonnees.artiste):
            return None

        parametres = {
            "track_name": metadonnees.titre,
            "artist_name": metadonnees.artiste,
        }

        if self._connue(metadonnees.album):
            parametres["album_name"] = metadonnees.album

        if metadonnees.duree > 0:
            parametres["duration"] = round(metadonnees.duree)

        donnees = self._requete_json(URL_LRCLIB, parametres)

        if not donnees or donnees.get("instrumental"):
            return None

        paroles = donnees.get("plainLyrics")

        if isinstance(paroles, str) and paroles.strip():
            return paroles

        return None

    def rechercher_album_direct(self, metadonnees: MetadonneesAudio) -> dict | None:
        """
        Recherche directement un album par son nom et son artiste.

        :param metadonnees: Métadonnées de la piste audio.
        :return: Informations de l'album, ou None.

        Signature documentaire :
        Arguments :
            metadonnees : MetadonneesAudio
        Retour : dict | None.
        """
        nom_album = metadonnees.album
        artiste = metadonnees.artiste_album

        if not self._connue(artiste):
            artiste = metadonnees.artiste

        if not self._connue(nom_album):
            return None

        if not self._connue(artiste):
            return None

        recherche = f'release:"{nom_album}" AND artist:"{artiste}"'

        parametres = {"query": recherche, "fmt": "json", "limit": 10}

        donnees = self._requete_json("https://musicbrainz.org/ws/2/release", parametres)

        if not donnees:
            return None

        for album in donnees.get("releases", []):

            nom = album.get("title", "")

            if nom.strip().casefold() != nom_album.strip().casefold():
                continue

            credit = "".join(
                a.get("name", "") + a.get("joinphrase", "")
                for a in album.get("artist-credit", [])
            )

            if credit.strip().casefold() != artiste.strip().casefold():
                continue

            if not album.get("id"):
                continue

            date = album.get("date") or ""
            annee = int(date[:4]) if date[:4].isdigit() else 0

            return {
                "titre": metadonnees.titre,
                "artiste": credit,
                "album": nom,
                "annee": annee,
                "id_album": album["id"],
            }

        return None


    def obtenir_album_complet(self, metadonnees: MetadonneesAudio) -> dict | None:
        """
        Retourne les détails et pistes de l’album, sans les paroles.

        Signature documentaire :
        Arguments :
            metadonnees : MetadonneesAudio
        Retour : dict | None.
        """
        album = self.rechercher_album_direct(metadonnees)
        if not album:
            album = self.rechercher_album(metadonnees)
        if not album:
            return None
        identifiant = str(UUID(album["id_album"]))
        details = self._requete_json(
            f"https://musicbrainz.org/ws/2/release/{identifiant}",
            {
                "inc": "recordings+artist-credits+labels",
                "fmt": "json",
            },
        )

        if not details:
            details = self._requete_json(
                f"https://musicbrainz.org/ws/2/release/{identifiant}",
                {
                    "inc": "recordings+artist-credits",
                    "fmt": "json",
                },
            )
        if not details:
            return None
        pistes = []
        for disque in details.get("media", []):
            for piste in disque.get("tracks", []):
                enregistrement = piste.get("recording", {})
                credits = (
                    piste.get("artist-credit")
                    or enregistrement.get("artist-credit")
                    or []
                )
                artiste = "".join(
                    a.get("name", "") + a.get("joinphrase", "") for a in credits
                )
                duree = piste.get("length") or enregistrement.get("length") or 0
                pistes.append(
                    {
                        "titre": piste.get("title")
                        or enregistrement.get("title")
                        or "Inconnu",
                        "artiste": artiste or album["artiste"],
                        "duree": duree / 1000,
                        "numero": f'{disque.get("position", 1)}.{piste.get("number", "?")}',
                    }
                )
        return {"album": album, "details": details, "pistes": pistes}

    def rechercher_pochette(self, id_album: str) -> PochettePiste | None:
        """
        Récupère la pochette d'un album.

        :param id_album: Identifiant MusicBrainz de l'album.
        :return: Pochette de l'album, ou None.

        Signature documentaire :
        Arguments :
            id_album : str
        Retour : PochettePiste | None.
        """
        try:
            identifiant = str(UUID(id_album))

        except (ValueError, TypeError, AttributeError):
            return None

        url = f"{URL_COVER_ART}/{identifiant}/front-500"

        reponse = self._requete(url, "image/*")

        if reponse is None:
            return None

        donnees, format_pochette = reponse

        if donnees and format_pochette in ("image/jpeg", "image/png"):
            return PochettePiste(donnees, format_pochette)

        return None

    def enrichir_piste(self, piste: PisteAudio) -> dict:
        """
        Recherche les informations complémentaires d'une piste.

        :param piste: Piste audio à compléter.
        :return: Informations de l'album et paroles de la piste.

        Signature documentaire :
        Arguments :
            piste : PisteAudio
        Retour : dict.
        """
        album = self.rechercher_album(piste.metadonnees)
        paroles = self.rechercher_paroles(piste.metadonnees)

        # Recherche de la pochette si elle est absente
        if album and not piste.pochette.donnees:

            pochette = self.rechercher_pochette(album["id_album"])

            if pochette is not None:
                piste.pochette = pochette

        return {"album": album, "paroles": paroles}
