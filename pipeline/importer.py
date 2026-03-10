import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from database.db import get_session, init_db

logger = logging.getLogger(__name__)

REQUIRED_COLUMNS = {"date", "libelle", "montant", "type"}
VALID_TYPES = {"recette", "charge"}


def import_excel(file_path: str) -> dict:
    """Importe un fichier Excel dans la base de données SQLite.

    Retourne {'inserted': N, 'skipped': N, 'errors': [...]}.
    """
    init_db()
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    df = pd.read_excel(file_path, sheet_name="Transactions")
    df.columns = df.columns.str.strip().str.lower()

    # Vérification des colonnes obligatoires
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Colonnes manquantes dans le fichier : {missing}")

    result = {"inserted": 0, "skipped": 0, "errors": []}
    session = get_session()
    source = file_path.name

    try:
        for idx, row in df.iterrows():
            line_num = idx + 2  # +2 car header + index 0
            errors_line = []

            # Validation du type
            if row["type"] not in VALID_TYPES:
                errors_line.append(f"type invalide '{row['type']}'")

            # Validation du montant
            try:
                montant = float(row["montant"])
                if montant <= 0:
                    errors_line.append(f"montant <= 0 ({montant})")
            except (ValueError, TypeError):
                errors_line.append(f"montant non numérique '{row['montant']}'")
                montant = None

            # Validation de la date
            try:
                date_val = pd.to_datetime(row["date"], dayfirst=True).date()
            except Exception:
                errors_line.append(f"date non parseable '{row['date']}'")
                date_val = None

            if errors_line:
                msg = f"Ligne {line_num} rejetée : {'; '.join(errors_line)}"
                logger.warning(msg)
                result["errors"].append(msg)
                continue

            # Détection de doublons
            existing = session.execute(
                text(
                    "SELECT COUNT(*) FROM transactions "
                    "WHERE date = :d AND libelle = :l AND montant = :m"
                ),
                {"d": str(date_val), "l": row["libelle"], "m": montant},
            ).scalar()

            if existing > 0:
                result["skipped"] += 1
                continue

            # Insertion
            categorie = row.get("categorie", None)
            if pd.isna(categorie):
                categorie = None

            session.execute(
                text(
                    "INSERT INTO transactions (date, libelle, montant, type, categorie, source_fichier) "
                    "VALUES (:d, :l, :m, :t, :c, :s)"
                ),
                {
                    "d": str(date_val),
                    "l": row["libelle"],
                    "m": montant,
                    "t": row["type"],
                    "c": categorie,
                    "s": source,
                },
            )
            result["inserted"] += 1

        session.commit()
        logger.info(
            "Import terminé — insérées: %d, ignorées: %d, erreurs: %d",
            result["inserted"],
            result["skipped"],
            len(result["errors"]),
        )
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

    return result
