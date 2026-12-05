
import os
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "olist_dw"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD") or None,
    "port": int(os.getenv("DB_PORT", "5432"))
}

RAW_DATA_PATH = "data/raw/"
