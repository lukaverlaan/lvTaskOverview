from __future__ import annotations
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QScrollArea,
    QPushButton, QFrame, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal, QPoint
from PyQt6.QtGui import QPainter, QColor, QPainterPath

from models import Task, STATUSES, STATUS_LABELS
from ui.task_card import TaskCard, DRAG_MIME
import ui.theme as theme

COL_ICONS = {"open": "○", "in_progress": "◑", "finished": "●"}


class _TopBar(QWidget):
    def __init__(self, color: str, parent=None):
        super().__init__(parent)
        self._color = color
        self.setFixedHeight(3)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor(self._color))
        p.setPen(Qt.PenStyle.NoPen)
        path = QPainterPath()
        r = self.rect()
        path.addRoundedRect(r.x(), r.y(), r.width(), r.height(), 1.5, 1.5)
        p.drawPath(path)
        p.end()


class Column(QWidget):
    add_task_requested = pyqtSignal(str)
    task_clicked = pyqtSignal(Task)
    task_dropped = pyqtSignal(str, str)

    def __init__(self, status: str, parent=None):
        super().__init__(parent)
        self.status = status
        self._cards: dict[str, TaskCard] = {}

        self.setAcceptDrops(True)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self._apply_col_style()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 12)
        layout.setSpacing(0)

        accent = self._accent_color()
        self._top_bar = _TopBar(accent)
        layout.addWidget(self._top_bar)

        header = QWidget()
        header.setStyleSheet("background:transparent;")
        hlay = QHBoxLayout(header)
        hlay.setContentsMargins(14, 12, 14, 8)
        hlay.setSpacing(8)

        self._icon_lbl = QLabel(COL_ICONS[status])
        self._icon_lbl.setStyleSheet(
            f"color:{accent};font-size:14px;background:transparent;"
        )
        hlay.addWidget(self._icon_lbl)

        self._title_lbl = QLabel(STATUS_LABELS[status])
        self._title_lbl.setStyleSheet(
            f"color:{theme._current.TEXT_PRIMARY};font-weight:700;font-size:14px;background:transparent;"
        )
        hlay.addWidget(self._title_lbl)
        hlay.addStretch()

        self.count_pill = QLabel("0")
        self._apply_count_style()
        hlay.addWidget(self.count_pill)
        layout.addWidget(header)

        self._div = QFrame()
        self._div.setFrameShape(QFrame.Shape.HLine)
        self._div.setFixedHeight(1)
        self._apply_div_style()
        layout.addWidget(self._div)
        layout.addSpacing(6)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet("background:transparent;border:none;")
        self.inner = QWidget()
        self.inner.setStyleSheet("background:transparent;")
        self.cards_layout = QVBoxLayout(self.inner)
        self.cards_layout.setContentsMargins(10, 0, 10, 0)
        self.cards_layout.setSpacing(8)
        self.cards_layout.addStretch()
        self.scroll.setWidget(self.inner)
        layout.addWidget(self.scroll, 1)

        self._indicator = QFrame(self)
        self._indicator.setFixedHeight(2)
        self._apply_indicator_style()
        self._indicator.hide()

        if status == "open":
            layout.addSpacing(8)
            btn_wrapper = QWidget()
            btn_wrapper.setStyleSheet("background:transparent;")
            btn_lay = QHBoxLayout(btn_wrapper)
            btn_lay.setContentsMargins(10, 0, 10, 0)
            add_btn = QPushButton("+ Add Task")
            add_btn.setObjectName("ghost")
            add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            add_btn.clicked.connect(lambda: self.add_task_requested.emit(self.status))
            btn_lay.addWidget(add_btn)
            layout.addWidget(btn_wrapper)

    def _accent_color(self) -> str:
        return {
            "open":        theme._current.COL_OPEN_ACCENT,
            "in_progress": theme._current.COL_PROGRESS_ACCENT,
            "finished":    theme._current.COL_DONE_ACCENT,
        }[self.status]

    def _apply_col_style(self):
        p = theme._current
        self.setStyleSheet(
            f"Column{{background:{p.BG_PANEL};border-radius:10px;border:1px solid {p.BORDER};}}"
        )

    def _apply_count_style(self):
        p = theme._current
        self.count_pill.setStyleSheet(
            f"background:{p.BG_TAG};color:{p.TEXT_MUTED};"
            f"border-radius:9px;padding:1px 8px;font-size:11px;font-weight:600;"
        )

    def _apply_div_style(self):
        self._div.setStyleSheet(f"background:{theme._current.BORDER};border:none;margin:0 12px;")

    def _apply_indicator_style(self):
        self._indicator.setStyleSheet(f"background:{theme._current.ACCENT};border-radius:1px;")

    def refresh_theme(self):
        accent = self._accent_color()
        p = theme._current
        self._apply_col_style()
        self._top_bar._color = accent
        self._top_bar.update()
        self._icon_lbl.setStyleSheet(f"color:{accent};font-size:14px;background:transparent;")
        self._title_lbl.setStyleSheet(
            f"color:{p.TEXT_PRIMARY};font-weight:700;font-size:14px;background:transparent;"
        )
        self._apply_count_style()
        self._apply_div_style()
        self._apply_indicator_style()
        self.scroll.setStyleSheet("background:transparent;border:none;")
        self.inner.setStyleSheet("background:transparent;")

    # ── Drag-and-drop ─────────────────────────────────────────────────────────

    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat(DRAG_MIME):
            event.acceptProposedAction()
            self._update_indicator(event.position().toPoint())

    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat(DRAG_MIME):
            event.acceptProposedAction()
            self._update_indicator(event.position().toPoint())

    def dragLeaveEvent(self, event):
        self._indicator.hide()

    def dropEvent(self, event):
        self._indicator.hide()
        if event.mimeData().hasFormat(DRAG_MIME):
            task_id = event.mimeData().data(DRAG_MIME).data().decode()
            event.acceptProposedAction()
            self.task_dropped.emit(task_id, self.status)

    def _update_indicator(self, col_pos: QPoint):
        inner_pos = self.inner.mapFrom(self, col_pos)
        cards = [
            self.cards_layout.itemAt(i).widget()
            for i in range(self.cards_layout.count() - 1)
            if self.cards_layout.itemAt(i).widget()
        ]
        insert_y_inner = 0
        for card in cards:
            if inner_pos.y() < card.y() + card.height() // 2:
                insert_y_inner = card.y() - 5
                break
            insert_y_inner = card.y() + card.height() + 3
        indicator_y = self.inner.mapTo(self, QPoint(0, insert_y_inner)).y()
        pad = 14
        self._indicator.setGeometry(pad, indicator_y, self.width() - pad * 2, 2)
        self._indicator.show()
        self._indicator.raise_()

    # ── Card management ───────────────────────────────────────────────────────

    def set_tasks(self, tasks: list[Task]):
        for card in list(self._cards.values()):
            self.cards_layout.removeWidget(card)
            card.deleteLater()
        self._cards.clear()
        for task in tasks:
            self._insert_card(task)
        self._update_count()

    def add_card(self, task: Task):
        if task.id in self._cards:
            self.update_card(task)
        else:
            self._insert_card(task)
        self._update_count()

    def remove_card(self, task_id: str):
        if task_id in self._cards:
            card = self._cards.pop(task_id)
            self.cards_layout.removeWidget(card)
            card.deleteLater()
        self._update_count()

    def update_card(self, task: Task):
        if task.id in self._cards:
            old = self._cards[task.id]
            idx = self.cards_layout.indexOf(old)
            old.hide()
            self.cards_layout.removeWidget(old)
            old.deleteLater()
            new = TaskCard(task)
            new.clicked.connect(self.task_clicked.emit)
            self._cards[task.id] = new
            self.cards_layout.insertWidget(idx, new)
            new.show()

    def _insert_card(self, task: Task):
        card = TaskCard(task)
        card.clicked.connect(self.task_clicked.emit)
        self._cards[task.id] = card
        self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)

    def _update_count(self):
        self.count_pill.setText(str(len(self._cards)))


class BoardWidget(QWidget):
    add_task_requested = pyqtSignal(str)
    task_open_requested = pyqtSignal(Task)
    task_status_changed = pyqtSignal(str, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._columns: dict[str, Column] = {}
        self._build()

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        for status in STATUSES:
            col = Column(status)
            col.add_task_requested.connect(self.add_task_requested.emit)
            col.task_clicked.connect(self.task_open_requested.emit)
            col.task_dropped.connect(self.task_status_changed.emit)
            self._columns[status] = col
            layout.addWidget(col)

    def refresh(self, tasks: list[Task]):
        grouped: dict[str, list[Task]] = {s: [] for s in STATUSES}
        for task in tasks:
            if task.status in grouped:
                grouped[task.status].append(task)
        for status, col in self._columns.items():
            col.set_tasks(grouped[status])

    def refresh_theme(self, tasks: list[Task]):
        for col in self._columns.values():
            col.refresh_theme()
        self.refresh(tasks)

    def apply_task_update(self, task: Task, old_status: str | None):
        if old_status and old_status != task.status:
            self._columns[old_status].remove_card(task.id)
        col = self._columns.get(task.status)
        if col:
            col.add_card(task)
