import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

os.environ["DB_PATH"] = str(Path(tempfile.gettempdir()) / "test_financial.db")

from database.db import init_db, engine
from reporter.mailer import send_report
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


@pytest.fixture
def fake_pdf(tmp_path):
    pdf = tmp_path / "2025-02_rapport.pdf"
    pdf.write_bytes(b"%PDF-1.4 fake content")
    return str(pdf)


class TestMailer:
    @patch("reporter.mailer.smtplib.SMTP")
    def test_send_success(self, mock_smtp_class, fake_pdf):
        mock_server = MagicMock()
        mock_smtp_class.return_value.__enter__ = MagicMock(return_value=mock_server)
        mock_smtp_class.return_value.__exit__ = MagicMock(return_value=False)

        result = send_report(fake_pdf, "2025-02")
        assert result is True

        # Vérifier que le statut est 'sent' en base
        from database.db import get_session
        session = get_session()
        row = session.execute(
            text("SELECT statut FROM rapports WHERE periode = '2025-02'")
        ).fetchone()
        assert row is not None
        assert row[0] == "sent"
        session.close()

    @patch("reporter.mailer.smtplib.SMTP")
    def test_send_smtp_error(self, mock_smtp_class, fake_pdf):
        import smtplib
        mock_smtp_class.return_value.__enter__ = MagicMock(
            side_effect=smtplib.SMTPException("Connection refused")
        )
        mock_smtp_class.return_value.__exit__ = MagicMock(return_value=False)

        result = send_report(fake_pdf, "2025-02")
        assert result is False

    def test_send_missing_pdf(self):
        result = send_report("/chemin/inexistant.pdf", "2025-02")
        assert result is False
