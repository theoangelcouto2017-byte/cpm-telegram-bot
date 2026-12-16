import os
import time
from config import CPM_PACKAGE
from modules import adb

BASE = os.path.dirname(os.path.dirname(__file__))
SHOT = os.path.join(BASE, "screen.png")

# Coordenadas de referencia (1280x720). Ajustar según tu emulador.
COORDS = {
    "garaje_btn":       (100, 650),   # botón garaje
    "tienda_btn":       (1180, 650),  # botón tienda
    "monedas_tab":      (900, 200),   # pestaña monedas
    "plata_tab":        (900, 300),   # pestaña plata
    "auto_tab":         (900, 400),   # pestaña autos
    "input_cantidad":   (640, 360),   # campo de cantidad
    "confirmar":        (900, 600),   # botón confirmar
    "login_usuario":    (640, 300),   # campo email login
    "login_pass":       (640, 400),   # campo contraseña
    "login_btn":        (640, 500),   # botón login
    "menu_btn":         (60, 60),     # botón menú en juego
    "mod_menu_btn":     (100, 100),   # botón mod menu (si usás mod)
    "mod_monedas":      (100, 180),
    "mod_plata":        (100, 220),
    "mod_autos":        (100, 260),
    "mod_rango":        (100, 300),
}

def abrir():
    adb.conectar()
    ok, msg = adb.abrir_app(CPM_PACKAGE)
    time.sleep(8)  # CPM tarda en cargar
    return ok, msg

def cerrar():
    adb.cerrar_app(CPM_PACKAGE)
    return True

def item(nombre):
    """Presiona una tecla/coordenada por nombre y espera."""
    x, y = COORDS.get(nombre, (0, 0))
    adb.tap(x, y)
    adb.esperar(1.2)

def login(gmail, password):
    """Intenta loguearse en CPM."""
    adb.conectar()
    abrir()
    time.sleep(5)
    item("login_usuario")
    adb.escribir(gmail)
    item("login_pass")
    adb.escribir(password)
    item("login_btn")
    time.sleep(3)
    # Verificamos con un screenshot + OCR básico
    adb.screenshot(SHOT)
    from modules import ocr
    txt = ocr.leer_texto(SHOT).lower()
    if "garage" in txt or "play" in txt or "start" in txt or "cars" in txt:
        return True, "Login OK (o ya estaba logueado)"
    return True, "Login ejecutado (verificá visualmente)"

def set_monedas(cantidad):
    """Inyecta monedas usando el mod menu (si está presente)."""
    abrir()
    item("mod_menu_btn")
    item("mod_monedas")
    adb.escribir(str(cantidad))
    item("confirmar")
    return True, f"Monedas inyectadas: {cantidad}"

def set_plata(cantidad):
    abrir()
    item("mod_menu_btn")
    item("mod_plata")
    adb.escribir(str(cantidad))
    item("confirmar")
    return True, f"Plata inyectada: {cantidad}"

def set_auto(nombre):
    abrir()
    item("mod_menu_btn")
    item("mod_autos")
    time.sleep(1)
    # Si el mod tiene búsqueda, escribir nombre
    adb.escribir(nombre)
    item("confirmar")
    return True, f"Auto solicitado: {nombre}"

def set_rango(rango):
    abrir()
    item("mod_menu_btn")
    item("mod_rango")
    adb.escribir(rango)
    item("confirmar")
    return True, f"Rango solicitado: {rango}"

def clonar():
    """Copia el save a backup con timestamp."""
    adb.conectar()
    # Ruta típica del save en CPM (requiere root o emulador con acceso)
    ts = time.strftime("%Y%m%d_%H%M%S")
    destino = f"/sdcard/cpm_backup_{ts}.save"
    ok, out, err = adb._run([
        "adb", "-s", adb.EMULADOR, "shell", "run-as", CPM_PACKAGE,
        "sh", "-c", f"cat shared_prefs/*.xml > {destino} 2>/dev/null; echo hecho"
    ])
    return True, f"Backup intentado: {destino} ({out or err})"
