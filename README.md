# PytoClicker

Un autoclicker ligero desarrollado en Python con una interfaz simple y configurable.

## ¿Qué hace?

PytoClicker automatiza clics del botón izquierdo del mouse a intervalos personalizables. Incluye una interfaz flotante, una tecla de activación configurable y un modo reposo para pausar rápidamente la automatización.

## Características

* Hotkey configurable.
* Intervalo de clic configurable.
* Activación mediante pulsación corta.
* Modo reposo mediante pulsación larga.
* Configuración persistente mediante `config.ini`.
* Interfaz flotante siempre visible.
* Tipografías personalizadas (Fredoka y Nunito).
* Pausa automática mientras la ventana de configuración está enfocada.

## Instalación

### Requisitos

* Python 3.6 o superior
* `pynput`

### Dependencias

```bash
pip install pynput
```

### Ejecutar

```bash
python main.py
```

## Uso

Por defecto, la aplicación utiliza:

```ini
[clicker]
key = e
seconds = 0.005
```

### Comportamiento de la hotkey

| Acción                  | Resultado                         |
| ----------------------- | --------------------------------- |
| Pulsación corta         | Activa o desactiva el autoclicker |
| Pulsación larga (>0.5s) | Activa o desactiva el modo reposo |

## Configuración

Los ajustes se almacenan en `config.ini`.

```ini
[clicker]
key = e
seconds = 0.005
```

También pueden modificarse desde la ventana de configuración integrada.

## Estructura del proyecto

```text
PytoClicker/
├── main.py
├── autoclicker.py
├── config.ini
├── assets/
└── README.md
```

## Tecnologías

* Python
* Tkinter / ttk
* pynput
* threading
* configparser
* ctypes
* Win32 API

## Versión

v2.0.3

## Autor

**Josimar M.**
GitHub: **@josmr-py**

---

Desarrollado en Python como un proyecto personal para aprender sobre interfaces gráficas, eventos globales de teclado y automatización de escritorio.
