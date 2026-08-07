import sys
import os
import ctypes
import threading
from pathlib import Path
from typing import Literal, overload
from configparser import ConfigParser

from pynput.keyboard import Listener

import tkinter as tk
from tkinter import ttk, messagebox

from autoclicker import Clicker

APP_VERSION = "2.0.3"

DEFAULT_CONFIG = {
    "clicker": {"key": "e", "seconds": "0.005"},
}


##### FUNCIONES AUXILIARES #####
FREDOKA_WEIGHTS = Literal["Medium", "Bold", "One", "dingbats"]
NUNITO_WEIGHTS = Literal["Medium", "SemiBold"]


@overload
def get_font(family: Literal["Fredoka"], weight: FREDOKA_WEIGHTS, size: int): ...
@overload
def get_font(family: Literal["Nunito"], weight: NUNITO_WEIGHTS, size: int): ...


def get_font(family: Literal["Fredoka", "Nunito"], weight: str, size: int):
    font = " ".join((family, weight))
    return (font, size)


def resource_path(relative_path):
    try:
        base_path = Path(getattr(sys, "_MEIPASS"))
    except AttributeError:
        base_path = Path(__file__).parent

    return base_path / relative_path


def config_path(relative_path):
    if getattr(sys, "frozen", False):
        # Corriendo como .exe
        base_path = Path(sys.executable).parent
    else:
        # Corriendo como script
        base_path = Path(__file__).parent
    return base_path / relative_path


def load_font(font_path) -> bool:
    font_path = resource_path("assets/" + font_path)

    if not os.path.exists(font_path):
        return False

    gdi32 = ctypes.WinDLL("gdi32.dll")

    result = gdi32.AddFontResourceExW(str(font_path), 0x10, 0)
    return result != 0


##### CONFIGURATION Y PATH #####
fonts = [
    "Fredoka-Medium",
    "Fredoka-Bold",
    "Fredoka-One",
    "Fredoka-dingbats",
    "Nunito-Medium",
    "Nunito-SemiBold",
]

loaded_fonts = []

for font in fonts:
    font_path = resource_path(f"assets/{font}.ttf")
    loaded = load_font(f"{font}.ttf")
    loaded_fonts.append((font, font_path, loaded))

if not getattr(sys, "frozen", False):
    for name, path, loaded in loaded_fonts:
        print(f"{name}: {'OK' if loaded else 'ERROR'} -> {path}")

CONFIG_PATH = config_path("config.ini")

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
except Exception:
    restore_default_config()
    config.read(CONFIG_PATH)

HOTKEY = config.get("clicker", "key")
INTERVAL = config.get("clicker", "seconds")

clicker = Clicker(HOTKEY, float(INTERVAL))

##### VENTANA PRINCIPAL -> root, indica el estado del clicker #####
ROOT_SIZE = [270, 35]

BACKGROUND = "#1E1B2E"  # fondo principal, gris violeta oscuro
BACKGROUND_ALT = "#272338"  # variante ligeramente más clara
FOREGROUND = "#EDE9F7"  # texto principal, lila muy claro
FOREGROUND_MUTED = "#A9A3C2"  # texto secundario / notas
ACCENT = "#8B5CF6"  # morado vibrante, para botones y estados activos
ACCENT_MUTED = "#6D28D9"  # variante oscura, hover/pressed
ACTIVE_COLOR = "#34D399"  # verde suave para el estado "ACTIVADO"
INACTIVE_COLOR = FOREGROUND_MUTED

root = tk.Tk()
root.geometry(f"{ROOT_SIZE[0]}x{ROOT_SIZE[1]}")
root.configure(bg=BACKGROUND)
root.minsize(*ROOT_SIZE)
root.title(f"PytoClicker v{APP_VERSION}")
root.resizable(True, False)
root.attributes("-alpha", 0.8)
root.attributes("-topmost", True)

### Estilos de las ventanas
style = ttk.Style(root)
style.theme_use("clam")

style.configure(".", foreground=FOREGROUND, background=BACKGROUND)

