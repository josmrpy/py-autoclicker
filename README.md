# PytoClicker <img src="https://raw.githubusercontent.com/josmrpy/py-autoclicker/master/assets/iconbitmap.ico" alt="PytoClicker Icon" width="32" height="32" />

![Windows](https://img.shields.io/badge/Platform-Windows-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-blue?logo=python&logoColor=white)
[![Latest Release](https://img.shields.io/github/v/release/josmrpy/py-autoclicker?label=latest%20release&color=b30a48)](https://github.com/josmrpy/py-autoclicker/releases)

PytoClicker is a lightweight Windows desktop autoclicker with a small, configurable floating interface. It repeatedly clicks the left mouse button while enabled and lets you control it with a keyboard key.

This repository is primarily intended to showcase my work and development process.

## Features

- Set the activation key and click interval in the settings window.
- Use a short press to turn clicking on or off, or hold the activation key for more than 0.5 seconds to toggle sleep mode.
- Keep the compact toolbar above other windows and optionally pin it without a title bar.
- Choose English or Spanish; settings are saved in `config.ini`.
- Clicking is suspended while the settings window is focused.

## Requirements

- Windows
- Python 3.10 or later
- Tk support in your Python installation (included with the standard Windows installer)

## Get started

Clone the repository and open a terminal in the project directory:

```powershell
git clone https://github.com/josmrpy/py-autoclicker.git
cd py-autoclicker
```

Create and activate a virtual environment, install the dependency, and start the app:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

The settings window opens with the compact toolbar. Close the settings window to begin using the toolbar. On first run, PytoClicker creates `config.ini` beside the application script if it does not already exist.

## Build an executable

PytoClicker is packaged with [Nuitka](https://nuitka.net/), which compiles the Python code to C. Building requires a C compiler: Visual Studio 2022 or later (with the C++ tools) is recommended. Nuitka can download MinGW64 for you, but it does not work with Python 3.13 or later.

With the virtual environment active, install Nuitka and build:

```powershell
python -m pip install nuitka
python -m nuitka --mode=standalone --enable-plugin=tk-inter --windows-console-mode=disable --windows-icon-from-ico=assets/iconbitmap.ico --include-data-dir=assets=assets --include-data-files=es.json=es.json --include-data-files=en.json=en.json --output-dir=build --output-filename=PytoClicker.exe --company-name=josmr.py --product-name=PytoClicker --file-version=3.0.2 --product-version=3.0.2 main.py
```

The application is created in `build\main.dist`. To distribute it, share the whole folder, not only `PytoClicker.exe`.

## Use and configure

By default, the activation key is `e` and the click interval is `0.005` seconds.

| Action                                            | Result                                           |
| ------------------------------------------------- | ------------------------------------------------ |
| Briefly press the activation key                  | Toggle clicking on or off                        |
| Hold the activation key for more than 0.5 seconds | Toggle sleep mode                                |
| Open the settings window                          | Change the activation key, interval, or language |

The activation key can be a single character or a named key supported by `pynput`; key combinations are not supported. Applying settings or restoring defaults restarts the application for the changes to take effect. You can also edit `config.ini` while the application is closed. Its settings are:

```ini
[clicker]
key = e
seconds = 0.005
lang = spanish
alpha = 0.8
```

`seconds` must be greater than zero. `lang` can be `english` or `spanish`; `alpha` controls the toolbar opacity.

## Project files

- `main.py` — desktop interface, configuration, and application startup
- `autoclicker.py` — keyboard handling and mouse-click loop
- `en.json`, `es.json` — interface translations
- `assets/` — fonts and application icon
- `requirements.txt` — Python dependencies

## Get help

For questions or to report a problem, [open an issue](https://github.com/josmrpy/py-autoclicker/issues). Please include your Windows version, Python version, and steps to reproduce the issue.

## Contributions

This project does not currently maintain separate contribution guidelines or accept guaranteed contributions.

## License

No open-source license has been selected. Viewing the source does not grant permission to reuse, modify, or distribute it. All rights remain with the author unless otherwise stated.

## Maintainer

Created and maintained by [Josimar M. (@josmrpy)](https://github.com/josmrpy).
