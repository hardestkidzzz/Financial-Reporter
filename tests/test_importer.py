import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
import pytest

# Ajouter le répertoire racine au path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ["DB_PATH"] = str(Path(tempfile.gettempdir()) / "test_financial.db")

from database.db import init_db, get_session, engine
from pipeline.importer import import_excel


@pytest.fixture(autouse=True)
def clean_db():
    """Réinitialise la base avant chaque test."""
    from sqlalchemy import text
    init_db()
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM transactions"))
        conn.execute(text("DELETE FROM rapports"))
    yield
    db_path = Path(os.environ["DB_PATH"])
    if db_path.exists():
        db_path.unlink()


def _create_excel(rows: list[dict], tmp_path: Path) -> str:
    df = pd.DataFrame(rows)
    filepath = str(tmp_path / "test.xlsx")
    df.to_excel(filepath, sheet_name="Transactions", index=False)
    return filepath


class TestImporter:
    def test_import_valid_data(self, tmp_path):
        rows = [
            {"date": "15/02/2025", "libelle": "Vente A", "montant": 5000, "type": "recette", "categorie": "prestations"},
            {"date": "20/02/2025", "libelle": "Loyer", "montant": 1200, "type": "charge", "categorie": "loyer"},
        ]
        filepath = _create_excel(rows, tmp_path)
        result = import_excel(filepath)
        assert result["inserted"] == 2
        assert result["skipped"] == 0
        assert len(result["errors"]) == 0

    def test_import_detects_duplicates(self, tmp_path):
        rows = [
            {"date": "15/02/2025", "libelle": "Vente A", "montant": 5000, "type": "recette", "categorie": "prestations"},
        ]
        filepath = _create_excel(rows, tmp_path)
        import_excel(filepath)
        result = import_excel(filepath)
        assert result["inserted"] == 0
        assert result["skipped"] == 1

    def test_import_rejects_invalid_type(self, tmp_path):
        rows = [
            {"date": "15/02/2025", "libelle": "Test", "montant": 100, "type": "invalide", "categorie": "test"},
        ]
        filepath = _create_excel(rows, tmp_path)
        result = import_excel(filepath)
        assert result["inserted"] == 0
        assert len(result["errors"]) == 1

    def test_import_rejects_negative_amount(self, tmp_path):
        rows = [
            {"date": "15/02/2025", "libelle": "Test", "montant": -500, "type": "charge", "categorie": "test"},
        ]
        filepath = _create_excel(rows, tmp_path)
        result = import_excel(filepath)
        assert result["inserted"] == 0
        assert len(result["errors"]) == 1

    def test_import_missing_columns(self, tmp_path):
        rows = [{"date": "15/02/2025", "libelle": "Test"}]
        filepath = _create_excel(rows, tmp_path)
        with pytest.raises(ValueError, match="Colonnes manquantes"):
            import_excel(filepath)

    def test_import_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            import_excel("fichier_inexistant.xlsx")

    def test_import_missing_categorie(self, tmp_path):
        rows = [
            {"date": "10/01/2025", "libelle": "Vente B", "montant": 3000, "type": "recette"},
        ]
        filepath = _create_excel(rows, tmp_path)
        result = import_excel(filepath)
        assert result["inserted"] == 1
