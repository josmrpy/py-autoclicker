"""
El nombre "hotkey" se menciona 30+ veces en todo el código (autoclicker + pytoclicker).

Quiero aclarar que "hotkey" es un typo, lo usé solo para diferenciarlo claramente
    de [KeyCode, Key] de pynput, "hotkey" solo es un tipo str que hace referencia a
    una tecla individual que presiona el usuario, ya sea [1, $, a, shift]...

No es lo mismo que la definición real de "hotkey" (una combinación de teclas),
    el programa no soporta combinaciones de teclas

Al estar tan integrado al código, es más estable mantenerlo así.

- Josimar M. (josmr.py)
"""

import sys
import ctypes
import threading
import json
import subprocess
from pathlib import Path
from typing import Literal, overload, TypeAlias
from configparser import ConfigParser

from pynput.keyboard import Listener

import tkinter as tk
from tkinter import ttk, messagebox

from autoclicker import Clicker, stringToKey

APP_VERSION = "3.0.2"

DEFAULT_CONFIG = {
    "clicker": {"key": "e", "seconds": "0.005", "lang": "spanish", "alpha": "0.8"}
}

LANGUAGE_FILES = {
    "spanish": "es.json",
    "english": "en.json",
}


# * FUNCIONES AUXILIARES : para cargar cosas
def getRelativePath(relativePath: str):
    # Junto al script, o en la carpeta .dist al compilar con Nuitka (standalone)
    return Path(__file__).parent / relativePath


def loadTranslations(language):
    language = language if language in LANGUAGE_FILES else "spanish"
    with open(getRelativePath(LANGUAGE_FILES[language]), "r", encoding="utf-8") as f:
        translations = json.load(f)
    return translations


## * CONFIGURACION E IDIOMA : json, configparser
CONFIG_PATH = getRelativePath("config.ini")

config = ConfigParser()


def writeConfig():
    with open(CONFIG_PATH, "w") as f:
        config.write(f)
        f.flush()


def restoreConfig():
    for section, key in DEFAULT_CONFIG.items():
        config[section] = key
    writeConfig()


## * MANEJO DE ERRORES EN EL CONFIG.INI : restablecer si...
try:
    # ! Si no existe
    if not CONFIG_PATH.exists():
        raise FileNotFoundError("config.ini file doesn't exist")

    config.read(CONFIG_PATH)

    configSections = config.sections()
    # ! Si falta la sección [clicker]
    if "clicker" not in configSections:
        raise KeyError("config.ini file is missing a section")
    # Según el DEFAULT_CONFIG...
    for key in DEFAULT_CONFIG["clicker"]:
        # ! Si falta una key en el .ini del usuario
        if key not in config["clicker"]:
            raise KeyError("A key is missing")
        value = config["clicker"][key]
        # ! Si un valor está vacío
        if not value:
            raise ValueError("Value is empty")
        # ! Si un numero no se puede convertir
        elif key in ("seconds", "alpha"):
            float(value)  # ValueError
        # ! Si el idioma no existe
        elif key == "lang":
            if value not in LANGUAGE_FILES:
                raise ValueError("language not supported")
        # ! Si la tecla de activación no es correcta
        else:
            if not stringToKey(value):
                raise ValueError("not a valid key")
except (FileNotFoundError, KeyError, ValueError) as e:
    restoreConfig()
    config.read(CONFIG_PATH)

### * CARGAR CONFIG
HOTKEY = config.get("clicker", "key")
INTERVAL = config.getfloat("clicker", "seconds")
LANG = config.get("clicker", "lang").strip().lower()
# TODO: Solo se puede cambiar desde el propio .ini, talvez agregarlo al TopLevel(configWindow)
ALPHA = config.getfloat("clicker", "alpha", fallback="0.8")

translations = loadTranslations(LANG)

clicker = Clicker(HOTKEY, INTERVAL)

