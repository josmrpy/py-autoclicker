import sys
import os
from pathlib import Path

import threading
import tkinter as tk
from tkinter import messagebox

from typing import Literal
from time import sleep, perf_counter
from configparser import ConfigParser

from pynput.mouse import Controller, Button
from pynput.keyboard import Listener, KeyCode, Key

DEFAULT_CONFIG = {
    'about': {
        'version': '1.3.2'
    },
    'clicker': {
        'key': 'e',
        'seconds': '0.005'
    }
}

##### FUNCIONES AUXILIARES #####
def make_font(
    weight: Literal['Regular', 'Medium', 'SemiBold', 'Bold'],
    size: int,
    family: Literal['Fredoka', 'Nunito'] = 'Fredoka'
    ):
    return (' '.join((family, weight)), size)

def key_to_str(key) -> str | None:
    if isinstance(key, KeyCode):
        return key.char
    elif isinstance(key, Key):
        return key.name
    return None

def str_to_key(key: str) -> KeyCode | Key | None:
    if len(key) == 1:
        return KeyCode.from_char(key)
    elif hasattr(Key, key):
        return getattr(Key, key)
    return None

##### CONFIGURATION Y PATH #####
def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        appdata = Path.home() / 'AppData/Roaming/PytoClicker'
        appdata.mkdir(exist_ok=True)
        return appdata / relative_path
    return Path(__file__).parent / relative_path

CONFIG_PATH = resource_path('config.ini')

config = ConfigParser()

def write_config(*args, **kwargs):
    with open(CONFIG_PATH, 'w') as f:
        config.write(f)
        f.flush()
        os.fsync(f.fileno())

    # Crea el config.ini por defecto si no existe en appdata/roaming
if not CONFIG_PATH.exists():
    for section, values in DEFAULT_CONFIG.items():
        config[section] = values

    write_config()

config.read(CONFIG_PATH)

    # Actualiza la versión en config.ini si es necesario
if config.get('about', 'version') != DEFAULT_CONFIG['about']['version']:
    config.set('about', 'version', DEFAULT_CONFIG['about']['version'])

    write_config()

VERSION = config.get('about', 'version')

HOTKEY = config.get('clicker', 'key') # default: E
INTERVAL = config.get('clicker', 'seconds') # default: 0.005

# CLASS Y CLICKER
mouse = Controller()

class Clicker:
    def __init__(self):
        self.active = False
        self.sleep_mode = False

        self.hotkey = HOTKEY
        self.interval = float(INTERVAL)

        self._press_time = None
        self._click_event = threading.Event()

    def clickloop(self):
        while True:
            self._click_event.wait()
            mouse.click(Button.left, 1)
            sleep(self.interval)

    def handle_pressing(self, key):
        key_name = key_to_str(key)

        if key_name != self.hotkey:
            return

        if self._press_time is None:
            self._press_time = perf_counter()

    def handle_release(self, key):
        key_name = key_to_str(key)

        if not key_name:
            return

        if is_writing.is_set():
            settings_window.after(0, hotkey_var.set, key_name)
            is_writing.clear()
            return

        if key_name != self.hotkey:
            return

        if self._press_time is None:
            return

        elapsed = perf_counter() - self._press_time
        self._press_time = None

        if not settings_has_focus.is_set():
            if elapsed > 0.5:
                self.sleep_mode = not self.sleep_mode

                if self.sleep_mode:
                    self.active = False
                    self._click_event.clear()

                    root.after(0, status_text.set, 'EN REPOSO')
                else:
                    root.after(0, status_text.set, 'DESACTIVADO')
            elif not self.sleep_mode:
                self.active = not self.active

                if self.active:
                    self._click_event.set()
                else:
                    self._click_event.clear()

                root.after(0, update_label)

clicker = Clicker()

##### VENTANA PRINCIPAL #####
root = tk.Tk()

root.title(f"PytoClicker v{VERSION}")
root.resizable(True, False)
root.attributes('-alpha', 0.8)
root.attributes("-topmost", True)

def update_label():
    status_text.set('ACTIVADO' if clicker.active else 'DESACTIVADO')
    root.update_idletasks()
    root.minsize(status_label.winfo_reqwidth(), 0)

def toggle_titlebar():
    is_maximized = root.state() == 'zoomed'

    if anchor_enabled.get():
        close_button.configure(text='✖', command=root.destroy)

        if is_maximized:
            root.state('normal')
            geometry = f'{root.winfo_screenwidth()}x{root.winfo_reqheight()}+0+0'
        else:
            geometry = root.geometry()

        root.overrideredirect(True)
        root.geometry(geometry)
    else:
        close_button.configure(text='✏️', command=lambda: settings_window.deiconify())

        root.overrideredirect(False)
        if root.winfo_width() > root.winfo_screenwidth() / 1.1:
            root.geometry('')

    # Avisa cuando se activa el clicker o no
