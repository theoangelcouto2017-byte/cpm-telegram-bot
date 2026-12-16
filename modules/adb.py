import subprocess
import time
from config import ADB_PATH, EMULADOR

def _run(cmd, timeout=15):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except subprocess.TimeoutExpired:
        return False, "", "timeout"
    except FileNotFoundError:
        return False, "", f"adb no encontrado en: {ADB_PATH}"

def conectar():
    """Conecta al emulador si no está conectado."""
    ok, out, err = _run([ADB_PATH, "connect", EMULADOR])
    return ok, out or err

def dispositivos():
    ok, out, err = _run([ADB_PATH, "devices"])
    return ok, out

def tap(x, y):
    return _run([ADB_PATH, "-s", EMULADOR, "shell", "input", "tap", str(x), str(y)])

def swipe(x1, y1, x2, y2, dur=300):
    return _run([ADB_PATH, "-s", EMULADOR, "shell", "input", "swipe",
                 str(x1), str(y1), str(x2), str(y2), str(dur)])

def escribir(texto):
    texto = texto.replace(" ", "%s")
    return _run([ADB_PATH, "-s", EMULADOR, "shell", "input", "text", texto])

def keyevent(codigo):
    return _run([ADB_PATH, "-s", EMULADOR, "shell", "input", "keyevent", str(codigo)])

def screenshot(path="screen.png"):
    try:
        with open(path, "wb") as f:
            r = subprocess.run(
                [ADB_PATH, "-s", EMULADOR, "exec-out", "screencap", "-p"],
                stdout=f, timeout=15
            )
        return r.returncode == 0
    except Exception:
        return False

def abrir_app(package):
    ok, out, err = _run([ADB_PATH, "-s", EMULADOR, "shell", "monkey",
                         "-p", package, "-c", "android.intent.category.LAUNCHER", "1"])
    return ok, out or err

def cerrar_app(package):
    return _run([ADB_PATH, "-s", EMULADOR, "shell", "am", "force-stop", package])

def esperar(seg=1.0):
    time.sleep(seg)

def pantalla_size():
    """Devuelve (ancho, alto) si se puede detectar."""
    ok, out, _ = _run([ADB_PATH, "-s", EMULADOR, "shell", "wm", "size"])
    if ok and ":" in out:
        try:
            size = out.split(":")[-1].strip()
            w, h = size.split("x")
            return int(w), int(h)
        except Exception:
            pass
    return 1280, 720  # fallback típico LDPlayer