## * FUENTES DE LETRA : variables, funciones y cargado
FREDOKA_WEIGHTS = Literal["Medium", "Bold", "One", "dingbats"]
NUNITO_WEIGHTS = Literal["Medium", "SemiBold"]
fontFamily: TypeAlias = Literal["Fredoka", "Nunito"]
fontWeight: TypeAlias = FREDOKA_WEIGHTS | NUNITO_WEIGHTS

FONT_FILES = [
    "Fredoka-Medium",
    "Fredoka-Bold",
    "Fredoka-One",
    "Fredoka-dingbats",
    "Nunito-Medium",
    "Nunito-SemiBold",
]


@overload
def getFont(family: Literal["Fredoka"], weight: FREDOKA_WEIGHTS, size: int): ...
@overload
def getFont(family: Literal["Nunito"], weight: NUNITO_WEIGHTS, size: int): ...


def getFont(family: fontFamily, weight: fontWeight, size: int):
    return (f"{family} {weight}", size)


def load_font(fontPath: Path) -> bool:
    if not fontPath.exists():
        return False
    gdi32 = ctypes.WinDLL("gdi32.dll")
    result = gdi32.AddFontResourceExW(str(fontPath), 0x10, 0)
    return result != 0


def loadFonts() -> list:
    failed = []
    for name in FONT_FILES:
        if not load_font(getRelativePath(f"assets/fonts/{name}.ttf")):
            failed.append(name)
    return failed


(print(failed) for failed in loadFonts())

# * VENTANA PRINCIPAL : root indica el estado del clicker
ROOT_SIZE = [270, 35]

## Colores
BACKGROUND = "#14181e"
FOREGROUND = "#f4f4f6"
FOREGROUND_MUTED = "#b9bec8"  # color inactivo
ACCENT = "#b30a48"
ACCENT_MUTED = "#8f083a"  # muted o hover
ACCENT_DARK = "#5c0526"
ACTIVE_COLOR = "#236b73"
SLATE = "#515a64"

root = tk.Tk()
root.geometry(f"{ROOT_SIZE[0]}x{ROOT_SIZE[1]}")
root.configure(bg=BACKGROUND)
root.iconbitmap(getRelativePath("assets/iconbitmap.ico"))
root.minsize(*ROOT_SIZE)
root.title(f"PytoClicker v{APP_VERSION}")
root.resizable(True, False)
root.attributes("-alpha", ALPHA)
root.attributes("-topmost", True)

## * Estilos de las ventanas (style.configure)
style = ttk.Style(root)
style.theme_use("clam")

style.configure(".", foreground=FOREGROUND, background=BACKGROUND)

style.configure(
    "Status.TLabel", font=getFont("Fredoka", "Bold", 14), foreground=FOREGROUND_MUTED
)

# Boton para abrir la configWindow : STYLE
style.configure(
    "Dingbats.TButton",
    font=getFont("Fredoka", "dingbats", 14),
    background=ACCENT,
    foreground=FOREGROUND,
    borderwidth=0,
)
style.map(
    "Dingbats.TButton",
    background=[("active", ACCENT_MUTED)],
    foreground=[("active", FOREGROUND)],
)

# Anclar el indicador (el icono de gato) : STYLE
style.configure(
    "Dingbats.TCheckbutton",
    font=getFont("Fredoka", "dingbats", 18),
    background=BACKGROUND,
    foreground=FOREGROUND,
)
style.map(
    "Dingbats.TCheckbutton",
    background=[("active", BACKGROUND)],
    foreground=[("selected", ACTIVE_COLOR), ("active", ACCENT_MUTED)],
)

# Icono del programa, titulo, descripciones, etc. : STYLE
style.configure(
    "Icon.TLabel", font=getFont("Fredoka", "dingbats", 48), foreground=ACCENT
)
style.configure("OneTitle.TLabel", font=getFont("Fredoka", "One", 20))
style.configure("FredokaTitle.TLabel", font=getFont("Fredoka", "Medium", 20))
style.configure("Nunito.TLabel", font=getFont("Nunito", "SemiBold", 16))
style.configure("FreOne.TLabel", font=getFont("Fredoka", "One", 16))
style.configure("info.TLabel", font=getFont("Fredoka", "Medium", 14))

