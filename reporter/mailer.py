import logging
import smtplib
from datetime import datetime
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from sqlalchemy import text

from config import MAIL_FROM, MAIL_TO, SMTP_HOST, SMTP_PASSWORD, SMTP_PORT, SMTP_USER
from database.db import get_session

logger = logging.getLogger(__name__)


def send_report(pdf_path: str, month: str) -> bool:
    """Envoie le rapport PDF par mail via SMTP.

    Met à jour la table rapports avec le statut 'sent' ou 'error'.
    Retourne True si envoi réussi, False sinon.
    """
    session = get_session()

    try:
        # Construire le mail
        msg = MIMEMultipart()
        msg["From"] = MAIL_FROM
        msg["To"] = ", ".join(MAIL_TO)
        msg["Subject"] = f"Rapport Financier — {month}"

        body = f"""
        <html>
        <body>
            <p>Bonjour,</p>
            <p>Veuillez trouver ci-joint le rapport financier mensuel pour la période <strong>{month}</strong>.</p>
            <p>Ce rapport a été généré automatiquement par le système Financial Reporter.</p>
            <p>Cordialement,<br>Service Reporting</p>
        </body>
        </html>
        """
        msg.attach(MIMEText(body, "html"))

        # Pièce jointe PDF
        pdf_file = Path(pdf_path)
        with open(pdf_file, "rb") as f:
            attachment = MIMEApplication(f.read(), _subtype="pdf")
            attachment.add_header(
                "Content-Disposition", "attachment", filename=pdf_file.name
            )
            msg.attach(attachment)

        # Envoi SMTP
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)

        # Mettre à jour la table rapports
        session.execute(
            text(
                "INSERT INTO rapports (periode, chemin_pdf, envoye_le, statut) "
                "VALUES (:p, :c, :e, 'sent') "
                "ON CONFLICT(periode) DO UPDATE SET envoye_le = :e, statut = 'sent'"
            ),
            {"p": month, "c": pdf_path, "e": datetime.now().isoformat()},
        )
        session.commit()
        logger.info("Mail envoyé avec succès pour %s à %s", month, MAIL_TO)
        return True

    except smtplib.SMTPException as e:
        logger.error("Erreur SMTP lors de l'envoi pour %s : %s", month, e)
        session.execute(
            text(
                "INSERT INTO rapports (periode, chemin_pdf, statut) "
                "VALUES (:p, :c, 'error') "
                "ON CONFLICT(periode) DO UPDATE SET statut = 'error'"
            ),
            {"p": month, "c": pdf_path},
        )
        session.commit()
        return False

    except Exception as e:
        logger.error("Erreur inattendue lors de l'envoi pour %s : %s", month, e)
        return False

    finally:
        session.close()
