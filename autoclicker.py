from time import sleep, perf_counter
import threading

from pynput.mouse import Controller, Button
from pynput.keyboard import KeyCode, Key


def key_to_str(hotkey: KeyCode | Key) -> str | None:
    if isinstance(hotkey, KeyCode):
        return hotkey.char
    elif isinstance(hotkey, Key):
        return hotkey.name
    return None


def str_to_key(hotkey: str) -> KeyCode | Key | None:
    if len(hotkey) == 1:
        return KeyCode.from_char(hotkey)
    elif hasattr(Key, hotkey):
        return getattr(Key, hotkey)
    return None


class Clicker:
    def __init__(self, hotkey: str, interval: float):
        self.active = False
        self.sleep_mode = False
        self.locked = False

        self.hotkey = hotkey
        self.interval = interval
        self.mouse = Controller()

        self.last_key: str | None = None
        self._press_time: float | None = None
        self._click_event = threading.Event()

        self._on_change = None

    def _notify(self):
        if self._on_change:
            self._on_change()

    def set_notifier(self, func):
        self._on_change = func
        self._notify()

    def clickloop(self):
        while True:
            self._click_event.wait()
            self.mouse.click(Button.left, 1)
            sleep(self.interval)

    def force_sleep(self, state: bool, callback=True):
        self.sleep_mode = state

        if self.sleep_mode:
            self.active = False
            self._click_event.clear()

        if callback:
            self._notify()

    def handle_pressing(self, key):
        key_name = key_to_str(key)

        if key_name != self.hotkey:
            return

        if self._press_time is None:
            self._press_time = perf_counter()

    def handle_release(self, key):
        key_name = key_to_str(key)

        if key_name:
            self.last_key = key_name
        else:
            return

        if self.locked:
            if self._press_time:
                self._press_time = None
            return

        if key_name != self.hotkey:
            return

        if not self._press_time:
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


if __name__ == "__main__":
    from pynput.keyboard import Listener

    clicker = Clicker("e", 0.005)
    threading.Thread(target=clicker.clickloop, daemon=True).start()

    def change_State():
        if clicker.sleep_mode:
            print("EN REPOSO")
        elif clicker.active:
            print("ACTIVADO")
        else:
            print("DESACTIVADO")

    clicker.set_notifier(change_State)

    listener = Listener(
        on_press=clicker.handle_pressing, on_release=clicker.handle_release
    )
    listener.start()
    listener.join()
