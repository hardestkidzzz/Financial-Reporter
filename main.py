import argparse
import logging
import sys
from pathlib import Path

from database.db import init_db
from pipeline.importer import import_excel
from pipeline.analyzer import get_kpis
from pipeline.visualizer import generate_charts
from reporter.pdf_generator import generate_pdf
from reporter.mailer import send_report

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def run_pipeline(month: str, file_path: str = None, no_report: bool = False, send_only: bool = False):
    """Exécute le pipeline complet ou partiel selon les options."""
    init_db()

    if send_only:
        # Envoi uniquement d'un rapport déjà généré
        pdf_path = str(Path("reports") / f"{month}_rapport.pdf")
        if not Path(pdf_path).exists():
            logger.error("Rapport introuvable : %s", pdf_path)
            sys.exit(1)
        logger.info("Envoi du rapport %s par mail...", month)
        success = send_report(pdf_path, month)
        if success:
            logger.info("Rapport envoyé avec succès.")
        else:
            logger.error("Échec de l'envoi du rapport.")
        return

    # Étape 1 : Import Excel (si fichier fourni)
    if file_path:
        logger.info("Import du fichier : %s", file_path)
        result = import_excel(file_path)
        logger.info(
            "Import terminé — %d insérées, %d ignorées, %d erreurs",
            result["inserted"], result["skipped"], len(result["errors"])
        )
        for err in result["errors"]:
            logger.warning("  %s", err)

    if no_report:
        logger.info("Option --no-report : arrêt après import.")
        return

    # Étape 2 : Calcul des KPIs
    logger.info("Calcul des KPIs pour %s...", month)
    kpis = get_kpis(month)
    logger.info("CA: %.2f€ | Charges: %.2f€ | Résultat: %.2f€ | Marge: %.1f%%",
                kpis["ca"], kpis["total_charges"], kpis["resultat_net"], kpis["marge_brute"])

    # Étape 3 : Génération des graphiques
    logger.info("Génération des graphiques...")
    charts = generate_charts(kpis)

    # Étape 4 : Génération du PDF
    logger.info("Génération du rapport PDF...")
    pdf_path = generate_pdf(kpis, charts, month)
    logger.info("Rapport PDF créé : %s", pdf_path)

    # Étape 5 : Envoi par mail
    logger.info("Envoi du rapport par mail...")
    success = send_report(pdf_path, month)
    if success:
        logger.info("Pipeline terminé avec succès pour %s.", month)
    else:
        logger.warning("Pipeline terminé mais l'envoi mail a échoué pour %s.", month)


def main():
    parser = argparse.ArgumentParser(
        description="Financial Reporter — Générateur de rapports financiers automatiques"
    )
    parser.add_argument(
        "--month", required=True,
        help="Période du rapport au format YYYY-MM (ex: 2025-02)"
    )
    parser.add_argument(
        "--file",
        help="Chemin vers le fichier Excel à importer"
    )
    parser.add_argument(
        "--no-report", action="store_true",
        help="Importer les données sans générer le rapport"
    )
    parser.add_argument(
        "--send-only", action="store_true",
        help="Envoyer un rapport déjà généré sans relancer le pipeline"
    )

    args = parser.parse_args()
    run_pipeline(
        month=args.month,
        file_path=args.file,
        no_report=args.no_report,
        send_only=args.send_only,
    )


if __name__ == "__main__":
    main()
