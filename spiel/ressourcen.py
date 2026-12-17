"""Aufloesung gebuendelter und normaler Spieldateien."""

from pathlib import Path
import sys


def pfad_zu_ressource(*teile: str) -> Path:
    """Liefert einen Pfad im Projekt oder im PyInstaller-Bundle."""
    gebuendeltes_verzeichnis = getattr(sys, "_MEIPASS", None)
    if isinstance(gebuendeltes_verzeichnis, str):
        basis = Path(gebuendeltes_verzeichnis)
    else:
        basis = Path(__file__).resolve().parents[1]
    return basis.joinpath(*teile)