status_text = tk.StringVar(value='DESACTIVADO')
status_label = tk.Label(root, textvariable=status_text, font=make_font('Bold', 16), padx=16)
status_label.pack(expand=True, side='left')

    # Alternar la barra de titulo
anchor_enabled = tk.BooleanVar()
pin_button = tk.Checkbutton(root, text='⚓', variable=anchor_enabled, font=make_font('Bold', 14), command=toggle_titlebar)
pin_button.pack(side='left')

    # Sirve para cerrar el programa
close_button = tk.Button(root, text='✏️', font=(make_font('Bold', 14)), command=lambda: settings_window.deiconify(), relief='flat')
close_button.pack(side='left')

##### VENTANA SECUNDARIA #####
settings_has_focus = threading.Event()
settings_window = tk.Toplevel(root)

settings_window.title("Configuración de Jasiel's PytoClicker v" + VERSION)
settings_window.configure(padx=16, pady=8)
settings_window.resizable(False, False)

def on_close():
    settings_has_focus.clear()
    settings_window.withdraw()

settings_window.protocol('WM_DELETE_WINDOW', on_close)
settings_window.bind('<FocusIn>', lambda *_: settings_has_focus.set())
settings_window.bind('<FocusOut>', lambda *_: settings_has_focus.clear())

tk.Label(settings_window, font=make_font('SemiBold', 32), text='¡Bienvenido de vuelta!').pack()
tk.Label(settings_window, font=make_font('Medium', 24), text="Jasiel's PytoClicker").pack()

advice = f"""Tecla de activación actual: {HOTKEY}

La tecla de activación funciona de dos formas:

Pulsación corta -> activar / desactivar
Mantener presionada (0.5 s) -> modo reposo"""
tk.Label(settings_window, font=make_font('SemiBold', 16, 'Nunito'), text=advice).pack(pady=16, padx=64)

    # Cambiar la tecla hotkey
is_writing = threading.Event()

hotkey_frame = tk.Frame(settings_window)
hotkey_frame.pack(pady=16, fill='x')

hotkey_var = tk.StringVar(value=HOTKEY)

tk.Label(hotkey_frame, font=make_font('Medium', 16), text=f'Cambiar tecla de activación').pack()
hotkey_entry = tk.Entry(hotkey_frame, font=make_font('Medium', 16, 'Nunito'), textvariable=hotkey_var,)
hotkey_entry.pack(fill='x', padx=128)

def on_keypress(*_):
    is_writing.set()
    return 'break'

hotkey_entry.bind("<KeyPress>", on_keypress)

    # Cambiar el intervalo de clicks
interval_frame = tk.Frame(settings_window)
interval_frame.pack(pady=16, fill='x')

interval_var = tk.StringVar(value=INTERVAL)

tk.Label(interval_frame, font=make_font('Medium', 16), text=f'Intervalo de clics (segundos)').pack()
interval_entry = tk.Entry(interval_frame, font=make_font('Medium', 16, 'Nunito'), textvariable=interval_var)
interval_entry.pack(fill='x', padx=128)

    # Guardar configuración o restaurar valores predeterminados
def restart():
    listener.stop()
    clicker._click_event.clear()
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
            'Valor inválido',
            'Asegúrate de colocar un número válido mayor que 0 (segundos)'
            )
        return

    config.set('clicker', 'key', hotkey_var.get())
    config.set('clicker', 'seconds', str(interval))

    write_config()

    messagebox.showinfo(
        'Cambios aplicados',
        'Los cambios se aplicaron correctamente.\n\n'
        'Se reiniciará el programa para que entren en efecto.'
        )

    root.after(100, restart)

def restore_default():
    for section, values in DEFAULT_CONFIG.items():
        config[section] = values

    write_config()

    messagebox.showinfo(
        'Valores restablecidos',
        'Los valores por defecto se han restaurado correctamente.\n\n'
        'Se reiniciará el programa para que entren en efecto.'
        )

    root.after(100, restart)

actions_frame = tk.Frame(settings_window, padx=16, pady=16)
actions_frame.pack(fill='both', expand=True)

tk.Label(
    actions_frame,
    font=make_font('SemiBold', 12, 'Nunito'),
    text='Cierre esta ventana para iniciar PytoClicker').pack(pady=8)

apply_button = tk.Button(actions_frame, font=make_font('SemiBold', 16), text='Aplicar cambios', command=apply_changes)
apply_button.pack(side='left', expand=True)

restore_button = tk.Button(actions_frame, font=make_font('SemiBold', 16), text='Restablecer valores', command=restore_default)
restore_button.pack(side='left', expand=True)

# Threads + loop principal
threading.Thread(target=clicker.clickloop, daemon=True).start()

listener = Listener(on_press=clicker.handle_pressing, on_release=clicker.handle_release)
listener.start()

root.mainloop()