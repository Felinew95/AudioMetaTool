"""
Module : test_recherche_api.py

Description : Ce module permet de tester les méthodes de recherche
              des albums, des paroles et des pochettes.

Historique des versions :
    - 1.0 : Création des tests de RechercheAPI.

Auteur : Ammari Menaouer
Version : 1.0
"""

# Importation des modules
import unittest
from unittest.mock import patch
from urllib.error import URLError

from src.library.donnees.MetadonneesAudio import MetadonneesAudio
from src.library.donnees.PisteAudio import PisteAudio
from src.library.donnees.PochettePiste import PochettePiste
from src.library.traitement.RechercheAPI import RechercheAPI


class TestRechercheAPI(unittest.TestCase):
    """
    Classe de test des méthodes de RechercheAPI.
    """

    def setUp(self) -> None:
        """Initialise les données utilisées pour les tests."""
        self.api = RechercheAPI()

        self.metas = MetadonneesAudio(
            "Titre", "Artiste", "Album", "Inconnu",
            0, 1, 180, "Artiste", "Inconnu"
        )

        self.piste = PisteAudio(
            "test.mp3", 1, self.metas,
            PochettePiste(b"", "Inconnu")
        )

        self.id_album = "76df3287-6cda-33eb-8e9a-044b5e15ffdd"

        self.album = {
            "recordings": [{
                "title": "Titre",
                "artist-credit": [{"name": "Artiste"}],
                "length": 180000,
                "releases": [{
                    "id": self.id_album,
                    "title": "Album",
                    "date": "2020-01-01"
                }]
            }]
        }

    def test_recherche_album(self) -> None:
        """Teste la recherche d'un album."""
        with patch.object(self.api, "_requete_json", return_value=self.album):
            resultat = self.api.rechercher_album(self.metas)

        self.assertEqual(resultat["album"], "Album")
        self.assertEqual(resultat["annee"], 2020)
        self.assertEqual(resultat["id_album"], self.id_album)

    def test_album_different(self) -> None:
        """Teste la recherche d'un album différent."""
        self.metas.album = "Autre album"

        with patch.object(self.api, "_requete_json", return_value=self.album):
            resultat = self.api.rechercher_album(self.metas)

        self.assertIsNone(resultat)

    def test_artiste_inconnu(self) -> None:
        """Teste la recherche avec un artiste inconnu."""
        self.metas.artiste = "Inconnu"

        self.assertIsNone(self.api.rechercher_album(self.metas))
        self.assertIsNone(self.api.rechercher_paroles(self.metas))

    def test_recherche_paroles(self) -> None:
        """Teste la recherche des paroles."""
        donnees = {"plainLyrics": "Paroles de test"}

        with patch.object(self.api, "_requete_json", return_value=donnees):
            resultat = self.api.rechercher_paroles(self.metas)

        self.assertEqual(resultat, "Paroles de test")

    def test_recherche_pochette(self) -> None:
        """Teste la récupération d'une pochette."""
        donnees = (b"image", "image/jpeg")

        with patch.object(self.api, "_requete", return_value=donnees):
            resultat = self.api.rechercher_pochette(self.id_album)

        self.assertEqual(resultat.donnees, b"image")
        self.assertEqual(resultat.format_pochette, "image/jpeg")

    def test_enrichissement(self) -> None:
        """Teste l'ajout d'une pochette à une piste."""
        pochette = PochettePiste(b"image", "image/jpeg")

        with patch.object(self.api, "_requete_json", return_value=self.album):
            with patch.object(self.api, "rechercher_pochette", return_value=pochette):
                self.api.enrichir_piste(self.piste)

        self.assertEqual(self.piste.pochette, pochette)
        self.assertEqual(self.piste.metadonnees.annee, 0)

    def test_erreur_reseau(self) -> None:
        """Teste une erreur de connexion."""
        with patch(
            "src.library.traitement.RechercheAPI.urlopen",
            side_effect=URLError("Connexion impossible")
        ):
            resultat = self.api.rechercher_album(self.metas)

        self.assertIsNone(resultat)

    def test_reponse_json(self) -> None:
        """Teste une réponse JSON invalide."""
        donnees = (b"invalide", "application/json")

        with patch.object(self.api, "_requete", return_value=donnees):
            resultat = self.api.rechercher_album(self.metas)

        self.assertIsNone(resultat)


# Lancement des tests
if __name__ == "__main__":
    unittest.main()