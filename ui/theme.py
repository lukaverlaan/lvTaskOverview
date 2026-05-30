"""Color palettes and Qt stylesheet — supports dark and light mode."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Palette:
    BG_BASE: str
    BG_PANEL: str
    BG_CARD: str
    BG_CARD_HOVER: str
    BG_INPUT: str
    BG_TAG: str
    BORDER: str
    BORDER_FOCUS: str
    TEXT_PRIMARY: str
    TEXT_SECONDARY: str
    TEXT_MUTED: str
    ACCENT: str
    ACCENT_HOVER: str
    ACCENT_DIM: str
    SUCCESS: str
    DANGER: str
    COL_OPEN_ACCENT: str
    COL_PROGRESS_ACCENT: str
    COL_DONE_ACCENT: str
    COL_OPEN_BG: str
    COL_PROGRESS_BG: str
    COL_DONE_BG: str


DARK = Palette(
    BG_BASE="#0e0e10",
    BG_PANEL="#17171a",
    BG_CARD="#1c1c1f",
    BG_CARD_HOVER="#222227",
    BG_INPUT="#111113",
    BG_TAG="#27272a",
    BORDER="#27272a",
    BORDER_FOCUS="#7c6fee",
    TEXT_PRIMARY="#f4f4f5",
    TEXT_SECONDARY="#a1a1aa",
    TEXT_MUTED="#52525b",
    ACCENT="#7c6fee",
    ACCENT_HOVER="#6d5fe0",
    ACCENT_DIM="#7c6fee22",
    SUCCESS="#22c55e",
    DANGER="#ef4444",
    COL_OPEN_ACCENT="#52525b",
    COL_PROGRESS_ACCENT="#3b82f6",
    COL_DONE_ACCENT="#22c55e",
    COL_OPEN_BG="#17171a",
    COL_PROGRESS_BG="#17171a",
    COL_DONE_BG="#17171a",
)

LIGHT = Palette(
    BG_BASE="#f2f2f7",
    BG_PANEL="#ffffff",
    BG_CARD="#ffffff",
    BG_CARD_HOVER="#f5f5f7",
    BG_INPUT="#f2f2f7",
    BG_TAG="#e5e5ea",
    BORDER="#d1d1d6",
    BORDER_FOCUS="#7c6fee",
    TEXT_PRIMARY="#1c1c1e",
    TEXT_SECONDARY="#6c6c70",
    TEXT_MUTED="#aeaeb2",
    ACCENT="#7c6fee",
    ACCENT_HOVER="#6d5fe0",
    ACCENT_DIM="#7c6fee18",
    SUCCESS="#16a34a",
    DANGER="#dc2626",
    COL_OPEN_ACCENT="#9ca3af",
    COL_PROGRESS_ACCENT="#3b82f6",
    COL_DONE_ACCENT="#16a34a",
    COL_OPEN_BG="#ffffff",
    COL_PROGRESS_BG="#ffffff",
    COL_DONE_BG="#ffffff",
)

# ── Project colors ────────────────────────────────────────────────────────────
PROJECT_COLORS = {
    "Buildrr":        "#818cf8",
    "school":         "#fb923c",
    "SprookjesCraft": "#34d399",
}
EXTRA_COLORS = ["#f472b6", "#a78bfa", "#22d3ee", "#86efac", "#fbbf24"]


def project_color(name: str) -> str:
    if name in PROJECT_COLORS:
        return PROJECT_COLORS[name]
    return EXTRA_COLORS[abs(hash(name)) % len(EXTRA_COLORS)]


# ── Active palette (set at startup / on toggle) ───────────────────────────────
_current: Palette = DARK


def set_dark(dark: bool) -> None:
    global _current
    _current = DARK if dark else LIGHT


def is_dark() -> bool:
    return _current is DARK


def get(attr: str) -> str:
    return getattr(_current, attr)


# Convenience aliases — always reflect current palette
def _p(attr: str) -> str:
    return getattr(_current, attr)


def build_stylesheet(p: Palette) -> str:
    return f"""
QMainWindow, QWidget {{
    background-color: {p.BG_BASE};
    color: {p.TEXT_PRIMARY};
    font-family: "Helvetica Neue", "Segoe UI", "Ubuntu", sans-serif;
    font-size: 13px;
}}

