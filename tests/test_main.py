"""
Tests d'intégration pour l'API Flask.

💡 Concept : Le test client Flask
Flask fournit un client de test qui simule des requêtes HTTP
sans lancer de vrai serveur. C'est plus rapide et plus fiable
que de tester via le réseau.
"""

import json
from app.main import app


class TestAPI:
    """Tests de l'API REST."""

    def setup_method(self):
        """Configure le client de test Flask."""
        # TESTING = True active les messages d'erreur détaillés
        app.config["TESTING"] = True
        self.client = app.test_client()

    # ── Health Check ──

    def test_health_endpoint(self):
        """
        💡 LE TEST LE PLUS IMPORTANT
        Si le health check échoue, Docker/K8s considèrent
        que l'application est morte et la redémarrent.
        """
        response = self.client.get("/health")
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data["status"] == "healthy"
        assert data["service"] == "netpulse"

    # ── API Endpoints ──

    def test_api_check(self):
        """L'endpoint /api/check doit retourner des résultats."""
        response = self.client.get("/api/check")
        assert response.status_code == 200

        data = json.loads(response.data)
        assert "timestamp" in data
        assert "hosts" in data

    def test_api_summary(self):
        """L'endpoint /api/summary doit retourner un résumé."""
        response = self.client.get("/api/summary")
        assert response.status_code == 200

        data = json.loads(response.data)
        assert "total" in data
        assert "health_pct" in data

    def test_api_hosts(self):
        """L'endpoint /api/hosts doit lister les hôtes."""
        response = self.client.get("/api/hosts")
        assert response.status_code == 200

        data = json.loads(response.data)
        assert "hosts" in data

    def test_api_history(self):
        """L'endpoint /api/history doit retourner l'historique."""
        response = self.client.get("/api/history")
        assert response.status_code == 200

        data = json.loads(response.data)
        assert "history" in data

    # ── Dashboard ──

    def test_dashboard_loads(self):
        """La page d'accueil doit se charger (HTTP 200)."""
        response = self.client.get("/")
        assert response.status_code == 200
        # Vérifie que c'est bien du HTML avec notre titre
        assert b"NetPulse" in response.data
