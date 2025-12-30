import sys
import os
import ctypes
import threading
from pathlib import Path
from typing import Literal, overload
from configparser import ConfigParser

from pynput.keyboard import Listener

import tkinter as tk
from tkinter import messagebox

from autoclicker import Clicker

DEFAULT_CONFIG = {
    "about": {"version": "1.5.1"},
    "clicker": {"key": "e", "seconds": "0.005"},
}


##### FUNCIONES AUXILIARES #####
FREDOKA_WEIGHTS = Literal["Medium", "Bold", "One", "dingbats"]
NUNITO_WEIGHTS = Literal["SemiBold"]


@overload
def get_font(family: Literal["Fredoka"], weight: FREDOKA_WEIGHTS, size: int): ...
@overload
def get_font(family: Literal["Nunito"], weight: NUNITO_WEIGHTS, size: int): ...


def get_font(family: Literal["Fredoka", "Nunito"], weight: str, size: int):
    font = " ".join((family, weight))
    return (font, size)


def resource_path(relative_path, is_config=False):
    if getattr(sys, "frozen", False):
        if is_config:
            appdata = Path.home() / "AppData/Roaming/PytoClicker"
            appdata.mkdir(exist_ok=True)
            return appdata / relative_path
        else:
            base_path = Path(sys.executable).parent
            return base_path / relative_path
    return Path(__file__).parent / relative_path


def load_font(font_path):
    font_path = resource_path("assets/" + font_path)

    if not os.path.exists(font_path):
        return False

    gdi32 = ctypes.WinDLL("gdi32.dll")

    result = gdi32.AddFontResourceExW(str(font_path), 0x10, 0)
    return result != 0


##### CONFIGURATION Y PATH #####
for font in [
    "Fredoka-VariableFont",
    "Fredoka-One",
    "Fredoka-dingbats",
    "Nunito-VariableFont",
]:
    load_font(font + ".ttf")

CONFIG_PATH = resource_path("config.ini", True)

config = ConfigParser()


def write_config():
    with open(CONFIG_PATH, "w") as f:
        config.write(f)
        f.flush()
        os.fsync(f.fileno())


def restore_default_config():
    for section, key in DEFAULT_CONFIG.items():
        config[section] = key

    write_config()


# Crea el config.ini por defecto si no existe en appdata/roaming
try:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError

    config.read(CONFIG_PATH)

    program_version = DEFAULT_CONFIG["about"]["version"]
    saved_version = config.get("about", "version")

    if saved_version != program_version:
        raise ValueError
except ValueError:
    print(1)
    program_version = DEFAULT_CONFIG["about"]["version"]

    for section, option in DEFAULT_CONFIG.items():
        if not config.has_section(section):
            config.add_section(section)

        for key, value in option.items():
            if not config.has_option(section, key):
                config.set(section, key, value)

    config.set("about", "version", program_version)
    write_config()
except (FileNotFoundError, Exception):
    print(2)
    restore_default_config()
    config.read(CONFIG_PATH)

VERSION = config.get("about", "version")

HOTKEY = config.get("clicker", "key")
INTERVAL = config.get("clicker", "seconds")

clicker = Clicker(HOTKEY, float(INTERVAL))

##### VENTANA PRINCIPAL #####
root = tk.Tk()
root.geometry("300x40")
root.minsize(300, 40)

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

        extra_button.configure(text="m", command=root.destroy)

        root.overrideredirect(True)
        root.geometry(new_geo)
    else:
        root.withdraw()

        extra_button.configure(text="8", command=lambda: settings_window.deiconify())

        root.overrideredirect(False)
        if root.winfo_width() > root.winfo_screenwidth() / 1.1:
            root.geometry("300x40")

    root.update_idletasks()
    root.deiconify()


# Avisa cuando se activa el clicker o no
status_var = tk.StringVar(value="DESACTIVADO")

