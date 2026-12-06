"""
Module : LecteurAudio.py

Description :
    Ce module définit la classe LecteurAudio permettant de gérer
    la lecture de fichiers audio à l'aide de la bibliothèque Pygame.

    Il permet de démarrer, mettre en pause, reprendre et arrêter
    la lecture d'un fichier audio.

Dépendance :
    - pygame

Historique des versions :
    - 1.0 : Création de la classe LecteurAudio.
    - 1.1 : Ajout de l'attribut fichier et du rafraîchissement
            de la boucle de lecture.
    - 1.2 : Ajout du threading pour permettre l'exécution
            de la lecture audio dans un thread séparé.
    - 1.3 : Gestion de l'interruption par Ctrl+C (KeyboardInterrupt)
            pour arrêter proprement la lecture
    - 1.4 : Ajout de la lecture non bloquante pour l'interface
        graphique, du contrôle du volume et de la position
        de lecture. Correction de la gestion de la pause.

Auteurs : Menaouer Ammari, Alexandre Burin, Nassim BERRANDOU
Version : 1.4
Révision documentaire : 05/12/2026 (sans modification fonctionnelle).
Licence : GNU General Public License v3.0 (GPL-3.0-only)
Compilation : python -m py_compile src/library/traitement/LecteurAudio.py
Exécution : Module importé ; pas de lancement autonome prévu.
"""

# Importation des modules
import pygame

from src.config.constantes import FREQUENCE_RAFRAICHISSEMENT
from threading import Thread


class LecteurAudio(Thread):
    """
    Classe permettant de gérer la lecture de fichiers audio.

    Elle permet de charger et lire un fichier audio, de mettre en pause
    la lecture, de la reprendre et de l'arrêter à l'aide de la bibliothèque
    pygame.

    Attributs d'instance :
        _fichier (str) : Chemin du fichier audio.
        _arrete (bool) : État d'arrêt de la lecture.
        _en_pause (bool) : État de pause de la lecture.

    :pre: La bibliothèque pygame doit être installée.
    :pre: Le fichier audio doit être accessible et dans un format pris en charge.

    Attributs de classe déclarés :
        fichier : property
    Attributs d’instance affectés dans la classe :
        _fichier : str
        _arrete : bool
        _en_pause : bool
    Prototypes déclarés :
        __init__(self, fichier: str) -> None
        demarrer(self) -> None
        est_en_lecture(self) -> bool
        obtenir_position(self) -> float
        regler_volume(self, volume: float) -> None
        _get_fichier(self) -> str
        _set_fichier(self, fichier: str) -> None
        run(self) -> None
        lire(self) -> None
        pause(self) -> None
        reprendre(self) -> None
        arreter(self) -> None
    """

    def __init__(self, fichier: str) -> None:
        """
        Initialise le lecteur audio et configure le mixer de pygame.

        :param fichier (str): Chemin vers le fichier audio à lire.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            fichier : str
        Retour : None.
        """
        super().__init__()
        self._fichier: str = fichier
        self._arrete: bool = False
        self._en_pause: bool = False

        # Initialisation du mixer audio
        pygame.mixer.init()

    def demarrer(self) -> None:
        """
        Démarre la lecture sans bloquer le programme appelant.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._arrete = False
        self._en_pause = False

        pygame.mixer.music.load(self._fichier)
        pygame.mixer.music.play()

    def est_en_lecture(self) -> bool:
        """
        Indique si une lecture audio est en cours.

        :return: True si le morceau est en cours de lecture.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : bool.
        """
        return pygame.mixer.music.get_busy()

    def obtenir_position(self) -> float:
        """
        Retourne le temps de lecture écoulé en secondes.

        :return: Position de lecture en secondes.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : float.
        """
        return max(0, pygame.mixer.music.get_pos()) / 1000

    def regler_volume(self, volume: float) -> None:
        """
        Modifie le volume du lecteur audio.

        :param volume: Volume compris entre 0 et 1.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            volume : float
        Retour : None.
        """
        pygame.mixer.music.set_volume(max(0.0, min(1.0, volume)))

    def _get_fichier(self) -> str:
        """
        Retourne le chemin du fichier.

        :return: Chemin du fichier.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : str.
        """
        return self._fichier

    def _set_fichier(self, fichier: str) -> None:
        """
        Modifie le chemin du fichier.

        :param fichier: Nouveau chemin du fichier.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            fichier : str
        Retour : None.
        """
        self._fichier = fichier

    def run(self) -> None:
        """
        Démarre l'exécution du thread et lance la lecture audio.

        :return: Aucun retour.
        :rtype: None

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self.lire()

    def lire(self) -> None:
        """
        Charge et démarre la lecture du fichier audio.

        La méthode maintient le programme en attente tant que la lecture
        est en cours, avec un rafraîchissement limité à 10 itérations
        par seconde. La lecture peut être interrompue par un Ctrl+C
        ou par un appel à la méthode arreter().

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        try:
            # Initialisation de la lecture
            self.demarrer()

            # Lecture du fichier
            horloge = pygame.time.Clock()
            while (
                pygame.mixer.music.get_busy() or self._en_pause
            ) and not self._arrete:
                horloge.tick(FREQUENCE_RAFRAICHISSEMENT)
        except KeyboardInterrupt:
            print("\nLecture interrompue.")
        finally:
            # Arrêt propre
            pygame.mixer.music.stop()

    def pause(self) -> None:
        """
        Met en pause la lecture du fichier audio.

        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._en_pause = True
        pygame.mixer.music.pause()

    def reprendre(self) -> None:
        """
        Reprend la lecture du fichier audio après une mise en pause.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._en_pause = False
        pygame.mixer.music.unpause()

    def arreter(self) -> None:
        """
        Arrête définitivement la lecture du fichier audio en cours.
        :return: Aucun retour.

        Signature documentaire :
        Arguments :
            Aucun argument explicite.
        Retour : None.
        """
        self._arrete = True
        self._en_pause = False

        if pygame.mixer.get_init() is not None:
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()

    # Définition des propriétés
    fichier: property = property(_get_fichier, _set_fichier)