# Tecla de activación e intervalo : STYLE
style.configure(
    "Entry.TEntry",
    font=getFont("Nunito", "SemiBold", 33),
    fieldbackground=ACCENT_DARK,
    foreground=FOREGROUND,
    insertcolor=FOREGROUND,
    borderwidth=0,
)

# Cambiar idioma : STYLE
style.configure(
    "Language.TCombobox",
    fieldbackground=ACCENT_DARK,
    background=ACCENT_DARK,
    foreground=FOREGROUND,
    arrowsize=16,
    arrowcolor=FOREGROUND,
)
style.map(
    "Language.TCombobox",
    fieldbackground=[("readonly", ACCENT_DARK)],
    foreground=[("readonly", FOREGROUND)],
)

# Botón con color de acento (carmesí) : STYLE
style.configure(
    "Accent.TButton",
    font=getFont("Fredoka", "One", 14),
    background=ACCENT,
    foreground="#FFFFFF",
    borderwidth=0,
    padding=4,
)
style.map(
    "Accent.TButton",
    background=[("active", ACCENT_MUTED), ("pressed", ACCENT_MUTED)],
)

# Botón secundario neutro (gris) : STYLE
style.configure(
    "settings.TButton",
    font=getFont("Fredoka", "One", 14),
    background=SLATE,
    foreground=FOREGROUND_MUTED,
    borderwidth=0,
    padding=4,
)
style.map(
    "settings.TButton",
    background=[("active", ACCENT_MUTED)],
    foreground=[("active", FOREGROUND)],
)


### Alternar y ajustar el comportamiento del titlebar de root
def toggleTitlebar():
    isMaximized = root.state() == "zoomed"
    if anchorEnabled.get():
        if isMaximized:
            root.state("normal")
            # width x height + x + y
            new_geo = f"{root.winfo_screenwidth()}x{root.winfo_reqheight()}+0+0"
        else:
            new_geo = root.geometry()
        root.withdraw()
        extra_button.configure(text="m", command=root.destroy)
        root.overrideredirect(True)
        root.geometry(new_geo)
    else:
        root.withdraw()
        extra_button.configure(text="8", command=lambda: configWindow.deiconify())
        root.overrideredirect(False)
        if root.winfo_width() > root.winfo_screenwidth() / 1.1:
            root.geometry(f"{ROOT_SIZE[0]}x{ROOT_SIZE[1]}")
    root.update_idletasks()
    root.deiconify()


main_frame = ttk.Frame(root, padding=2)
main_frame.pack(fill=tk.BOTH, expand=True)

### Avisa cuando se activa el clicker o no / alterna el estado de titlebar
statusVariable = tk.StringVar(value=translations["status"]["inactive"])
anchorEnabled = tk.BooleanVar()

statusLabel = ttk.Label(
    main_frame,
    textvariable=statusVariable,
    style="Status.TLabel",
    width=16,
    anchor="center",
)

### Desactivar la titlebar; anclando la ventana en el proceso
pin_button = ttk.Checkbutton(
    main_frame,
    text="e",
    variable=anchorEnabled,
    style="Dingbats.TCheckbutton",
    command=toggleTitlebar,
)

### Sirve para cerrar el programa / abrir la configuracion
extra_button = ttk.Button(
    main_frame,
    text="8",
    style="Dingbats.TButton",
    command=lambda: configWindow.deiconify(),
    width=3,
)

extra_button.pack(side=tk.LEFT)
statusLabel.pack(side=tk.LEFT, expand=True, fill=tk.X)
pin_button.pack(side=tk.LEFT)

# * VENTANA SECUNDARIA -> configuración del autoclicker
configWindow = tk.Toplevel(root)
configWindow.title(translations["settings"]["title"].format(version=APP_VERSION))
configWindow.iconbitmap(getRelativePath("assets/favicon.ico"))
configWindow.configure(padx=12, pady=6, bg=BACKGROUND)
configWindow.resizable(False, False)
configWindow.protocol("WM_DELETE_WINDOW", configWindow.withdraw)


