import os
import sys
import tempfile
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ["DB_PATH"] = str(Path(tempfile.gettempdir()) / "test_financial.db")

from database.db import init_db, engine
from pipeline.importer import import_excel
from pipeline.analyzer import get_kpis
from sqlalchemy import text


@pytest.fixture(autouse=True)
def clean_db():
    init_db()
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM transactions"))
        conn.execute(text("DELETE FROM rapports"))
    yield
    db_path = Path(os.environ["DB_PATH"])
    if db_path.exists():
        db_path.unlink()


def _create_and_import(rows: list[dict], tmp_path: Path):
    df = pd.DataFrame(rows)
    filepath = str(tmp_path / "test.xlsx")
    df.to_excel(filepath, sheet_name="Transactions", index=False)
    import_excel(filepath)


class TestAnalyzer:
    def test_kpis_basic(self, tmp_path):
        rows = [
            {"date": "10/02/2025", "libelle": "Vente", "montant": 10000, "type": "recette", "categorie": "prestations"},
            {"date": "15/02/2025", "libelle": "Loyer", "montant": 1200, "type": "charge", "categorie": "loyer"},
            {"date": "20/02/2025", "libelle": "Salaire", "montant": 3500, "type": "charge", "categorie": "salaires"},
        ]
        _create_and_import(rows, tmp_path)
        kpis = get_kpis("2025-02")

        assert kpis["ca"] == 10000.0
        assert kpis["total_charges"] == 4700.0
        assert kpis["resultat_net"] == 5300.0
        assert round(kpis["marge_brute"], 2) == 53.0

    def test_kpis_empty_month(self, tmp_path):
        kpis = get_kpis("2025-06")
        assert kpis["ca"] == 0.0
        assert kpis["total_charges"] == 0.0
        assert kpis["resultat_net"] == 0.0
        assert kpis["marge_brute"] == 0.0

    def test_kpis_top_charges(self, tmp_path):
        rows = [
            {"date": "01/03/2025", "libelle": "Loyer", "montant": 1200, "type": "charge", "categorie": "loyer"},
            {"date": "05/03/2025", "libelle": "Salaire A", "montant": 3500, "type": "charge", "categorie": "salaires"},
            {"date": "05/03/2025", "libelle": "Salaire B", "montant": 3500, "type": "charge", "categorie": "salaires"},
            {"date": "10/03/2025", "libelle": "Licence", "montant": 200, "type": "charge", "categorie": "logiciels"},
        ]
        _create_and_import(rows, tmp_path)
        kpis = get_kpis("2025-03")

        assert len(kpis["top_charges"]) == 3
        assert kpis["top_charges"][0]["categorie"] == "salaires"
        assert kpis["top_charges"][0]["montant"] == 7000.0

    def test_kpis_evolution_ca(self, tmp_path):
        rows = [
            {"date": "10/01/2025", "libelle": "Vente jan", "montant": 8000, "type": "recette", "categorie": "prestations"},
            {"date": "10/02/2025", "libelle": "Vente fev", "montant": 10000, "type": "recette", "categorie": "prestations"},
        ]
        _create_and_import(rows, tmp_path)
        kpis = get_kpis("2025-02")

        assert kpis["evolution_ca"] == 25.0  # (10000 - 8000) / 8000 * 100
