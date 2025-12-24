import sys
import os
from pathlib import Path

import threading
import tkinter as tk
from tkinter import messagebox

from typing import Literal
from configparser import ConfigParser
from pynput.keyboard import Listener

from autoclicker import Clicker

DEFAULT_CONFIG = {
    "about": {"version": "1.4.1"},
    "clicker": {"key": "e", "seconds": "0.005"},
}


##### FUNCIONES AUXILIARES #####
def make_font(
    weight: Literal["Regular", "Medium", "SemiBold", "Bold"],
    size: int,
    family: Literal["Fredoka", "Nunito"] = "Fredoka",
):
    return (" ".join((family, weight)), size)


def resource_path(relative_path):
    if getattr(sys, "frozen", False):
        appdata = Path.home() / "AppData/Roaming/PytoClicker"
        appdata.mkdir(exist_ok=True)
        return appdata / relative_path
    return Path(__file__).parent / relative_path


def write_config():
    with open(CONFIG_PATH, "w") as f:
        config.write(f)
        f.flush()
        os.fsync(f.fileno())


def restore_default_config():
    for section, values in DEFAULT_CONFIG.items():
        config[section] = values

    write_config()


##### CONFIGURATION Y PATH #####
CONFIG_PATH = resource_path("config.ini")

config = ConfigParser()

# Crea el config.ini por defecto si no existe en appdata/roaming
if not CONFIG_PATH.exists():
    restore_default_config()

try:
    config.read(CONFIG_PATH)
except:
    restore_default_config()
    config.read(CONFIG_PATH)

# Actualiza la versión en config.ini si es necesario
if config.get("about", "version") != DEFAULT_CONFIG["about"]["version"]:
    config.set("about", "version", DEFAULT_CONFIG["about"]["version"])

    write_config()

VERSION = config.get("about", "version")

HOTKEY = config.get("clicker", "key")
INTERVAL = config.get("clicker", "seconds")

clicker = Clicker(HOTKEY, float(INTERVAL))

##### VENTANA PRINCIPAL #####
root = tk.Tk()
root.title(f"PytoClicker v{VERSION}")
root.resizable(True, False)
root.attributes("-alpha", 0.8)
root.attributes("-topmost", True)


def toggle_titlebar():
    is_zoomed = root.state() == "zoomed"

    if anchor_enabled.get():
        if is_zoomed:
            root.state("normal")
            new_geo = f"{root.winfo_screenwidth()}x{root.winfo_reqheight()}+0+0"
        else:
            new_geo = root.geometry()

        root.withdraw()

        extra_button.configure(text="✖", command=root.destroy)

        root.overrideredirect(True)
        root.geometry(new_geo)
    else:
        root.withdraw()

        extra_button.configure(text="✏️", command=lambda: settings_window.deiconify())

        root.overrideredirect(False)
        if root.winfo_width() > root.winfo_screenwidth() / 1.1:
            root.geometry("")

    root.update_idletasks()
    root.deiconify()


# Avisa cuando se activa el clicker o no
status_var = tk.StringVar(value="DESACTIVADO")

status_label = tk.Label(
    root, textvariable=status_var, font=make_font("Bold", 16), width=16
)
status_label.pack(expand=True, side="left")

root.update_idletasks()
root.minsize(status_label.winfo_reqwidth(), 0)

# Alternar la barra de titulo
anchor_enabled = tk.BooleanVar()
pin_button = tk.Checkbutton(
    root,
    text="⚓",
    variable=anchor_enabled,
    font=make_font("Bold", 14),
    command=toggle_titlebar,
)
pin_button.pack(side="left")

# Sirve para cerrar el programa
extra_button = tk.Button(
    root,
    text="✏️",
    font=(make_font("Bold", 14)),
    command=lambda: settings_window.deiconify(),
    relief="flat",
)
extra_button.pack(side="left")

##### VENTANA SECUNDARIA #####
settings_has_focus = threading.Event()

settings_window = tk.Toplevel(root)
settings_window.title("Configuración de Jasiel's PytoClicker v" + VERSION)
settings_window.configure(padx=16, pady=8)
settings_window.resizable(False, False)


def handle_settings_focus(state: bool):
    clicker.locked = state

    if state:
        settings_has_focus.set()
    else:
        settings_has_focus.clear()

    clicker.force_sleep(state)


settings_window.protocol("WM_DELETE_WINDOW", settings_window.withdraw)
settings_window.bind("<FocusIn>", lambda *_: handle_settings_focus(True))
settings_window.bind("<FocusOut>", lambda *_: handle_settings_focus(False))

