# 🚗 CPM Telegram Bot

Bot de Telegram para controlar **Car Parking Multiplayer** a través de un emulador Android (LDPlayer / BlueStacks) usando ADB + mod menu.

## Requisitos

- Python 3.10+
- ADB instalado y en PATH (o configurar `ADB_PATH` en `.env`)
- Emulador Android con CPM instalado
- (Opcional) Tesseract OCR para leer pantalla
- (Opcional) Mod menu activo en CPM

## Instalación

```bash
git clone https://github.com/tu-usuario/cpm-telegram-bot.git
cd cpm-telegram-bot
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# editar .env con tu token y emulador
