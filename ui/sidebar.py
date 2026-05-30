from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy, QInputDialog, QLineEdit, QMenu,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QAction
import ui.theme as theme


# ── "All Projects" nav button (no options menu) ───────────────────────────────

class _AllItem(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setChecked(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(32)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(10, 0, 10, 0)
        lay.setSpacing(9)
        self._lbl = QLabel("All Projects")
        self._lbl.setStyleSheet("background:transparent;")
        lay.addWidget(self._lbl, 1)
        self._apply_style(active=True)

    def _apply_style(self, active: bool):
        p = theme._current
        if active:
            self.setStyleSheet(
                f"QPushButton{{background:{p.ACCENT_DIM};border:none;border-radius:7px;}}"
                f"QPushButton:hover{{background:{p.ACCENT_DIM};}}"
            )
            self._lbl.setStyleSheet(f"color:{p.TEXT_PRIMARY};font-weight:600;background:transparent;")
        else:
            self.setStyleSheet(
                f"QPushButton{{background:transparent;border:none;border-radius:7px;}}"
                f"QPushButton:hover{{background:{p.BG_TAG};}}"
            )
            self._lbl.setStyleSheet(f"color:{p.TEXT_SECONDARY};background:transparent;")

    def set_active(self, active: bool):
        self.setChecked(active)
        self._apply_style(active)

    def refresh_theme(self):
        self._apply_style(self.isChecked())


# ── Project row: colored dot + label + ··· menu ───────────────────────────────

class _ProjectRow(QWidget):
    selected        = pyqtSignal(str)          # project name
    rename_requested = pyqtSignal(str)         # project name
    delete_requested = pyqtSignal(str)         # project name

    def __init__(self, name: str, active: bool = False, parent=None):
        super().__init__(parent)
        self._name = name
        self._active = active
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(32)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Main select button (dot + label)
        color = theme.project_color(name)
        self._btn = QPushButton()
        self._btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn.setCheckable(True)
        self._btn.setChecked(active)

        btn_lay = QHBoxLayout(self._btn)
        btn_lay.setContentsMargins(10, 0, 6, 0)
        btn_lay.setSpacing(9)

        self._dot = QLabel("●")
        self._dot.setFixedWidth(10)
        btn_lay.addWidget(self._dot)

        self._lbl = QLabel(name)
        self._lbl.setStyleSheet("background:transparent;")
        btn_lay.addWidget(self._lbl, 1)

        self._btn.clicked.connect(lambda: self.selected.emit(self._name))
        lay.addWidget(self._btn, 1)

        # ··· options button
        self._opts_btn = QPushButton("···")
        self._opts_btn.setFixedSize(28, 28)
        self._opts_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._opts_btn.clicked.connect(self._show_menu)
        lay.addWidget(self._opts_btn)

        self._apply_style()

    def _apply_style(self):
        p = theme._current
        color = theme.project_color(self._name)

        if self._active:
            self._btn.setStyleSheet(
                f"QPushButton{{background:{p.ACCENT_DIM};border:none;border-radius:7px 0 0 7px;}}"
                f"QPushButton:hover{{background:{p.ACCENT_DIM};}}"
            )
            self._lbl.setStyleSheet(f"color:{p.TEXT_PRIMARY};font-weight:600;background:transparent;")
            self._dot.setStyleSheet(f"color:{color};font-size:8px;background:transparent;")
        else:
            self._btn.setStyleSheet(
                f"QPushButton{{background:transparent;border:none;border-radius:7px 0 0 7px;}}"
                f"QPushButton:hover{{background:{p.BG_TAG};}}"
            )
            self._lbl.setStyleSheet(f"color:{p.TEXT_SECONDARY};background:transparent;")
            self._dot.setStyleSheet(f"color:{color}88;font-size:8px;background:transparent;")

        self._opts_btn.setStyleSheet(
            f"QPushButton{{background:transparent;border:none;border-radius:0 7px 7px 0;"
            f"color:{p.TEXT_MUTED};font-size:13px;font-weight:700;letter-spacing:1px;padding:0;}}"
            f"QPushButton:hover{{background:{p.BG_TAG};color:{p.TEXT_PRIMARY};}}"
        )

    def set_active(self, active: bool):
        self._active = active
        self._btn.setChecked(active)
        self._apply_style()

    def update_name(self, new_name: str):
        self._name = new_name
        self._lbl.setText(new_name)
        color = theme.project_color(new_name)
        self._dot.setStyleSheet(
            f"color:{color};font-size:8px;background:transparent;" if self._active
            else f"color:{color}88;font-size:8px;background:transparent;"
        )

    def refresh_theme(self):
        self._apply_style()

    def _show_menu(self):
        menu = QMenu(self)
        p = theme._current
        menu.setStyleSheet(
            f"QMenu{{background:{p.BG_PANEL};border:1px solid {p.BORDER};"
            f"border-radius:8px;padding:4px;}}"
            f"QMenu::item{{color:{p.TEXT_PRIMARY};padding:6px 16px;"
            f"border-radius:5px;margin:1px;}}"
            f"QMenu::item:selected{{background:{p.BG_TAG};}}"
        )
        rename_act = QAction("Rename", self)
        rename_act.triggered.connect(lambda: self.rename_requested.emit(self._name))
        delete_act = QAction("Delete", self)
        delete_act.triggered.connect(lambda: self.delete_requested.emit(self._name))
        menu.addAction(rename_act)
        menu.addSeparator()
        menu.addAction(delete_act)
        menu.exec(self._opts_btn.mapToGlobal(self._opts_btn.rect().bottomLeft()))


# ── Sidebar ───────────────────────────────────────────────────────────────────

class Sidebar(QWidget):
    project_selected    = pyqtSignal(str)
    project_added       = pyqtSignal(str)
    project_renamed     = pyqtSignal(str, str)   # old_name, new_name
    project_delete_requested = pyqtSignal(str)   # project_name
    theme_toggle_clicked = pyqtSignal()

    def __init__(self, projects: list[str], parent=None):
        super().__init__(parent)
        self._current = ""
        self._rows: dict[str, _ProjectRow] = {}
        self._all_btn: _AllItem | None = None
        self._all_nav_items: list = []   # _AllItem + _ProjectRow
        self.setFixedWidth(200)
        self._build(projects)

    def _apply_bg(self):
        self.setStyleSheet(f"Sidebar{{background:{theme._current.BG_PANEL};}}")

    def _build(self, projects: list[str]):
        self._apply_bg()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        inner = QWidget()
        inner.setStyleSheet("background:transparent;")
        self._inner_layout = QVBoxLayout(inner)
        self._inner_layout.setContentsMargins(12, 20, 12, 20)
        self._inner_layout.setSpacing(2)

        # Logo
        logo_row = QHBoxLayout()
        logo_row.setSpacing(8)
        self._logo_box = QLabel("lv")
        self._logo_box.setFixedSize(28, 28)
        self._logo_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._logo_box.setStyleSheet(
            f"background:{theme._current.ACCENT};color:white;border-radius:7px;"
            f"font-weight:800;font-size:13px;"
        )
        self._logo_text = QLabel("TaskOverview")
        self._logo_text.setStyleSheet(
            f"color:{theme._current.TEXT_PRIMARY};font-weight:700;font-size:14px;"
        )
        logo_row.addWidget(self._logo_box)
        logo_row.addWidget(self._logo_text)
        logo_row.addStretch()
        self._inner_layout.addLayout(logo_row)
        self._inner_layout.addSpacing(20)

        self._add_section_label("Views")
        self._all_btn = _AllItem()
        self._all_btn.clicked.connect(lambda: self._select(""))
        self._all_nav_items.append(self._all_btn)
        self._inner_layout.addWidget(self._all_btn)
        self._inner_layout.addSpacing(16)

        self._add_section_label("Projects")
        self._proj_layout = QVBoxLayout()
        self._proj_layout.setSpacing(2)
        self._inner_layout.addLayout(self._proj_layout)

        for name in projects:
            self._make_project_row(name)

        self._inner_layout.addSpacing(8)
        self._add_btn = QPushButton("+ New Project")
        self._add_btn.setObjectName("ghost")
        self._add_btn.setFixedHeight(30)
        self._add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._add_btn.clicked.connect(self._prompt_new_project)
        self._inner_layout.addWidget(self._add_btn)
        self._inner_layout.addStretch()

        # Footer: theme toggle + version
        footer = QHBoxLayout()
        footer.setSpacing(0)
        self._theme_btn = QPushButton()
        self._theme_btn.setFixedSize(32, 32)
        self._theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._theme_btn.clicked.connect(self.theme_toggle_clicked.emit)
        self._apply_theme_btn_style()
        footer.addWidget(self._theme_btn)
        footer.addStretch()
        self._ver_lbl = QLabel("v1.0")
        self._ver_lbl.setObjectName("muted")
        footer.addWidget(self._ver_lbl)
        self._inner_layout.addLayout(footer)

        outer.addWidget(inner)

    def _add_section_label(self, text: str):
        lbl = QLabel(text.upper())
        lbl.setObjectName("section")
        lbl.setContentsMargins(10, 0, 0, 4)
        self._inner_layout.addWidget(lbl)

    def _make_project_row(self, name: str) -> _ProjectRow:
        row = _ProjectRow(name, active=False)
        row.selected.connect(self._select)
        row.rename_requested.connect(self._handle_rename)
        row.delete_requested.connect(self.project_delete_requested.emit)
        self._rows[name] = row
        self._all_nav_items.append(row)
        self._proj_layout.addWidget(row)
        return row

    def _select(self, name: str):
        self._current = name
        self._all_btn.set_active(name == "")
        for n, row in self._rows.items():
            row.set_active(n == name)
        self.project_selected.emit(name)

    def _prompt_new_project(self):
        text, ok = QInputDialog.getText(
            self, "New Project", "Project name:", QLineEdit.EchoMode.Normal,
        )
        if ok and text.strip():
            name = text.strip()
            if name not in self._rows:
                self._make_project_row(name)
                self.project_added.emit(name)
            self._select(name)

    def _handle_rename(self, old_name: str):
        text, ok = QInputDialog.getText(
            self, "Rename Project", "New name:",
            QLineEdit.EchoMode.Normal, old_name,
        )
        if not ok or not text.strip() or text.strip() == old_name:
            return
        new_name = text.strip()
        if new_name in self._rows:
            return   # already exists

        row = self._rows.pop(old_name)
        row.update_name(new_name)
        # Re-wire signals with new name
        row.delete_requested.disconnect()
        row.delete_requested.connect(self.project_delete_requested.emit)
        self._rows[new_name] = row

        if self._current == old_name:
            self._current = new_name

        self.project_renamed.emit(old_name, new_name)

    # ── Public API ────────────────────────────────────────────────────────────

    def add_project(self, name: str):
        if name not in self._rows:
            self._make_project_row(name)

    def remove_project(self, name: str):
        if name not in self._rows:
            return
        row = self._rows.pop(name)
        self._all_nav_items.remove(row)
        self._proj_layout.removeWidget(row)
        row.deleteLater()
        if self._current == name:
            self._select("")

    def current_project(self) -> str:
        return self._current

    # ── Theme ─────────────────────────────────────────────────────────────────

    def _apply_theme_btn_style(self):
        p = theme._current
        self._theme_btn.setText("☀️" if theme.is_dark() else "🌙")
        self._theme_btn.setStyleSheet(
            f"QPushButton{{background:transparent;border:none;border-radius:7px;"
            f"font-size:16px;padding:0;}}"
            f"QPushButton:hover{{background:{p.BG_TAG};}}"
        )

    def refresh_theme(self):
        p = theme._current
        self._apply_bg()
        self._logo_box.setStyleSheet(
            f"background:{p.ACCENT};color:white;border-radius:7px;font-weight:800;font-size:13px;"
        )
        self._logo_text.setStyleSheet(f"color:{p.TEXT_PRIMARY};font-weight:700;font-size:14px;")
        self._all_btn.refresh_theme()
        for row in self._rows.values():
            row.refresh_theme()
        self._apply_theme_btn_style()