# Textos de bienvenida
tk.Label(
    settings_window, font=make_font("SemiBold", 32), text="¡Bienvenido de vuelta!"
).pack()

tk.Label(
    settings_window, font=make_font("Medium", 24), text="Jasiel's PytoClicker"
).pack()

tk.Label(
    settings_window,
    font=make_font("SemiBold", 16, "Nunito"),
    text=f"""Tecla de activación actual: {HOTKEY}

La tecla de activación funciona de dos formas:

Pulsación corta -> activar / desactivar
Mantener presionada (0.5 s) -> modo reposo""",
).pack(pady=16, padx=64)


##### CAMBIAR CONFIGURACIÓN PREDETERMINADA #####
def on_hotkey_keyrelease(_):
    if clicker.last_key:
        hotkey_var.set(clicker.last_key)
        clicker.last_key = None


def validate_float(new_value):
    if new_value == "":
        return True
    try:
        float(new_value)
        return True
    except ValueError:
        return False


# Cambiar la tecla hotkey
hotkey_frame = tk.Frame(settings_window)
hotkey_frame.pack(pady=16, fill="x")

tk.Label(
    hotkey_frame, font=make_font("Medium", 16), text=f"Cambiar tecla de activación"
).pack()

hotkey_var = tk.StringVar(value=HOTKEY)
hotkey_entry = tk.Entry(
    hotkey_frame,
    font=make_font("Medium", 16, "Nunito"),
    textvariable=hotkey_var,
)
hotkey_entry.pack(fill="x", padx=128)

hotkey_entry.bind("<KeyPress>", "break")
hotkey_entry.bind("<KeyRelease>", on_hotkey_keyrelease)

# Cambiar el intervalo de clicks
interval_frame = tk.Frame(settings_window)
interval_frame.pack(pady=16, fill="x")

tk.Label(
    interval_frame, font=make_font("Medium", 16), text=f"Intervalo de clics (segundos)"
).pack()

vcmd = (root.register(validate_float), "%P")

interval_var = tk.StringVar(value=INTERVAL)

interval_entry = tk.Entry(
    interval_frame,
    font=make_font("Medium", 16, "Nunito"),
    textvariable=interval_var,
    validate="key",
    validatecommand=vcmd,
)
interval_entry.pack(fill="x", padx=128)


# Guardar configuración o restaurar valores predeterminados
def restart():
    listener.stop()
    root.destroy()
    os.execv(sys.executable, [sys.executable] + sys.argv)


def apply_changes():
    interval = interval_var.get().strip()

    try:
        interval = float(interval)

        if interval <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror(
            "Valor inválido",
            "Asegúrate de colocar un número válido mayor que 0 (segundos)",
        )
        return

    config.set("clicker", "key", hotkey_var.get())
    config.set("clicker", "seconds", str(interval))

    write_config()

    messagebox.showinfo(
        "Cambios aplicados",
        "Los cambios se aplicaron correctamente.\n\n"
        "Se reiniciará el programa para que entren en efecto.",
    )

    root.after(100, restart)


def restore_default():
    restore_default_config()

    messagebox.showinfo(
        "Valores restablecidos",
        "Los valores por defecto se han restaurado correctamente.\n\n"
        "Se reiniciará el programa para que entren en efecto.",
    )

    root.after(100, restart)


actions_frame = tk.Frame(settings_window, padx=16, pady=16)
actions_frame.pack(fill="both", expand=True)

# Advertencia
tk.Label(
    actions_frame,
    font=make_font("SemiBold", 12, "Nunito"),
    text="Cierre esta ventana para iniciar PytoClicker",
).pack(pady=8)

# Botón de aplicar cambios
tk.Button(
    actions_frame,
    font=make_font("SemiBold", 16),
    text="Aplicar cambios",
    command=apply_changes,
).pack(side="left", expand=True)

# Botón de restaurar valores predeterminados
tk.Button(
    actions_frame,
    font=make_font("SemiBold", 16),
    text="Restablecer valores",
    command=restore_default,
).pack(side="left", expand=True)


##### THREADS + NOTIFIER + LOOP PRINCIPAL #####
def update_label():
    if clicker.sleep_mode:
        status = "EN REPOSO"
        label_state = "normal"
    else:
        label_state = "active"

        if clicker.active:
            status = "ACTIVADO"
        else:
            status = "DESACTIVADO"

    status_var.set(status)
    status_label.configure(state=label_state)


clicker.set_notifier(lambda: root.after(0, update_label))

threading.Thread(target=clicker.clickloop, daemon=True).start()

listener = Listener(on_press=clicker.handle_pressing, on_release=clicker.handle_release)
listener.start()

root.mainloop()
