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

from time import sleep, perf_counter
import threading

from pynput.mouse import Controller, Button
from pynput.keyboard import KeyCode, Key


def keyToString(hotkey: KeyCode | Key) -> str | None:
    if isinstance(hotkey, KeyCode):
        return hotkey.char
    elif isinstance(hotkey, Key):
        return hotkey.name
    return None


def stringToKey(hotkey: str) -> KeyCode | Key | None:
    if len(hotkey) == 1:
        return KeyCode.from_char(hotkey)
    elif hasattr(Key, hotkey):
        return getattr(Key, hotkey)
    return None


class Clicker:
    def __init__(self, hotkey: str = "e", interval: float = 0.005):
        self.active = False
        self.sleep_mode = False
        self.locked = False

        self.hotkey = hotkey
        self.interval = interval
        self.mouse = Controller()

        self.last_key: str | None = None
        self._press_time: float | None = None
        self._click_event = threading.Event()

        # Notifier callback function
        self._on_change = None

    def _notify(self):
        if self._on_change:
            self._on_change()

    def set_notifier(self, func):
        """Externamente, func puede ser esto: (lambda: root.after(0, update_label) o cualquier otra función (como en el ejemplo del main)

        Args:
            func (Callable): Función que se ejecutará cuando cambie el estado del clicker.
            ejemplo: (lambda: root.after(0, update_label) o (change_state)
        """
        self._on_change = func
        self._notify()

    def force_sleep(self, state: bool, callback=True):
        self.sleep_mode = state

        if self.sleep_mode:
            self.active = False
            self._click_event.clear()

        if callback:
            self._notify()

    def onPress(self, keyDown):
        keyDown = keyToString(keyDown)

        if keyDown != self.hotkey:
            return

        if self._press_time is None:
            self._press_time = perf_counter()

    def onRelease(self, keyUp):
        keyUp = keyToString(keyUp)

        # safeReturn : si la tecla no existe (devuelve None)
        if keyUp:
            self.last_key = keyUp
        else:
            return

        # safeReturn : si la barra de estado está bloqueada
        if self.locked:
            if self._press_time:
                self._press_time = None
            return

        # safeReturn : si la tecla no es la de activación
        if keyUp != self.hotkey:
            return

        # safeReturn : si aun no ha registrado pulsaciones
        if self._press_time is None:
            return

        elapsed = perf_counter() - self._press_time
        self._press_time = None

        if elapsed > 0.5:
            self.force_sleep(not self.sleep_mode)
        elif not self.sleep_mode:
            self.active = not self.active

            if self.active:
                self._click_event.set()
            else:
                self._click_event.clear()

            self._notify()

    def clickLoop(self):
        while True:
            self._click_event.wait()
            self.mouse.click(Button.left, 1)
            sleep(self.interval)


if __name__ == "__main__":
    from pynput.keyboard import Listener

    clicker = Clicker()
    threading.Thread(target=clicker.clickLoop, daemon=True).start()

    def change_state():
        if clicker.sleep_mode:
            print("EN REPOSO")
        elif clicker.active:
            print("ACTIVADO")
        else:
            print("DESACTIVADO")

    clicker.set_notifier(change_state)
    listener = Listener(on_press=clicker.onPress, on_release=clicker.onRelease)
    listener.start()
    listener.join()
