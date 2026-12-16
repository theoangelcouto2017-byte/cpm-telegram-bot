import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "")
ADB_PATH = os.getenv("ADB_PATH", "adb")
EMULADOR = os.getenv("EMULADOR", "127.0.0.1:5555")
CPM_PACKAGE = os.getenv("CPM_PACKAGE", "com.carking.multiplayer")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0") or 0)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)
CUENTAS_FILE = os.path.join(DATA_DIR, "cuentas.json")