status_label = tk.Label(
    root,
    textvariable=status_var,
    font=get_font("Fredoka", "Bold", 16),
    width=16,
)

# Alternar la barra de titulo
anchor_enabled = tk.BooleanVar()

pin_button = tk.Checkbutton(
    root,
    text="e",
    variable=anchor_enabled,
    font=get_font("Fredoka", "dingbats", 22),
    command=toggle_titlebar,
)

# Sirve para cerrar el programa
extra_button = tk.Button(
    root,
    text="8",
    font=(get_font("Fredoka", "dingbats", 16)),
    command=lambda: settings_window.deiconify(),
    relief="flat",
)

extra_button.pack(side=tk.LEFT)

status_label.pack(side=tk.LEFT, expand=True)

pin_button.pack(side=tk.LEFT)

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


##### CAMBIAR CONFIGURACIÓN PREDETERMINADA #####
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

hotkey_var = tk.StringVar(value=HOTKEY)
hotkey_entry = tk.Entry(
    hotkey_frame,
    font=get_font("Nunito", "SemiBold", 16),
    textvariable=hotkey_var,
)

hotkey_entry.bind("<KeyPress>", "break")
hotkey_entry.bind("<KeyRelease>", on_hotkey_keyrelease)

# Cambiar el intervalo de clicks
interval_frame = tk.Frame(settings_window)

interval_var = tk.StringVar(value=INTERVAL)

interval_entry = tk.Entry(
    interval_frame,
    font=get_font("Nunito", "SemiBold", 16),
    textvariable=interval_var,
    validate="key",
    validatecommand=(root.register(validate_float), "%P"),
)

# Aplicar cambios o restaurar
actions_frame = tk.Frame(settings_window, padx=16, pady=16)

reset_note = tk.Label(
    actions_frame,
    font=get_font("Nunito", "SemiBold", 12),
    text="Cierre esta ventana para iniciar PytoClicker",
)

apply_button = tk.Button(
    actions_frame,
    font=get_font("Fredoka", "One", 16),
    text="Aplicar cambios",
    command=apply_changes,
)

reset_button = tk.Button(
    actions_frame,
    font=get_font("Fredoka", "One", 16),
    text="Restablecer valores",
    command=restore_default,
)

tk.Label(settings_window, font=get_font("Fredoka", "dingbats", 32), text="8").pack()

tk.Label(
    settings_window, font=get_font("Fredoka", "One", 32), text="¡Bienvenido de vuelta!"
).pack()

tk.Label(
    settings_window, font=get_font("Fredoka", "Medium", 24), text="Jasiel's PytoClicker"
).pack()

tk.Label(
    settings_window,
    font=get_font("Nunito", "SemiBold", 16),
    text=f"""Tecla de activación actual: {HOTKEY}

La tecla de activación funciona de dos formas:

Pulsación corta -> activar / desactivar
Mantener presionada (0.5 s) -> modo reposo""",
).pack(pady=16, padx=64)

##### 1
hotkey_frame.pack(pady=16, fill="x")

tk.Label(
    hotkey_frame,
    font=get_font("Fredoka", "Medium", 16),
    text=f"Cambiar tecla de activación",
).pack()
hotkey_entry.pack(fill="x", padx=128)

##### 2
interval_frame.pack(pady=16, fill="x")

tk.Label(
    interval_frame,
    font=get_font("Fredoka", "Medium", 16),
    text=f"Intervalo de clics (segundos)",
).pack()
interval_entry.pack(fill="x", padx=128)

##### 3
actions_frame.pack(fill="both", expand=True)

reset_note.pack(pady=8)
apply_button.pack(side="left", expand=True)
reset_button.pack(side="left", expand=True)


##### THREADS + NOTIFIER + LOOP PRINCIPAL #####
def update_label():
    if clicker.sleep_mode:
        status = "EN REPOSO"
        label_state = "disabled"
    else:
        label_state = "normal"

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
