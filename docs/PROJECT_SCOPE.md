# Cahier des charges : Latusios Market Terminal

## 1. Équipe

| Membre | GitHub | Rôle |
|---|---|---|
| Daniil Vedishchev | daniilvedishchev | Référent, phases 0 à 4 |
| Thomas Delgrange | OUIOUIOUINON | Phases 5 à 8 |

Dépôt : https://github.com/daniilvedishchev/latusios-market-terminal

Statut : choix des instruments à valider par l'intervenant.

## 2. Question financière

Est-ce que les deux grandes banques françaises BNP Paribas et Société Générale font mieux ou moins bien que le marché français dans son ensemble, et avec quel niveau de risque ?

Les comparer au CAC 40 permet de voir si investir dans une banque rapporte plus que l'indice, et si ce surplus compense un risque plus élevé. Le public visé est un étudiant ou un investisseur particulier qui veut une vue rapide et lisible.

## 3. Univers

| Rôle | Nom | Ticker Yahoo | Ticker Bloomberg | Place | Devise |
|---|---|---|---|---|---|
| Indice | CAC 40 | `^FCHI` | `CAC Index` | Euronext Paris | EUR |
| Instrument A | BNP Paribas | `BNP.PA` | `BNP FP Equity` | Euronext Paris | EUR |
| Instrument B | Société Générale | `GLE.PA` | `GLE FP Equity` | Euronext Paris | EUR |

Pourquoi ce choix : les deux banques font partie du CAC 40, cotent sur la même place, dans la même devise et avec le même calendrier. La comparaison est donc directe, sans conversion de change ni décalage de jours fériés. Apple, utilisé en TD, n'est pas retenu.

Source : Yahoo Finance, accessible sans identifiant. Bloomberg est prévu en option si un terminal est disponible.

## 4. Période, fréquence et données

- Période cible : un an d'historique, choisie dans le sélecteur de dates.
- Fréquence : quotidienne, jours de cotation uniquement.
- Champs : ouverture, plus haut, plus bas, clôture, volume.
- Prix utilisés pour les calculs : clôture non ajustée (`auto_adjust=False`). Les dividendes ne sont donc pas réintégrés, ce qui sous-estime un peu la performance des banques, qui versent des dividendes importants.
- Jours non cotés : ils n'apparaissent pas dans les séries. Les trois séries sont comparées uniquement sur leurs dates communes (jointure interne).
- Valeurs manquantes : les lignes sans prix sont retirées, les prix négatifs ou nuls sont refusés, et les doublons de dates déclenchent une erreur.

## 5. Indicateurs et graphiques

Indicateurs prévus : rendement sur la période, rendement annualisé, volatilité annualisée, écart de performance de chaque banque face au CAC 40, Sharpe, drawdown maximal, VaR et Expected Shortfall.

Graphiques prévus : courbes des trois séries en base 100, prix en chandeliers, volumes, rendements cumulés, drawdown, distribution des rendements, backtest de la VaR.

Page Dash : un bandeau de contrôles en haut (instrument, période, niveau de confiance), une ligne de cartes avec les indicateurs, puis les graphiques. Les onglets séparent marché, performance, portefeuille, risque et backtesting.

Interactions minimum : choix de la période et de l'instrument.

## 6. Backlog

Les tâches sont suivies dans les [Issues GitHub](https://github.com/daniilvedishchev/latusios-market-terminal/issues). Chaque tâche a un développeur, un reviewer différent, une branche et une Pull Request liée.

| Phase | Contenu | Développeur | Reviewer | Suivi |
|---|---|---|---|---|
| 0 | Dépôt et architecture | daniilvedishchev | OUIOUIOUINON | historique Git |
| 1 | Couche de données, Bloomberg, repli, cache | daniilvedishchev | OUIOUIOUINON | PR #1 à #4 |
| 2 | Moteur d'analytics | daniilvedishchev | OUIOUIOUINON | PR #5 |
| 3 et 4 | Moteur de risque et dashboard | daniilvedishchev | OUIOUIOUINON | PR #7 |
| 5 | Tests d'intégration, interface, non-régression | OUIOUIOUINON | daniilvedishchev | Issue #8, PR #9 |
| 6 | GitHub Actions et protection de main | OUIOUIOUINON | daniilvedishchev | Issue #10, PR #11 |
| 7 | Gunicorn, Docker, script de lancement | OUIOUIOUINON | daniilvedishchev | Issue #12, PR #13 |
| 8 | Documentation et version v1.0.0 | OUIOUIOUINON | daniilvedishchev | Issue de la phase 8 |

## 7. Lancement et tests

Voir le [README](../README.md). En résumé :

```bash
pip install -r requirements.txt
./scripts/run.sh
pytest -q
```

## 8. Risques et exclusions

Risques :

- Yahoo Finance peut être indisponible ou limiter les requêtes. Le cache d'une heure et les messages d'erreur du dashboard limitent l'impact, et les tests n'en dépendent pas.
- Bloomberg demande un terminal et une licence. Il reste optionnel.
- Les prix non ajustés des dividendes faussent un peu la comparaison avec l'indice.

Exclusions :

- pas de données en temps réel
- pas de conversion de change entre devises
- pas de conseil en investissement
