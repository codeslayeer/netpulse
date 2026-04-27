"""
Point d'entrée de l'application NetPulse.
Expose une API REST et un dashboard web.

Concepts DevOps illustrés ici :
- Health check endpoint (/health) : utilisé par Docker et les
  orchestrateurs pour savoir si l'app est vivante.
- Séparation API/UI : l'API peut être testée automatiquement,
  l'UI est un bonus visuel.
"""

from flask import Flask, jsonify, render_template
from app.monitor import NetworkMonitor

# Crée l'application Flask
app = Flask(__name__)

# Instance unique du moniteur (singleton simple)
monitor = NetworkMonitor()


# ──────────────────────────────────────────────
# HEALTH CHECK — Le endpoint le plus important en DevOps !
# ──────────────────────────────────────────────
@app.route("/health")
def health():
    """
    Endpoint de health check.

    💡 CONCEPT CLÉ : Tout conteneur en production DOIT avoir
    un health check. C'est ainsi que Docker, Kubernetes, et les
    load balancers savent si ton app fonctionne.

    Convention : retourne HTTP 200 + {"status": "healthy"}
    """
    return jsonify({"status": "healthy", "service": "netpulse"}), 200


# ──────────────────────────────────────────────
# API REST — Endpoints JSON pour les machines
# ──────────────────────────────────────────────
@app.route("/api/check")
def api_check():
    """Lance un check de tous les hôtes et retourne les résultats."""
    results = monitor.check_all_hosts()
    return jsonify(results)


@app.route("/api/summary")
def api_summary():
    """Retourne le résumé de santé du réseau."""
    summary = monitor.get_summary()
    return jsonify(summary)


@app.route("/api/history")
def api_history():
    """Retourne l'historique des checks."""
    return jsonify({"history": monitor.history})


@app.route("/api/hosts")
def api_hosts():
    """Liste les hôtes surveillés."""
    return jsonify({"hosts": monitor.hosts})


# ──────────────────────────────────────────────
# DASHBOARD WEB — Interface visuelle
# ──────────────────────────────────────────────
@app.route("/")
def dashboard():
    """
    Page principale avec le dashboard.
    Lance un check et affiche les résultats.
    """
    results = monitor.check_all_hosts()
    summary = monitor.get_summary()
    return render_template(
        "dashboard.html",
        results=results,
        summary=summary
    )


# ──────────────────────────────────────────────
# Point d'entrée
# ──────────────────────────────────────────────
if __name__ == "__main__":
    # ⚠️ debug=True UNIQUEMENT en développement, JAMAIS en production
    # En production, on utilisera gunicorn (voir Dockerfile)
    app.run(host="0.0.0.0", port=5000, debug=True)