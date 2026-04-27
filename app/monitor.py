"""
Module de monitoring réseau.
Gère le ping des hôtes et le stockage de l'historique.
"""

import time
import subprocess
import platform
from datetime import datetime


class NetworkMonitor:
    """
    Monitore l'état de plusieurs hôtes réseau.

    Pourquoi une classe et pas juste des fonctions ?
    → On a besoin de stocker l'état (historique, liste d'hôtes).
      Une classe regroupe données + comportements.
    """

    def __init__(self):
        # Dictionnaire des hôtes à surveiller
        # Format : { "nom": "adresse" }
        self.hosts = {
            "Google DNS": "8.8.8.8",
            "Cloudflare DNS": "1.1.1.1",
            "Quad9 DNS": "9.9.9.9",
        }
        # Historique des résultats (en mémoire pour simplifier)
        # En production, ce serait une base de données
        self.history = []
        # Nombre max de résultats gardés en mémoire
        self.max_history = 100

    def ping_host(self, host_address):
        """
        Ping un hôte et retourne le temps de réponse.

        Pourquoi subprocess au lieu de ping3 ?
        → ping3 nécessite les droits root pour les raw sockets.
          subprocess appelle la commande ping du système, qui a
          déjà les permissions nécessaires (setuid).

        Args:
            host_address: Adresse IP ou nom de domaine à pinger

        Returns:
            dict: {"status": "up"/"down", "latency_ms": float/None}
        """
        # Détecte l'OS pour adapter la commande ping
        # Windows utilise -n, Linux/Mac utilisent -c
        param = "-n" if platform.system().lower() == "windows" else "-c"

        try:
            start_time = time.time()

            # Lance la commande ping avec un timeout de 2 secondes
            # -c 1 : envoie un seul paquet
            # -W 2 : timeout de 2 secondes
            result = subprocess.run(
                ["ping", param, "1", "-W", "2", host_address],
                capture_output=True,  # Capture stdout et stderr
                text=True,            # Retourne des strings (pas des bytes)
                timeout=5             # Timeout Python (sécurité)
            )

            elapsed = (time.time() - start_time) * 1000  # Convertit en ms

            if result.returncode == 0:
                return {"status": "up", "latency_ms": round(elapsed, 2)}
            else:
                return {"status": "down", "latency_ms": None}

        except (subprocess.TimeoutExpired, Exception):
            # Le ping a pris trop de temps ou une erreur s'est produite
            return {"status": "down", "latency_ms": None}

    def check_all_hosts(self):
        """
        Vérifie tous les hôtes et enregistre les résultats.

        Returns:
            dict: Résultats pour chaque hôte avec timestamp
        """
        results = {
            "timestamp": datetime.now().isoformat(),
            "hosts": {}
        }

        for name, address in self.hosts.items():
            results["hosts"][name] = self.ping_host(address)
            results["hosts"][name]["address"] = address

        # Ajoute à l'historique
        self.history.append(results)

        # Garde seulement les N derniers résultats
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]

        return results

    def get_summary(self):
        """
        Retourne un résumé : combien d'hôtes sont up/down.

        Returns:
            dict: {"total": int, "up": int, "down": int, "health_pct": float}
        """
        if not self.history:
            return {"total": 0, "up": 0, "down": 0, "health_pct": 0}

        latest = self.history[-1]
        total = len(latest["hosts"])
        up = sum(
            1 for h in latest["hosts"].values() if h["status"] == "up"
        )

        return {
            "total": total,
            "up": up,
            "down": total - up,
            "health_pct": round((up / total) * 100, 1) if total > 0 else 0
        }

    def add_host(self, name, address):
        """
        Ajoute un hôte à surveiller.

        Args:
            name: Nom lisible (ex: "Mon Serveur")
            address: IP ou domaine (ex: "192.168.1.1")

        Returns:
            bool: True si ajouté, False si le nom existe déjà
        """
        if name in self.hosts:
            return False
        self.hosts[name] = address
        return True

    def remove_host(self, name):
        """
        Retire un hôte de la surveillance.

        Returns:
            bool: True si retiré, False si le nom n'existe pas
        """
        if name not in self.hosts:
            return False
        del self.hosts[name]
        return True