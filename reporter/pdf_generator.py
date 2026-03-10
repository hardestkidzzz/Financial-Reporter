import base64
import logging
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from xhtml2pdf import pisa

from config import REPORTS_DIR

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def _image_to_base64(image_path: str) -> str:
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def generate_pdf(kpis: dict, charts: dict, month: str) -> str:
    """Génère le rapport PDF à partir du template HTML Jinja2.

    Retourne le chemin absolu du fichier PDF créé.
    """
    # Préparer le répertoire de sortie
    output_dir = Path(REPORTS_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Charger le template Jinja2
    env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))
    template = env.get_template("report.html")

    # Encoder les graphiques en base64
    chart_courbe_ca = _image_to_base64(charts["courbe_ca"])
    chart_camembert = _image_to_base64(charts["camembert_charges"])
    chart_histogramme = _image_to_base64(charts["histogramme"])

    # Rendre le HTML
    html_content = template.render(
        periode=month,
        ca=kpis["ca"],
        total_charges=kpis["total_charges"],
        resultat_net=kpis["resultat_net"],
        marge_brute=kpis["marge_brute"],
        evolution_ca=kpis["evolution_ca"],
        chart_courbe_ca=chart_courbe_ca,
        chart_camembert=chart_camembert,
        chart_histogramme=chart_histogramme,
        top_transactions=kpis["top_transactions"],
        date_generation=datetime.now().strftime("%d/%m/%Y à %H:%M"),
    )

    # Générer le PDF
    pdf_path = str(output_dir / f"{month}_rapport.pdf")
    with open(pdf_path, "wb") as pdf_file:
        pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)
        if pisa_status.err:
            raise RuntimeError(f"Erreur lors de la génération du PDF : {pisa_status.err}")

    logger.info("Rapport PDF généré : %s", pdf_path)
    return pdf_path