## Bloquear la barra de estado cada vez que se enfoca la configWindow
def handleSettingsFocus(isFocused: bool):
    clicker.locked = isFocused
    clicker.force_sleep(isFocused)


configWindow.bind("<FocusIn>", lambda *_: handleSettingsFocus(True))
configWindow.bind("<FocusOut>", lambda *_: handleSettingsFocus(False))


## * Funciones que cambian la configuración del programa (restablecer/aplicar)
def restartWindow():
    # Nuitka define __compiled__ en los módulos compilados
    if "__compiled__" in globals():
        executable = Path(sys.argv[0]).resolve()
        command = [str(executable), *sys.argv[1:]]
        working_directory = str(executable.parent)
    else:
        script = Path(sys.argv[0]).resolve()
        command = [sys.executable, str(script), *sys.argv[1:]]
        working_directory = str(script.parent)
    try:
        subprocess.Popen(command, cwd=working_directory, close_fds=True)
    except OSError as error:
        # TODO: Añadir a translations
        messagebox.showerror(
            "Error al reiniciar",
            f"No se pudo iniciar una nueva instancia:\n{error}",
        )
        return
    root.destroy()


def applyChanges():
    interval = interval_var.get()
    try:
        interval = float(interval)
        if interval <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror(
            translations["validation"]["invalid_value_title"],
            translations["validation"]["invalid_interval"],
        )
        return
    config.set("clicker", "key", hotkeyVar.get())
    config.set("clicker", "seconds", str(interval))
    config.set("clicker", "lang", languageVar.get())
    writeConfig()
    messagebox.showinfo(
        translations["messages"]["applied_title"],
        translations["messages"]["applied_body"],
    )
    root.after(100, restartWindow)


def resetDefault():
    restoreConfig()
    messagebox.showinfo(
        translations["messages"]["reset_title"],
        translations["messages"]["reset_body"],
    )
    root.after(100, restartWindow)


## Cambiar la tecla de activación : 1
settings_row = ttk.Frame(configWindow)
hotkeyFrame = ttk.Frame(settings_row)

hotkeyVar = tk.StringVar(value=HOTKEY)
hotkeyEntry = ttk.Entry(
    hotkeyFrame,
    font=getFont("Nunito", "SemiBold", 14),
    textvariable=hotkeyVar,
    style="Entry.TEntry",
    width=14,
)


# Registra la tecla que soltó el usuario (menos shift)
def onKeyRelease(_):
    if not clicker.last_key:
        return
    if clicker.last_key not in ["shift", "shift_r"]:
        hotkeyVar.set(clicker.last_key)
        clicker.last_key = None


hotkeyEntry.bind("<KeyPress>", "break")
hotkeyEntry.bind("<KeyRelease>", onKeyRelease)

## Cambiar el intervalo de clicks : 2
interval_frame = ttk.Frame(settings_row)
interval_var = tk.DoubleVar(value=INTERVAL)


# Descarta cualquier cosa que no sea formato float (0.0)
def validateFloat(new_value):
    if new_value == "":
        return True
    try:
        float(new_value)
        return True
    except ValueError:
        return False


interval_entry = ttk.Entry(
    interval_frame,
    font=getFont("Nunito", "SemiBold", 16),
    textvariable=interval_var,
    validate="key",
    validatecommand=(root.register(validateFloat), "%P"),
    style="Entry.TEntry",
    width=14,
)

## Cambiar idioma del programa : 3
language_frame = ttk.Frame(configWindow)
languageVar = tk.StringVar(value=LANG)

language_entry = ttk.Combobox(
    language_frame,
    state="readonly",
    textvariable=languageVar,
    values=("spanish", "english"),
    font=getFont("Nunito", "SemiBold", 14),
    style="Language.TCombobox",
    width=16,
)

## Aplicar cambios o restaurar (botones) : 4
actions_frame = ttk.Frame(configWindow, padding=8)

