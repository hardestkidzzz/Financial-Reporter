"""Génère 6 mois de données financières réalistes pour une PME fictive (agence web de 5 personnes)."""

import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

random.seed(42)

OUTPUT_DIR = Path(__file__).resolve().parent / "data" / "raw"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Paramètres de l'agence web fictive
EMPLOYEES = ["Alice Martin", "Bob Dupont", "Claire Morel", "David Petit", "Emma Laurent"]
CLIENTS = [
    "TechVision SAS", "GreenLeaf SARL", "DataPulse", "UrbanStyle",
    "FoodConnect", "MediSoft", "EduPlatform", "AutoDrive",
]
PRESTATIONS = [
    "Développement site vitrine", "Refonte e-commerce", "Application mobile",
    "Maintenance mensuelle", "SEO & référencement", "Audit UX/UI",
    "Développement API REST", "Migration cloud",
]
LOGICIELS = ["Adobe Creative Cloud", "GitHub Teams", "Figma Pro", "AWS", "Slack Business", "Jira"]


def generate_month(year: int, month: int) -> list[dict]:
    rows = []
    num_days = 28 if month == 2 else 30

    # Salaires (5 employés, fin de mois)
    for emp in EMPLOYEES:
        salary = round(random.uniform(3200, 4000), 2)
        rows.append({
            "date": date(year, month, random.randint(25, num_days)),
            "libelle": f"Salaire {emp}",
            "montant": salary,
            "type": "charge",
            "categorie": "salaires",
        })

    # Loyer bureau (début de mois)
    rows.append({
        "date": date(year, month, 1),
        "libelle": "Loyer bureau — 15 rue de la Paix",
        "montant": 1200.00,
        "type": "charge",
        "categorie": "loyer",
    })

    # Téléphonie / Internet
    rows.append({
        "date": date(year, month, 5),
        "libelle": "Forfait fibre + téléphonie Orange Pro",
        "montant": 120.00,
        "type": "charge",
        "categorie": "telecom",
    })

    # Logiciels & licences (1 à 3 par mois)
    for _ in range(random.randint(1, 3)):
        rows.append({
            "date": date(year, month, random.randint(1, num_days)),
            "libelle": f"Licence {random.choice(LOGICIELS)}",
            "montant": round(random.uniform(30, 250), 2),
            "type": "charge",
            "categorie": "logiciels",
        })

    # Déplacements (2 à 4 par mois)
    for _ in range(random.randint(2, 4)):
        rows.append({
            "date": date(year, month, random.randint(1, num_days)),
            "libelle": f"Déplacement client {random.choice(CLIENTS)}",
            "montant": round(random.uniform(50, 200), 2),
            "type": "charge",
            "categorie": "deplacements",
        })

    # Prestations clients / recettes (2 à 5 par mois)
    for _ in range(random.randint(2, 5)):
        client = random.choice(CLIENTS)
        presta = random.choice(PRESTATIONS)
        rows.append({
            "date": date(year, month, random.randint(1, num_days)),
            "libelle": f"{presta} — {client}",
            "montant": round(random.uniform(2000, 8000), 2),
            "type": "recette",
            "categorie": "prestations",
        })

    return rows


def main():
    # Générer 6 mois : de septembre 2024 à février 2025
    all_months = [
        (2024, 9), (2024, 10), (2024, 11), (2024, 12),
        (2025, 1), (2025, 2),
    ]

    for year, month in all_months:
        rows = generate_month(year, month)
        df = pd.DataFrame(rows)
        df["date"] = pd.to_datetime(df["date"]).dt.strftime("%d/%m/%Y")
        filename = f"{year}-{month:02d}_transactions.xlsx"
        filepath = OUTPUT_DIR / filename

        df.to_excel(filepath, sheet_name="Transactions", index=False)
        print(f"Fichier généré : {filepath} ({len(rows)} lignes)")

    print(f"\n6 fichiers Excel générés dans {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
