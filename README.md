# m365-reports

Audit et rapport du tenant Microsoft 365 dans un cadre de projet de migration.

`m365-reports` collecte un instantané d'un tenant Microsoft 365 (utilisateurs,
groupes, licences) et génère des livrables d'audit : un rapport HTML, un export
CSV des utilisateurs et une synthèse JSON. L'outil fonctionne **hors ligne** avec
un jeu de données synthétique, ou **en direct** contre Microsoft Graph.

## Prérequis

- Python ≥ 3.10

## Installation

```bash
bash .cursor/install.sh          # crée .venv et installe le paquet
source .venv/bin/activate
```

## Utilisation

### Mode démo (hors ligne, aucune donnée réelle)

```bash
m365-reports --source sample --output reports
# ouvre reports/report.html
```

### Mode direct (Microsoft Graph)

Nécessite une inscription d'application Entra ID avec les permissions
applicatives `User.Read.All`, `Group.Read.All`, `Organization.Read.All`, puis :

```bash
export M365_TENANT_ID=...
export M365_CLIENT_ID=...
export M365_CLIENT_SECRET=...
m365-reports --source live --output reports
```

## Développement

```bash
source .venv/bin/activate
pytest                            # exécute la suite de tests
```

## Structure

```
src/m365_reports/
  cli.py            # point d'entrée CLI
  collectors.py     # sélection de la source (sample / live)
  sample_data.py    # tenant synthétique pour la démo/les tests
  graph_client.py   # collecte en direct via Microsoft Graph
  report.py         # calcul des métriques + rendu HTML/CSV/JSON
tests/              # tests pytest
```

## Prévisualisation dans Cursor

L'environnement Cloud Agent (`.cursor/environment.json`) lance un terminal
`reports-server` qui génère le rapport d'exemple et le sert sur le port 8000
(`http://localhost:8000/report.html`).
