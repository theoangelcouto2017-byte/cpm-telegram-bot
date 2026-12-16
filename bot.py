import json
import os
import base64
from functools import wraps

from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters, ContextTypes
)

from config import (
    TELEGRAM_TOKEN, ADMIN_ID, CUENTAS_FILE
)
from modules import cpm, adb

# ---------- Persistencia ----------

def cargar_cuentas():
    if not os.path.exists(CUENTAS_FILE):
        return {}
    try:
        return json.load(open(CUENTAS_FILE, "r", encoding="utf-8"))
    except Exception:
        return {}

def guardar_cuentas(data):
    json.dump(data, open(CUENTAS_FILE, "w", encoding="utf-8"), indent=2)

def encode(s):
    return base64.b64encode(s.encode()).decode()

def decode(s):
    return base64.b64decode(s.encode()).decode()

# ---------- Seguridad ----------

def solo_admin(func):
    @wraps(func)
    async def wrapper(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
        if ADMIN_ID and update.effective_user.id != ADMIN_ID:
            await update.message.reply_text("⛔ No autorizado. Tu ID es: " + str(update.effective_user.id))
            return
        await func(update, ctx)
    return wrapper

# ---------- Comandos ----------

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚗 *CPM Bot*\n\n"
        "Comandos disponibles:\n"
        "/id — ver tu ID\n"
        "/login — loguear cuenta de CPM\n"
        "/monedas <n>\n"
        "/plata <n>\n"
        "/auto <nombre>\n"
        "/rango <king|legend|etc>\n"
        "/clonar — backup del save\n"
        "/estado — estado del emulador\n"
        "/menu — mostrar esto",
        parse_mode="Markdown"
    )

async def cmd_id(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    await update.message.reply_text(
        f"👤 ID: `{u.id}`\nUsuario: @{u.username or '—'}\nChat ID: `{update.effective_chat.id}`",
        parse_mode="Markdown"
    )

async def cmd_login(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📧 Mandá tu Gmail de CPM:")
    ctx.user_data["paso"] = "gmail"

async def cmd_estado(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    ok, out = adb.dispositivos()
    await update.message.reply_text(f"📱 ADB:\n```\n{out}\n```", parse_mode="Markdown")

async def cmd_monedas(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        return await update.message.reply_text("Uso: /monedas 999999")
    try:
        n = int(ctx.args[0])
    except ValueError:
        return await update.message.reply_text("❌ Tenés que pasar un número.")
    await update.message.reply_text(f"⏳ Inyectando {n} monedas...")
    try:
        ok, msg = cpm.set_monedas(n)
        await update.message.reply_text(f"✅ {msg}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

async def cmd_plata(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not ctx.args:
        return await update.message.reply_text("Uso: /plata 50000")
    try:
        n = int(ctx.args[0])
    except ValueError:
        return await update.message.reply_text("❌ Tiene que ser número.")
    await update.message.reply_text(f"⏳ Inyectando {n} de plata...")
    try:
        ok, msg = cpm.set_plata(n)
        await update.message.reply_text(f"✅ {msg}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

async def cmd_auto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    nombre = " ".join(ctx.args)
    if not nombre:
        return await update.message.reply_text("Uso: /auto Nissan GTR")
    await update.message.reply_text(f"⏳ Poniendo auto: {nombre}...")
    try:
        ok, msg = cpm.set_auto(nombre)
        await update.message.reply_text(f"✅ {msg}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

async def cmd_rango(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    r = ctx.args[0] if ctx.args else "king"
    await update.message.reply_text(f"⏳ Poniendo rango: {r}...")
    try:
        ok, msg = cpm.set_rango(r)
        await update.message.reply_text(f"✅ {msg}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

async def cmd_clonar(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Clonando/backupeando save...")
    try:
        ok, msg = cpm.clonar()
        await update.message.reply_text(f"✅ {msg}")
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")

# ---------- Manejo de texto (login secuencial) ----------

async def recibir_texto(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    paso = ctx.user_data.get("paso")
    if not paso:
        return await update.message.reply_text(
            "No estoy esperando nada. Usá /menu."
        )

    uid = str(update.effective_chat.id)
    cuentas = cargar_cuentas()

    if paso == "gmail":
        ctx.user_data["gmail"] = update.message.text.strip()
        ctx.user_data["paso"] = "pass"
        await update.message.reply_text("🔑 Ahora la contraseña:")
        return

    if paso == "pass":
        gmail = ctx.user_data.get("gmail")
        password = update.message.text.strip()
        cuentas[uid] = {
            "gmail": gmail,
            "pass_enc": encode(password)
        }
        guardar_cuentas(cuentas)
        ctx.user_data["paso"] = None
        await update.message.reply_text("💾 Guardado. Ahora hago login en CPM...")

        try:
            ok, msg = cpm.login(gmail, password)
            await update.message.reply_text(f"✅ {msg}")
        except Exception as e:
            await update.message.reply_text(f"❌ Error en login: {e}")
        return

# ---------- Main ----------

def main():
    if not TELEGRAM_TOKEN:
        raise SystemExit("Falta TELEGRAM_TOKEN en .env")

    print("🚀 Bot iniciando...")
    print("📁 Cuentas:", CUENTAS_FILE)
    if ADMIN_ID:
        print("🛡️ Solo admin_id =", ADMIN_ID)

    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("menu", cmd_start))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(CommandHandler("login", cmd_login))
    app.add_handler(CommandHandler("estado", cmd_estado))
    app.add_handler(CommandHandler("monedas", cmd_monedas))
    app.add_handler(CommandHandler("plata", cmd_plata))
    app.add_handler(CommandHandler("auto", cmd_auto))
    app.add_handler(CommandHandler("rango", cmd_rango))
    app.add_handler(CommandHandler("clonar", cmd_clonar))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, recibir_texto))

    print("✅ Bot corriendo. Ctrl+C para parar.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
