import logging
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

# Palette cohérente du cahier des charges
COLORS = ["#1E3A5F", "#2E86C1", "#85C1E9"]
sns.set_theme(style="whitegrid", palette=COLORS)
plt.rcParams.update({"figure.facecolor": "white", "font.family": "Arial", "savefig.dpi": 150})


def generate_charts(kpis: dict) -> dict:
    """Génère les 3 graphiques PNG et retourne leurs chemins.

    Retourne {'courbe_ca': path, 'camembert_charges': path, 'histogramme': path}.
    """
    tmp = Path(tempfile.gettempdir())
    charts = {}

    # 1. Courbe du CA des 6 derniers mois
    charts["courbe_ca"] = _courbe_ca(kpis["ca_history"], tmp)

    # 2. Camembert des charges par catégorie
    charts["camembert_charges"] = _camembert_charges(kpis["charges_by_cat"], tmp)

    # 3. Histogramme CA vs Charges, mois N vs N-1
    charts["histogramme"] = _histogramme_comparaison(kpis, tmp)

    logger.info("3 graphiques générés dans %s", tmp)
    return charts


def _courbe_ca(ca_history: list, output_dir: Path) -> str:
    periods = [item["period"] for item in ca_history]
    values = [item["ca"] for item in ca_history]

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(periods, values, marker="o", color=COLORS[1], linewidth=2, markersize=8)
    ax.fill_between(periods, values, alpha=0.15, color=COLORS[1])
    ax.set_title("Chiffre d'Affaires — 6 derniers mois", fontsize=14, fontweight="bold")
    ax.set_ylabel("Montant (€)")
    ax.tick_params(axis="x", rotation=30)

    for i, v in enumerate(values):
        ax.annotate(f"{v:,.0f}€", (i, v), textcoords="offset points",
                     xytext=(0, 10), ha="center", fontsize=9)

    fig.tight_layout()
    path = str(output_dir / "courbe_ca.png")
    fig.savefig(path)
    plt.close(fig)
    return path


def _camembert_charges(charges_by_cat: dict, output_dir: Path) -> str:
    if not charges_by_cat:
        charges_by_cat = {"Aucune charge": 1}

    labels = list(charges_by_cat.keys())
    sizes = list(charges_by_cat.values())
    colors = sns.color_palette("Blues_r", len(labels))

    fig, ax = plt.subplots(figsize=(6, 6))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct="%1.1f%%", colors=colors,
        startangle=140, pctdistance=0.8
    )
    for t in autotexts:
        t.set_fontsize(9)
    ax.set_title("Répartition des charges par catégorie", fontsize=14, fontweight="bold")

    fig.tight_layout()
    path = str(output_dir / "camembert_charges.png")
    fig.savefig(path)
    plt.close(fig)
    return path


def _histogramme_comparaison(kpis: dict, output_dir: Path) -> str:
    labels = ["Mois N-1", "Mois N"]
    ca_vals = [kpis["ca_prev"], kpis["ca"]]
    charges_vals = [kpis["charges_prev"], kpis["total_charges"]]

    x = range(len(labels))
    width = 0.3

    fig, ax = plt.subplots(figsize=(7, 5))
    bars_ca = ax.bar([i - width / 2 for i in x], ca_vals, width, label="CA", color=COLORS[1])
    bars_ch = ax.bar([i + width / 2 for i in x], charges_vals, width, label="Charges", color=COLORS[0])

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylabel("Montant (€)")
    ax.set_title("CA vs Charges — Comparaison N / N-1", fontsize=14, fontweight="bold")
    ax.legend()

    for bar in bars_ca:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
                f"{bar.get_height():,.0f}€", ha="center", fontsize=9)
    for bar in bars_ch:
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 200,
                f"{bar.get_height():,.0f}€", ha="center", fontsize=9)

    fig.tight_layout()
    path = str(output_dir / "histogramme_comparaison.png")
    fig.savefig(path)
    plt.close(fig)
    return path