style.configure(
    "Status.TLabel", font=get_font("Fredoka", "Bold", 14), foreground=INACTIVE_COLOR
)
style.configure(
    "Dingbats.TButton",
    font=get_font("Fredoka", "dingbats", 14),
    background=BACKGROUND_ALT,
    foreground=FOREGROUND,
    borderwidth=0,
)
style.map(
    "Dingbats.TButton",
    background=[("active", ACCENT_MUTED)],
    foreground=[("active", FOREGROUND)],
)

style.configure(
    "Dingbats.TCheckbutton",
    font=get_font("Fredoka", "dingbats", 18),
    background=BACKGROUND,
    foreground=FOREGROUND,
)
style.map(
    "Dingbats.TCheckbutton",
    background=[("active", BACKGROUND)],
    foreground=[("selected", ACCENT), ("active", ACCENT)],
)

style.configure("Icon.TLabel", font=get_font("Fredoka", "dingbats", 20))
style.configure("OneTitle.TLabel", font=get_font("Fredoka", "One", 20))
style.configure("FredokaTitle.TLabel", font=get_font("Fredoka", "Medium", 20))

style.configure("Nunito.TLabel", font=get_font("Nunito", "SemiBold", 16))
style.configure("FreOne.TLabel", font=get_font("Fredoka", "One", 16))

style.configure("info.TLabel", font=get_font("Fredoka", "Medium", 14))
style.configure(
    "Entry.TEntry",
    font=get_font("Nunito", "SemiBold", 33),
    fieldbackground=BACKGROUND_ALT,
    foreground=FOREGROUND,
    insertcolor=FOREGROUND,
    borderwidth=0,
)

# Botón con color de acento (para acciones principales, ej. "Aplicar cambios")
style.configure(
    "Accent.TButton",
    font=get_font("Fredoka", "One", 16),
    background=ACCENT,
    foreground="#FFFFFF",
    borderwidth=0,
    padding=6,
)
style.map(
    "Accent.TButton",
    background=[("active", ACCENT_MUTED), ("pressed", ACCENT_MUTED)],
)

# Botón secundario neutro (ej. "Restablecer valores")
style.configure(
    "settings.TButton",
    font=get_font("Fredoka", "One", 16),
    background=BACKGROUND_ALT,
    foreground=FOREGROUND,
    borderwidth=0,
    padding=6,
)
style.map(
    "settings.TButton",
    background=[("active", ACCENT_MUTED)],
    foreground=[("active", FOREGROUND)],
)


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

        extra_button.configure(text="8", command=lambda: settings_win.deiconify())

        root.overrideredirect(False)
        if root.winfo_width() > root.winfo_screenwidth() / 1.1:
            root.geometry(f"{ROOT_SIZE[0]}x{ROOT_SIZE[1]}")

    root.update_idletasks()
    root.deiconify()


main_frame = ttk.Frame(root, padding=2)
main_frame.pack(fill=tk.BOTH, expand=True)

### Avisa cuando se activa el clicker o no / alterna el estado de titlebar
status_var = tk.StringVar(value="DESACTIVADO")
anchor_enabled = tk.BooleanVar()

status_label = ttk.Label(
    main_frame,
    textvariable=status_var,
    style="Status.TLabel",
    width=16,
    anchor="center",
)

### Desactivar la titlebar; anclando la ventana en el proceso
pin_button = ttk.Checkbutton(
    main_frame,
    text="e",
    variable=anchor_enabled,
    style="Dingbats.TCheckbutton",
    command=toggle_titlebar,
)

### Sirve para cerrar el programa / abrir la configuracion
extra_button = ttk.Button(
    main_frame,
    text="8",
    style="Dingbats.TButton",
    command=lambda: settings_win.deiconify(),
    width=3,
)

extra_button.pack(side=tk.LEFT)
status_label.pack(side=tk.LEFT, expand=True, fill=tk.X)
pin_button.pack(side=tk.LEFT)

##### VENTANA SECUNDARIA -> configuración del autoclicker #####

settings_win = tk.Toplevel(root)
settings_win.title("Configuración de Jasiel's PytoClicker v" + APP_VERSION)
settings_win.configure(padx=16, pady=8, bg=BACKGROUND)
settings_win.resizable(False, False)
settings_win.protocol("WM_DELETE_WINDOW", settings_win.withdraw)


