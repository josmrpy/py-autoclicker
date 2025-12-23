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
    'about': {
        'version': '1.4.0'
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

##### CONFIGURATION Y PATH #####
def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        appdata = Path.home() / 'AppData/Roaming/PytoClicker'
        appdata.mkdir(exist_ok=True)
        return appdata / relative_path
    return Path(__file__).parent / relative_path

CONFIG_PATH = resource_path('config.ini')

config = ConfigParser()

def write_config():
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

clicker = Clicker(HOTKEY, float(INTERVAL))

##### VENTANA PRINCIPAL #####
root = tk.Tk()

root.title(f"PytoClicker v{VERSION}")
root.resizable(True, False)
root.attributes('-alpha', 0.8)
root.attributes("-topmost", True)

def toggle_titlebar():
    is_maximized = root.state() == 'zoomed'

    if anchor_enabled.get():
        extra_button.configure(text='✖', command=root.destroy)

        if is_maximized:
            root.state('normal')
            geometry = f'{root.winfo_screenwidth()}x{root.winfo_reqheight()}+0+0'
        else:
            geometry = root.geometry()

        root.overrideredirect(True)
        root.geometry(geometry)
    else:
        extra_button.configure(text='✏️', command=lambda: settings_window.deiconify())

        root.overrideredirect(False)
        if root.winfo_width() > root.winfo_screenwidth() / 1.1:
            root.geometry('')

    # Avisa cuando se activa el clicker o no
status_var = tk.StringVar(value='DESACTIVADO')
status_label = tk.Label(root, textvariable=status_var, font=make_font('Bold', 16), padx=16)
status_label.pack(expand=True, side='left')

    # Alternar la barra de titulo
anchor_enabled = tk.BooleanVar()
pin_button = tk.Checkbutton(root, text='⚓', variable=anchor_enabled, font=make_font('Bold', 14), command=toggle_titlebar)
pin_button.pack(side='left')

    # Sirve para cerrar el programa
extra_button = tk.Button(root, text='✏️', font=(make_font('Bold', 14)), command=lambda: settings_window.deiconify(), relief='flat')
extra_button.pack(side='left')

##### VENTANA SECUNDARIA #####
settings_has_focus = threading.Event()
def handle_settings_focus(state: bool):
    settings_has_focus.set() if state else settings_has_focus.clear()
    clicker.force_sleep(state)
settings_window = tk.Toplevel(root)

settings_window.title("Configuración de Jasiel's PytoClicker v" + VERSION)
settings_window.configure(padx=16, pady=8)
settings_window.resizable(False, False)

def on_settings_close():
    settings_window.withdraw()

settings_window.protocol('WM_DELETE_WINDOW', on_settings_close)
settings_window.bind('<FocusIn>', lambda *_: handle_settings_focus(True))
settings_window.bind('<FocusOut>', lambda *_: handle_settings_focus(False))

    # Textos de bienvenida
tk.Label(
    settings_window,
    font=make_font('SemiBold', 32),
    text='¡Bienvenido de vuelta!'
).pack()

tk.Label(
    settings_window,
    font=make_font('Medium', 24),
    text="Jasiel's PytoClicker"
).pack()

tk.Label(
    settings_window,
    font=make_font('SemiBold', 16, 'Nunito'),
    text=
f"""Tecla de activación actual: {HOTKEY}

La tecla de activación funciona de dos formas:

Pulsación corta -> activar / desactivar
Mantener presionada (0.5 s) -> modo reposo"""
).pack(pady=16, padx=64)

##### CAMBIAR CONFIGURACIÓN PREDETERMINADA #####E
def on_hotkey_keyrelease(_):
    if clicker.last_key:
        hotkey_var.set(clicker.last_key)
        clicker.last_key = None

def on_interval_keypress(e):
    keysym = e.keysym

    try:
        int(keysym)
    except:
        if keysym not in ['period', 'BackSpace']:
            return 'break'
    # Cambiar la tecla hotkey

hotkey_frame = tk.Frame(settings_window)
hotkey_frame.pack(pady=16, fill='x')

hotkey_var = tk.StringVar(value=HOTKEY)

tk.Label(
    hotkey_frame,
    font=make_font('Medium', 16),
    text=f'Cambiar tecla de activación'
).pack()

hotkey_entry = tk.Entry(hotkey_frame, font=make_font('Medium', 16, 'Nunito'), textvariable=hotkey_var,)
hotkey_entry.pack(fill='x', padx=128)

hotkey_entry.bind("<KeyPress>", 'break')
hotkey_entry.bind('<KeyRelease>', on_hotkey_keyrelease)

    # Cambiar el intervalo de clicks
interval_frame = tk.Frame(settings_window)
interval_frame.pack(pady=16, fill='x')

interval_var = tk.StringVar(value=INTERVAL)

tk.Label(
    interval_frame,
    font=make_font('Medium', 16),
    text=f'Intervalo de clics (segundos)'
).pack()

interval_entry = tk.Entry(interval_frame, font=make_font('Medium', 16, 'Nunito'), textvariable=interval_var)
interval_entry.pack(fill='x', padx=128)

interval_entry.bind('<KeyPress>', on_interval_keypress)

    # Guardar configuración o restaurar valores predeterminados
def restart():
    clicker._click_event.clear()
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

    # Advertencia
tk.Label(
    actions_frame,
    font=make_font('SemiBold', 12, 'Nunito'),
    text='Cierre esta ventana para iniciar PytoClicker'
).pack(pady=8)

    # Botón de aplicar cambios
tk.Button(
    actions_frame,
    font=make_font('SemiBold', 16),
    text='Aplicar cambios',
    command=apply_changes
).pack(side='left', expand=True)

    # Botón de restaurar valores predeterminados
tk.Button(
    actions_frame,
    font=make_font('SemiBold', 16),
    text='Restablecer valores',
    command=restore_default
).pack(side='left', expand=True)

##### THREADS + NOTIFIER + LOOP PRINCIPAL #####
def update_label():
    if clicker.sleep_mode:
        status_var.set('EN REPOSO')
        status_label.configure(state='disabled')
    else:
        status_label.configure(state='active')

        if clicker.active:
            status_var.set('ACTIVADO')
        else:
            status_var.set('DESACTIVADO')

    root.minsize(status_label.winfo_reqwidth(), 0)

def handle_status():
    if settings_has_focus.is_set():
        clicker.force_sleep(True, False)

    root.after(0, update_label)

clicker.set_notifier(handle_status)

threading.Thread(target=clicker.clickloop, daemon=True).start()

listener = Listener(on_press=clicker.handle_pressing, on_release=clicker.handle_release)
listener.start()

root.mainloop()