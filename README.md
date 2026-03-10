# Financial Reporter

**Générateur de rapports financiers mensuels automatiques** pour PME et services comptables.
Pipeline complet : Excel → Base de données → KPIs → PDF professionnel → Envoi par mail.

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![PDF](https://img.shields.io/badge/xhtml2pdf-PDF-red)
![License](https://img.shields.io/badge/License-MIT-green)

---

## Valeur Métier

- **Gain de temps** : 2 à 4h de travail manuel par mois remplacées par une exécution automatique
- **Zéro erreur humaine** sur les calculs de KPIs (CA, charges, marge, évolution)
- **Rapport PDF professionnel** avec graphiques intégrés, envoyé automatiquement le 1er de chaque mois

---

## Stack Technique

| Brique | Outil | Rôle |
|--------|-------|------|
| Lecture Excel | pandas + openpyxl | Import des données brutes |
| Base de données | SQLite + SQLAlchemy | Stockage structuré et portable |
| Calcul KPIs | pandas | Agrégations et indicateurs financiers |
| Graphiques | matplotlib + seaborn | Courbes, camemberts, histogrammes |
| Export PDF | xhtml2pdf + Jinja2 | Template HTML → PDF professionnel |
| Envoi mail | smtplib + email | SMTP Gmail/Outlook natif Python |
| Planification | APScheduler | Tâche automatique mensuelle |
| Config | python-dotenv | Variables sensibles hors du code |
| Tests | pytest | Couverture des fonctions critiques |

---

## Installation

### 1. Cloner le projet

```bash
git clone https://github.com/votre-username/financial-reporter.git
cd financial-reporter
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
source .venv/bin/activate      # Linux / Mac
.venv\Scripts\activate         # Windows
```

> **Note :** Python **3.12** est recommandé. La version 3.14 peut poser des problèmes de compatibilité avec certaines dépendances.

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

```bash
cp .env.example .env
# Éditer .env avec vos identifiants SMTP
```

### 5. Générer les données de test (optionnel)

```bash
python generate_sample_data.py
```

---

## Utilisation

### Import Excel + génération du rapport complet

```bash
python main.py --month 2025-02 --file data/raw/2025-02_transactions.xlsx
```

### Génération du rapport sans import (données déjà en base)

```bash
python main.py --month 2025-02
```

### Import seulement, sans générer le rapport

```bash
python main.py --month 2025-02 --file data/raw/2025-02_transactions.xlsx --no-report
```

### Envoi d'un rapport déjà généré

```bash
python main.py --month 2025-02 --send-only
```

### Lancer le scheduler automatique

```bash
python scheduler.py
```

> Le scheduler lance automatiquement le pipeline le **1er de chaque mois à 8h00** pour la période du mois précédent.

---

## Architecture

```
financial-reporter/
├── data/
│   └── raw/                    # Fichiers Excel déposés ici
├── database/
│   ├── schema.sql              # DDL de la base de données
│   └── db.py                   # Connexion SQLite via SQLAlchemy
├── pipeline/
│   ├── importer.py             # Excel → SQL (ETL + validation)
│   ├── analyzer.py             # Calcul des KPIs
│   └── visualizer.py           # Génération des graphiques PNG
├── reporter/
│   ├── pdf_generator.py        # HTML → PDF avec xhtml2pdf
│   └── mailer.py               # Envoi du PDF par mail SMTP
├── templates/
│   └── report.html             # Template Jinja2 du rapport
├── tests/
│   ├── test_importer.py        # 7 tests — import et validation
│   ├── test_analyzer.py        # 4 tests — calcul des KPIs
│   └── test_mailer.py          # 3 tests — envoi mail
├── reports/                    # PDFs générés ici
├── main.py                     # Point d'entrée CLI
├── scheduler.py                # APScheduler — lancement mensuel
├── config.py                   # Chargement des variables .env
├── generate_sample_data.py     # Générateur de données de test
├── .env.example                # Template des variables sensibles
├── .gitignore
├── requirements.txt
└── README.md
```

---

## KPIs Calculés

| KPI | Description |
|-----|-------------|
| **Chiffre d'Affaires (CA)** | Somme des recettes du mois |
| **Total Charges** | Somme des charges du mois |
| **Résultat Net** | CA − Total Charges |
| **Marge brute (%)** | (Résultat Net / CA) × 100 |
| **Évolution CA vs N-1** | ((CA_N − CA_N-1) / CA_N-1) × 100 |
| **Top 3 postes de charges** | Catégories les plus coûteuses |

---

## Format Excel Attendu

Le fichier Excel doit contenir une feuille nommée **« Transactions »** avec ces colonnes :

| Colonne | Type | Exemple | Obligatoire |
|---------|------|---------|:-----------:|
| `date` | DATE (JJ/MM/AAAA) | 15/02/2025 | Oui |
| `libelle` | TEXT | Loyer bureau janvier | Oui |
| `montant` | NOMBRE | 1500.00 | Oui |
| `type` | TEXT | `charge` ou `recette` | Oui |
| `categorie` | TEXT | loyer | Non |

---

## Tests

```bash
pytest tests/ -v
```

| Fichier | Tests | Couverture |
|---------|:-----:|------------|
| `test_importer.py` | 7 | Validation, doublons, types invalides, colonnes manquantes |
| `test_analyzer.py` | 4 | KPIs, mois vide, top charges, évolution CA |
| `test_mailer.py` | 3 | Envoi mocké, erreur SMTP, PDF manquant |

---

## Configuration Mail

Pour activer l'envoi automatique par mail, renseignez le fichier `.env` :

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=votre_email@gmail.com
SMTP_PASSWORD=votre_mot_de_passe_application
MAIL_FROM=reporting@entreprise.fr
MAIL_TO=directeur@entreprise.fr,comptable@entreprise.fr
```

> **Gmail** : utilisez un [mot de passe d'application](https://myaccount.google.com/apppasswords), pas votre mot de passe habituel.

---

## Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

**Projet BTS SIO SLAM** — Abderrahmane BACHOUCHE — 2025-2026
