import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# Base de données
DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "database" / "financial.db"))

# Répertoires
DATA_DIR = os.getenv("DATA_DIR", str(BASE_DIR / "data" / "raw"))
REPORTS_DIR = os.getenv("REPORTS_DIR", str(BASE_DIR / "reports"))

# Configuration mail
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
MAIL_FROM = os.getenv("MAIL_FROM", "")
MAIL_TO = os.getenv("MAIL_TO", "").split(",")
