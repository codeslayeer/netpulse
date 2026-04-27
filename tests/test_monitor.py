"""
Tests unitaires pour le module monitor.

💡 Convention de nommage :
- Le fichier commence par test_ (pytest le détecte automatiquement)
- Chaque fonction de test commence par test_
- Le nom décrit CE QUE le test vérifie
"""

from app.monitor import NetworkMonitor


class TestNetworkMonitor:
    """Regroupe tous les tests du NetworkMonitor."""

    def setup_method(self):
        """
        Exécuté AVANT CHAQUE test.
        Crée une instance fraîche du moniteur.

        💡 Concept : Isolation des tests
        Chaque test doit partir d'un état propre.
        Un test ne doit JAMAIS dépendre du résultat d'un autre.
        """
        self.monitor = NetworkMonitor()

    # ── Tests de la structure initiale ──

    def test_initial_hosts_exist(self):
        """Vérifie que les hôtes par défaut sont configurés."""
        assert len(self.monitor.hosts) > 0
        assert "Google DNS" in self.monitor.hosts

    def test_initial_history_empty(self):
        """L'historique doit être vide au démarrage."""
        assert len(self.monitor.history) == 0

    # ── Tests de ping ──

    def test_ping_localhost(self):
        """
        Pinger localhost (127.0.0.1) doit toujours fonctionner.

        💡 Pourquoi localhost ? Parce que ce test doit passer
        même dans un conteneur Docker sans accès réseau externe.
        C'est un test FIABLE et REPRODUCTIBLE.
        """
        result = self.monitor.ping_host("127.0.0.1")
        assert result["status"] == "up"
        assert result["latency_ms"] is not None
        assert result["latency_ms"] >= 0

    def test_ping_invalid_host(self):
        """Un hôte invalide doit retourner 'down'."""
        result = self.monitor.ping_host("192.0.2.1")  # IP réservée, non routable
        assert result["status"] == "down"

    # ── Tests d'ajout/suppression d'hôtes ──

    def test_add_host(self):
        """Ajouter un hôte doit fonctionner."""
        initial_count = len(self.monitor.hosts)
        result = self.monitor.add_host("Localhost", "127.0.0.1")
        assert result is True
        assert len(self.monitor.hosts) == initial_count + 1
        assert "Localhost" in self.monitor.hosts

    def test_add_duplicate_host(self):
        """Ajouter un hôte qui existe déjà doit échouer."""
        result = self.monitor.add_host("Google DNS", "8.8.8.8")
        assert result is False

    def test_remove_host(self):
        """Retirer un hôte doit fonctionner."""
        initial_count = len(self.monitor.hosts)
        result = self.monitor.remove_host("Google DNS")
        assert result is True
        assert len(self.monitor.hosts) == initial_count - 1

    def test_remove_nonexistent_host(self):
        """Retirer un hôte inexistant doit échouer proprement."""
        result = self.monitor.remove_host("N'existe pas")
        assert result is False

    # ── Tests du résumé ──

    def test_summary_empty_history(self):
        """Le résumé sans historique retourne des zéros."""
        summary = self.monitor.get_summary()
        assert summary["total"] == 0
        assert summary["health_pct"] == 0

    # ── Tests de l'historique ──

    def test_history_max_limit(self):
        """L'historique ne doit pas dépasser max_history."""
        self.monitor.max_history = 5
        for _ in range(10):
            self.monitor.check_all_hosts()
        assert len(self.monitor.history) <= 5
