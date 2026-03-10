import logging
import sys
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler

from database.db import init_db
from main import run_pipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


def run_monthly_pipeline():
    """Lance le pipeline complet pour le mois précédent."""
    now = datetime.now()
    if now.month == 1:
        month = f"{now.year - 1}-12"
    else:
        month = f"{now.year}-{now.month - 1:02d}"

    logger.info("Lancement automatique du pipeline pour %s", month)
    run_pipeline(month=month)


if __name__ == "__main__":
    init_db()

    scheduler = BlockingScheduler()
    scheduler.add_job(
        run_monthly_pipeline,
        trigger="cron",
        day=1,
        hour=8,
        minute=0,
    )

    logger.info("Scheduler démarré — prochain rapport le 1er du mois à 08h00")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler arrêté.")
