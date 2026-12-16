# Dosya Yolu: main.py
"""Oyunu başlatır: python main.py"""
import sys

try:
    from ekran import VigilanteApp
except ModuleNotFoundError as hata:
    if hata.name.split(".")[0] not in ("textual", "rich"):
        raise
    sys.exit(
        "Textual kurulu değil. Kurulum:\n"
        "  python3 -m venv .venv\n"
        "  .venv/bin/pip install -r requirements.txt\n"
        "Sonra: .venv/bin/python main.py"
    )

import motor

if __name__ == "__main__":
    motor.hiz_yukle()
    VigilanteApp().run()