QScrollArea {{ border: none; background: transparent; }}

QScrollBar:vertical {{
    background: transparent; width: 6px; margin: 2px;
}}
QScrollBar::handle:vertical {{
    background: {p.BORDER}; border-radius: 3px; min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{ background: {p.TEXT_MUTED}; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}

QScrollBar:horizontal {{
    background: transparent; height: 6px; margin: 2px;
}}
QScrollBar::handle:horizontal {{
    background: {p.BORDER}; border-radius: 3px; min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{ background: {p.TEXT_MUTED}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}

QPushButton {{
    background-color: {p.ACCENT};
    color: #ffffff;
    border: none;
    border-radius: 7px;
    padding: 7px 16px;
    font-weight: 600;
    font-size: 13px;
}}
QPushButton:hover {{ background-color: {p.ACCENT_HOVER}; }}
QPushButton:pressed {{ background-color: #5d50c8; }}

QPushButton#ghost {{
    background: transparent;
    color: {p.TEXT_SECONDARY};
    border: 1px solid {p.BORDER};
    border-radius: 7px;
}}
QPushButton#ghost:hover {{
    background: {p.BG_TAG};
    color: {p.TEXT_PRIMARY};
    border-color: {p.TEXT_MUTED};
}}

QPushButton#pill {{
    background: {p.BG_TAG};
    color: {p.TEXT_SECONDARY};
    border: none;
    border-radius: 5px;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 500;
}}
QPushButton#pill:hover {{
    background: {p.BORDER};
    color: {p.TEXT_PRIMARY};
}}

QPushButton#danger {{
    background: {"#450a0a" if p is DARK else "#fef2f2"};
    color: {p.DANGER};
    border: 1px solid {"#7f1d1d" if p is DARK else "#fca5a5"};
}}
QPushButton#danger:hover {{
    background: {"#7f1d1d" if p is DARK else "#fee2e2"};
}}

QLineEdit, QTextEdit, QPlainTextEdit {{
    background-color: {p.BG_INPUT};
    color: {p.TEXT_PRIMARY};
    border: 1px solid {p.BORDER};
    border-radius: 7px;
    padding: 7px 10px;
    selection-background-color: {p.ACCENT};
}}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
    border-color: {p.BORDER_FOCUS};
}}

QComboBox {{
    background-color: {p.BG_INPUT};
    color: {p.TEXT_PRIMARY};
    border: 1px solid {p.BORDER};
    border-radius: 7px;
    padding: 6px 10px;
    min-width: 80px;
}}
QComboBox:focus {{ border-color: {p.BORDER_FOCUS}; }}
QComboBox::drop-down {{ border: none; width: 24px; }}
QComboBox::down-arrow {{ image: none; width: 0; }}
QComboBox QAbstractItemView {{
    background: {p.BG_PANEL};
    color: {p.TEXT_PRIMARY};
    border: 1px solid {p.BORDER};
    border-radius: 7px;
    padding: 4px;
    selection-background-color: {p.ACCENT};
    outline: none;
}}

QLabel {{
    color: {p.TEXT_PRIMARY};
    background: transparent;
}}
QLabel#muted {{
    color: {p.TEXT_MUTED};
    font-size: 11px;
}}
QLabel#section {{
    color: {p.TEXT_MUTED};
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.8px;
}}

QCheckBox {{
    color: {p.TEXT_PRIMARY};
    spacing: 8px;
}}
QCheckBox::indicator {{
    width: 15px; height: 15px;
    border-radius: 4px;
    border: 1.5px solid {p.BORDER};
    background: transparent;
}}
QCheckBox::indicator:hover {{ border-color: {p.ACCENT}; }}
QCheckBox::indicator:checked {{
    background-color: {p.SUCCESS};
    border-color: {p.SUCCESS};
}}

QDialog {{ background: {p.BG_PANEL}; }}
QMessageBox {{ background: {p.BG_PANEL}; }}
QSplitter::handle {{ background: {p.BORDER}; width: 1px; }}

QToolTip {{
    background: {p.BG_PANEL};
    color: {p.TEXT_PRIMARY};
    border: 1px solid {p.BORDER};
    border-radius: 5px;
    padding: 4px 8px;
    font-size: 12px;
}}
"""


def stylesheet() -> str:
    return build_stylesheet(_current)