reset_note = ttk.Label(
    actions_frame,
    font=getFont("Nunito", "SemiBold", 11),
    text=translations["settings"]["close_to_start"],
    foreground=FOREGROUND_MUTED,
)

apply_button = ttk.Button(
    actions_frame,
    style="Accent.TButton",
    text=translations["settings"]["apply"],
    command=applyChanges,
)

reset_button = ttk.Button(
    actions_frame,
    style="settings.TButton",
    text=translations["settings"]["reset"],
    command=resetDefault,
)

### Crear+Empaquetar Icono, descripción, titulo...
ttk.Label(configWindow, text="8", style="Icon.TLabel").pack()

ttk.Label(
    configWindow,
    font=getFont("Fredoka", "One", 26),
    text=translations["welcome"]["title"],
).pack()

ttk.Label(
    configWindow,
    font=getFont("Fredoka", "Medium", 19),
    text=f"PytoClicker v{APP_VERSION}",
).pack()

### Empaquetar 1 y 2 + sus etiquetas
settings_row.pack(pady=8, fill="x")
settings_row.columnconfigure((0, 1), weight=1)
hotkeyFrame.grid(row=0, column=0, sticky="ew", padx=(0, 8))
interval_frame.grid(row=0, column=1, sticky="ew", padx=(8, 0))

ttk.Label(
    hotkeyFrame,
    font=getFont("Fredoka", "Medium", 14),
    text=translations["settings"]["change_hotkey"],
).pack()
hotkeyEntry.pack(padx=16)

ttk.Label(
    interval_frame,
    font=getFont("Fredoka", "Medium", 14),
    text=translations["settings"]["click_interval"],
).pack()
interval_entry.pack(padx=16)

### Empaquetar 3 + sus etiquetas
language_frame.pack(pady=8, fill="x")

ttk.Label(
    language_frame,
    font=getFont("Fredoka", "Medium", 14),
    text=translations["settings"]["language"],
).pack()
language_entry.pack()

### Empaquetar 4
actions_frame.pack(fill="both", expand=True)

reset_note.pack(pady=4)
apply_button.pack(side="left", expand=True)
reset_button.pack(side="left", expand=True)

footer_frame = ttk.Frame(configWindow)
footer_frame.pack(pady=(6, 8), padx=8)

ttk.Label(
    footer_frame,
    font=getFont("Fredoka", "One", 12),
    foreground=ACCENT,
    text="?",
).pack(side="left", padx=(0, 4))

ttk.Label(
    footer_frame,
    font=getFont("Nunito", "SemiBold", 10),
    foreground=FOREGROUND_MUTED,
    text=translations["welcome"]["footer"].format(hotkey=HOTKEY),
).pack(side="left", padx=(4, 0))

# * Funciones que actualizan la barra de estado (root)
statusList = [
    translations["status"]["inactive"],
    translations["status"]["active"],
    translations["status"]["sleep"],
]


def changeStatus(statusIndex, labelEnabled, statusColor):
    """Cambia el estado del clicker en la ventana principal.
    Args:
        statusIndex (int): 0 = DESACTIVADO, 1 = ACTIVADO, 2 = EN REPOSO
        labelEnabled (bool): True = habilitado, False = deshabilitado
        statusColor: Colores del texto del estado
    """
    statusVariable.set(statusList[statusIndex])
    statusLabel.configure(state="normal" if labelEnabled else "disabled")
    style.configure("Status.TLabel", foreground=statusColor)


def updateLabel():
    if clicker.sleep_mode:
        changeStatus(2, False, FOREGROUND_MUTED)
    else:
        statusIndex = 1 if clicker.active else 0
        statusColor = ACTIVE_COLOR if clicker.active else FOREGROUND_MUTED
        changeStatus(statusIndex, True, statusColor)


# * Main loop setup : set notifier -> start thread(clickloop) -> start keyboard listener -> start ctk loop
clicker.set_notifier(lambda: root.after(0, updateLabel))
threading.Thread(target=clicker.clickLoop, daemon=True).start()
Listener(on_press=clicker.onPress, on_release=clicker.onRelease).start()
root.mainloop()
