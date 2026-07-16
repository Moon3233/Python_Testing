# GUDLFT Registration Portal

Application web de réservation de places en compétition pour les secrétaires de clubs sportifs régionaux. Projet 11 — OpenClassrooms.

**Repository :** https://github.com/Moon3233/Python_Testing  
**Branche de livraison :** [QA](https://github.com/Moon3233/Python_Testing/tree/QA)

---

## Sommaire

1. [Présentation](#présentation)
2. [Technologies](#technologies)
3. [Installation](#installation)
4. [Lancement](#lancement)
5. [Structure du projet](#structure-du-projet)
6. [Données (JSON)](#données-json)
7. [Fonctionnalités](#fonctionnalités)
8. [Structure Git](#structure-git)
9. [Tests](#tests)
10. [Performance](#performance)
11. [Rapports](#rapports)

---

## Présentation

POC léger permettant aux secrétaires de clubs de :

- se connecter par email ;
- consulter leurs points et les compétitions à venir ;
- réserver des places (1 point = 1 place) ;
- se déconnecter ;
- consulter un **tableau public** des points de tous les clubs (Phase 2).

Les données sont stockées dans des fichiers JSON (pas de base de données).

---

## Technologies

| Technologie | Version | Usage |
|-------------|---------|-------|
| Python | 3.x+ | Langage |
| [Flask](https://flask.palletsprojects.com/en/1.1.x/) | 1.1.2 | Framework web |
| [pytest](https://docs.pytest.org/) | 9.x | Tests |
| [coverage](https://coverage.readthedocs.io/) | 7.x | Couverture de code |
| [Locust](https://locust.io/) | 2.x | Tests de performance |

---

## Installation

```bash
# Cloner le fork
git clone https://github.com/Moon3233/Python_Testing.git
cd Python_Testing

# Créer et activer l'environnement virtuel
python3 -m venv .
source bin/activate

# Installer les dépendances applicatives
pip install -r requirements.txt

# Installer les outils de test et de performance
pip install pytest coverage locust
```

---

## Lancement

```bash
source bin/activate
export FLASK_APP=server.py
export FLASK_ENV=development   # active le rechargement automatique
flask run
```

L'application est accessible sur **http://127.0.0.1:5000/**

### Comptes de test

Les emails acceptés sont définis dans `clubs.json` :

| Club | Email | Points |
|------|-------|--------|
| Simply Lift | `john@simplylift.co` | 13 |
| Iron Temple | `admin@irontemple.com` | 4 |
| She Lifts | `kate@shelifts.co.uk` | 12 |

### Routes principales

| Route | Méthode | Accès | Description |
|-------|---------|-------|-------------|
| `/` | GET | Public | Page de connexion |
| `/showSummary` | GET, POST | POST public / GET protégé | Connexion + tableau de bord |
| `/book/<competition>/<club>` | GET | Connecté | Formulaire de réservation |
| `/purchasePlaces` | GET, POST | POST protégé | Traitement de la réservation |
| `/clubsPoints` | GET | Public | Tableau des points (Phase 2) |
| `/logout` | GET | Connecté | Déconnexion |

---

## Structure du projet

```
Python_Testing/
├── server.py              # Application Flask (routes, logique métier)
├── clubs.json             # Données des clubs
├── competitions.json      # Données des compétitions
├── locustfile.py          # Scénarios de test de performance
├── pytest.ini             # Configuration pytest
├── .coveragerc            # Configuration couverture de code
├── requirements.txt       # Dépendances applicatives
├── templates/
│   ├── index.html         # Page de connexion
│   ├── welcome.html       # Tableau de bord secrétaire
│   ├── booking.html       # Formulaire de réservation
│   └── clubs_points.html  # Tableau public des points
├── tests/
│   ├── conftest.py        # Fixtures partagées
│   ├── unit/              # Tests unitaires (19)
│   ├── integration/       # Tests d'intégration (22)
│   └── functional/        # Tests fonctionnels (1)
└── reports/
    ├── rapport_tests.txt
    ├── rapport_performance.txt
    └── locust_output.txt
```

---

## Données (JSON)

L'application charge `clubs.json` et `competitions.json` au démarrage. Les modifications (déduction de points, de places) sont effectuées **en mémoire** — un redémarrage du serveur restaure les données d'origine.

`competitions.json` contient des compétitions passées (2020, 2026) et à venir (2026–2027) pour tester le filtrage par date.

---

## Fonctionnalités

### Phase 1 — Correctifs et cœur métier

- Gestion des erreurs à la connexion (email inconnu)
- Session Flask + déconnexion effective (`@login_required`)
- Validation des réservations :
  - 1 point = 1 place
  - Maximum 12 places cumulées par club et par compétition
  - Vérification des places disponibles et du solde de points
- Affichage des compétitions à venir uniquement

### Phase 2 — Transparence et performance

- Tableau public des points (`/clubsPoints`), accessible sans connexion
- Tests de performance Locust (6 utilisateurs, seuils 5 s / 2 s)

---

## Structure Git

Conformément au [guide de développement](https://github.com/OpenClassrooms-Student-Center/Python_Testing) :

```
master                          → code stable d'origine
│
├── bug/email-login-crash       → crash IndexError sur email inconnu
├── bug/logout-session          → session Flask + déconnexion
├── bug/booking-validation      → validation des réservations
├── bug/past-competitions       → filtrage compétitions passées
├── feature/points-display      → tableau public des points (Phase 2)
├── feature/tests               → suite pytest (99 % couverture)
├── feature/locust-performance  → tests Locust + rapport perf
│
└── QA                          → branche de livraison (regroupe tout)
```

**Convention de nommage des branches :** `<bug|feature|improvement>/nom-descriptif`

La branche `QA` ne se merge **pas** dans `master` — elle sert uniquement à la relecture.

---

## Tests

```bash
source bin/activate

# Lancer tous les tests
pytest

# Avec couverture de code
coverage run -m pytest
coverage report

# Rapport HTML détaillé (optionnel)
coverage html    # → ouvrir htmlcov/index.html
```

**Résultats actuels :** 42 tests, 100 % de réussite, **99 % de couverture** sur `server.py`.

| Dossier | Tests | Périmètre |
|---------|-------|-----------|
| `tests/unit/` | 19 | Validation métier, dates, helpers |
| `tests/integration/` | 22 | Routes Flask, auth, réservation |
| `tests/functional/` | 1 | Parcours secrétaire complet |

---

## Performance

```bash
# Terminal 1 : lancer Flask
flask run

# Terminal 2 : test de charge (6 utilisateurs, 30 secondes)
locust -f locustfile.py --headless -u 6 -r 2 --run-time 30s \
       --host http://127.0.0.1:5000
```

**Critères Phase 2 :**

| Métrique | Seuil | Résultat |
|----------|-------|----------|
| Liste des compétitions | < 5 s | ✅ ~6 ms max |
| Mise à jour des points | < 2 s | ✅ ~6 ms max |

Interface web Locust (optionnel) : `locust -f locustfile.py --host http://127.0.0.1:5000` → http://localhost:8089

---

## Rapports

| Fichier | Contenu |
|---------|---------|
| `reports/rapport_tests.txt` | Rapport détaillé des 42 tests pytest |
| `reports/rapport_performance.txt` | Rapport des tests Locust |
| `reports/locust_output.txt` | Sortie brute Locust |

---

## Ressources

- [Documentation Flask 1.1](https://flask.palletsprojects.com/en/1.1.x/)
- [Documentation pytest](https://docs.pytest.org/)
- [Documentation Locust](https://docs.locust.io/)
- [Documentation coverage](https://coverage.readthedocs.io/)
- [Guide JSON](https://www.tutorialspoint.com/json/json_quick_guide.htm)