def handle_settings_focus(state: bool):
    clicker.locked = state
    clicker.force_sleep(state)


settings_win.bind("<FocusIn>", lambda *_: handle_settings_focus(True))
settings_win.bind("<FocusOut>", lambda *_: handle_settings_focus(False))


### CAMBIAR CONFIGURACIÓN PREDETERMINADA
def restart():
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


### Cambiar la tecla hotkey
hotkey_frame = ttk.Frame(settings_win)

hotkey_var = tk.StringVar(value=HOTKEY)
hotkey_entry = ttk.Entry(
    hotkey_frame,
    font=get_font("Nunito", "SemiBold", 14),
    textvariable=hotkey_var,
    style="Entry.TEntry",
)


def on_hotkey_keyrelease(_):
    if clicker.last_key:
        hotkey_var.set(clicker.last_key)
        clicker.last_key = None


hotkey_entry.bind("<KeyPress>", "break")
hotkey_entry.bind("<KeyRelease>", on_hotkey_keyrelease)

### Cambiar el intervalo de clicks
interval_frame = ttk.Frame(settings_win)
interval_var = tk.StringVar(value=INTERVAL)


def validate_float(new_value):
    if new_value == "":
        return True
    try:
        float(new_value)
        return True
    except ValueError:
        return False


interval_entry = ttk.Entry(
    interval_frame,
    font=get_font("Nunito", "SemiBold", 16),
    textvariable=interval_var,
    validate="key",
    validatecommand=(root.register(validate_float), "%P"),
    style="Entry.TEntry",
)

### Aplicar cambios o restaurar
actions_frame = ttk.Frame(settings_win, padding=16)

reset_note = ttk.Label(
    actions_frame,
    font=get_font("Nunito", "SemiBold", 12),
    text="Cierre esta ventana para iniciar PytoClicker",
    foreground=FOREGROUND_MUTED,
)

apply_button = ttk.Button(
    actions_frame,
    style="Accent.TButton",
    text="Aplicar cambios",
    command=apply_changes,
)

reset_button = ttk.Button(
    actions_frame,
    style="settings.TButton",
    text="Restablecer valores",
    command=restore_default,
)

ttk.Label(settings_win, font=get_font("Fredoka", "dingbats", 32), text="8").pack()

ttk.Label(
    settings_win, font=get_font("Fredoka", "One", 32), text="¡Bienvenido de vuelta!"
).pack()

ttk.Label(
    settings_win,
    font=get_font("Fredoka", "Medium", 24),
    text="PytoClicker v" + APP_VERSION,
).pack()

ttk.Label(
    settings_win,
    font=get_font("Nunito", "SemiBold", 16),
    foreground=FOREGROUND_MUTED,
    text=f"""Tecla de activación actual: {HOTKEY}

La tecla de activación funciona de dos formas:

Pulsación corta -> activar / desactivar
Mantener presionada (0.5 s) -> modo reposo""",
).pack(pady=16, padx=64)

##### 1
hotkey_frame.pack(pady=16, fill="x")

ttk.Label(
    hotkey_frame,
    font=get_font("Fredoka", "Medium", 16),
    text=f"Cambiar tecla de activación",
).pack()
hotkey_entry.pack(fill="x", padx=128)

##### 2
interval_frame.pack(pady=16, fill="x")

ttk.Label(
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


##### -> THREADS + NOTIFIER + LOOP PRINCIPAL #####
def update_label():
    if clicker.sleep_mode:
        status = "EN REPOSO"
        label_state = "disabled"
        status_color = INACTIVE_COLOR
    else:
        label_state = "normal"

        if clicker.active:
            status = "ACTIVADO"
            status_color = ACTIVE_COLOR
        else:
            status = "DESACTIVADO"
            status_color = INACTIVE_COLOR

    status_var.set(status)
    status_label.configure(state=label_state)
    style.configure("Status.TLabel", foreground=status_color)


clicker.set_notifier(lambda: root.after(0, update_label))

threading.Thread(target=clicker.clickloop, daemon=True).start()

Listener(on_press=clicker.handle_pressing, on_release=clicker.handle_release).start()

root.mainloop()
