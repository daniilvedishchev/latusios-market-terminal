# Latusios Market Terminal

Application Python qui récupère des données de marché, calcule des indicateurs de performance et de risque, puis les affiche dans un dashboard Dash.

Projet final MarketPulse, ESILV A4 Ingénierie Financière.

Le cahier des charges est dans [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md).

## Univers étudié

| Rôle | Nom | Symbole dans l'appli | Ticker Yahoo | Place de cotation |
|---|---|---|---|---|
| Indice de référence | CAC 40 | `CAC40` | `^FCHI` | Euronext Paris |
| Instrument A | BNP Paribas | `BNP` | `BNP.PA` | Euronext Paris |
| Instrument B | Société Générale | `SG` | `GLE.PA` | Euronext Paris |

Les trois séries sont en euros, quotidiennes, et comparées sur leurs dates communes.

## Fonctionnalités

Le dashboard a six onglets :

- **Comparison** : BNP Paribas, Société Générale et CAC 40 en base 100 sur leurs dates communes, rendement de chaque série et écart de chaque banque face à l'indice
- **Market Overview** : prix en chandeliers, volumes, dernier cours, volatilité annuelle
- **Performance** : rendement annualisé, Sharpe, Sortino, drawdown, rendements cumulés
- **Portfolio** : portefeuille équipondéré de plusieurs instruments, corrélations
- **Risk Monitor** : VaR historique, gaussienne, KDE et Monte Carlo, Expected Shortfall
- **Backtesting** : backtest de la VaR avec les tests de Kupiec et de Christoffersen

On peut choisir l'instrument, la période d'analyse et le niveau de confiance.

## Installation

Il faut Python 3.12 ou plus récent et un terminal Linux ou macOS.

```bash
git clone https://github.com/daniilvedishchev/latusios-market-terminal.git
cd latusios-market-terminal
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Aucun identifiant privé n'est nécessaire. Les données viennent de Yahoo Finance.

## Lancer l'application

Avec Gunicorn (recommandé) :

```bash
./scripts/run.sh
```

Puis ouvrir http://127.0.0.1:8050. Le port, l'adresse et le nombre de workers se changent avec les variables `PORT`, `HOST` et `WORKERS`, par exemple `PORT=9000 ./scripts/run.sh`.

Avec le serveur de développement de Dash :

```bash
python -m src.app.main
```

Avec Docker :

```bash
docker compose up --build
```

Le conteneur redémarre tout seul s'il plante (`restart: unless-stopped`).

## Tests et qualité du code

```bash
pytest -q
ruff check .
ruff format --check .
```

Les tests n'utilisent pas Internet : un faux fournisseur renvoie des séries de prix fixes, et toute connexion réseau est bloquée pendant les tests. Il y a des tests unitaires, des tests d'intégration (données → analytics → risque), des tests de l'interface Dash et des tests de non-régression.

## Intégration continue

À chaque Pull Request et à chaque push sur `main`, GitHub Actions lance trois jobs dans l'ordre :

1. **lint** : `ruff check` et `ruff format --check`
2. **tests** : `pytest -q`
3. **docker** : construction de l'image, lancement du conteneur et vérification que le dashboard répond

Un job rouge arrête les suivants.

## Architecture

```text
src/
├── data/        sources Yahoo et Bloomberg, cache Parquet, service avec repli
├── analytics/   rendements, volatilité, performance, portefeuille
├── risk/        VaR, Expected Shortfall, backtesting
└── app/         layout, callbacks et graphiques Dash
tests/           tests unitaires, intégration, interface, non-régression
scripts/run.sh   lancement avec Gunicorn
```

## Données

- **Source principale** : Yahoo Finance via `yfinance`, prix quotidiens OHLCV non ajustés des dividendes.
- **Bloomberg** : un adaptateur existe, mais il n'est utilisé que si le terminal Bloomberg et le paquet `xbbg` sont disponibles. Sinon, l'application passe automatiquement à Yahoo.
- **Cache** : les données téléchargées sont gardées une heure dans `data/cache/` (ce dossier n'est pas suivi par Git).
- Les jeux de données des tests sont des séries fictives. Ils ne sont jamais présentés comme des données réelles.

## Limites connues

- Les rendements sont calculés sur les clôtures non ajustées des dividendes, ce qui sous-estime un peu la performance des banques.
- Le backtesting de la VaR demande plus de 250 rendements. Avec la période par défaut d'un an, il peut demander de choisir une période plus longue.
- Les instruments de devises différentes ne peuvent pas être combinés dans le portefeuille (pas de conversion de change).
- Si Yahoo Finance ne répond pas et que le cache est vide, le dashboard affiche un message d'erreur.

## Équipe

| Membre | GitHub | Rôle |
|---|---|---|
| Daniil Vedishchev | [@daniilvedishchev](https://github.com/daniilvedishchev) | Référent, couche de données, analytics, risque, dashboard |
| Thomas Delgrange | [@OUIOUIOUINON](https://github.com/OUIOUIOUINON) | Tests, CI, déploiement, documentation, version |
