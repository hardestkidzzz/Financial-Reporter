import logging
from datetime import datetime

import pandas as pd
from sqlalchemy import text

from database.db import get_session, init_db

logger = logging.getLogger(__name__)


def get_kpis(period: str) -> dict:
    """Calcule les KPIs financiers pour une période donnée (format YYYY-MM).

    Retourne un dictionnaire contenant tous les indicateurs du cahier des charges.
    """
    init_db()
    session = get_session()

    try:
        # Charger les transactions du mois
        rows = session.execute(
            text(
                "SELECT date, libelle, montant, type, categorie "
                "FROM transactions "
                "WHERE strftime('%Y-%m', date) = :period"
            ),
            {"period": period},
        ).fetchall()

        df = pd.DataFrame(rows, columns=["date", "libelle", "montant", "type", "categorie"])

        # KPIs principaux
        ca = df.loc[df["type"] == "recette", "montant"].sum()
        total_charges = df.loc[df["type"] == "charge", "montant"].sum()
        resultat_net = ca - total_charges
        marge_brute = (resultat_net / ca * 100) if ca > 0 else 0.0

        # Évolution CA vs mois N-1
        dt = datetime.strptime(period, "%Y-%m")
        if dt.month == 1:
            prev_period = f"{dt.year - 1}-12"
        else:
            prev_period = f"{dt.year}-{dt.month - 1:02d}"

        ca_prev = session.execute(
            text(
                "SELECT COALESCE(SUM(montant), 0) FROM transactions "
                "WHERE type = 'recette' AND strftime('%Y-%m', date) = :period"
            ),
            {"period": prev_period},
        ).scalar()

        evolution_ca = ((ca - ca_prev) / ca_prev * 100) if ca_prev > 0 else 0.0

        # Top 3 postes de charges
        top_charges = (
            df[df["type"] == "charge"]
            .groupby("categorie")["montant"]
            .sum()
            .sort_values(ascending=False)
            .head(3)
        )
        top_charges_list = [
            {"categorie": cat, "montant": mont}
            for cat, mont in top_charges.items()
        ]

        # Top 10 transactions du mois (pour le tableau détail du PDF)
        top_transactions = (
            df.sort_values("montant", ascending=False)
            .head(10)
            .to_dict("records")
        )

        # Données CA des 6 derniers mois (pour le graphique courbe)
        ca_history = []
        for i in range(5, -1, -1):
            m = dt.month - i
            y = dt.year
            while m <= 0:
                m += 12
                y -= 1
            p = f"{y}-{m:02d}"
            val = session.execute(
                text(
                    "SELECT COALESCE(SUM(montant), 0) FROM transactions "
                    "WHERE type = 'recette' AND strftime('%Y-%m', date) = :period"
                ),
                {"period": p},
            ).scalar()
            ca_history.append({"period": p, "ca": float(val)})

        # Charges par catégorie (pour le camembert)
        charges_by_cat = (
            df[df["type"] == "charge"]
            .groupby("categorie")["montant"]
            .sum()
            .to_dict()
        )

        # CA et charges du mois N-1 (pour l'histogramme)
        charges_prev = session.execute(
            text(
                "SELECT COALESCE(SUM(montant), 0) FROM transactions "
                "WHERE type = 'charge' AND strftime('%Y-%m', date) = :period"
            ),
            {"period": prev_period},
        ).scalar()

        kpis = {
            "periode": period,
            "ca": round(ca, 2),
            "total_charges": round(total_charges, 2),
            "resultat_net": round(resultat_net, 2),
            "marge_brute": round(marge_brute, 2),
            "evolution_ca": round(evolution_ca, 2),
            "top_charges": top_charges_list,
            "top_transactions": top_transactions,
            "ca_history": ca_history,
            "charges_by_cat": charges_by_cat,
            "ca_prev": round(float(ca_prev), 2),
            "charges_prev": round(float(charges_prev), 2),
        }

        logger.info("KPIs calculés pour %s — CA: %.2f€, Charges: %.2f€", period, ca, total_charges)
        return kpis

    finally:
        session.close()
