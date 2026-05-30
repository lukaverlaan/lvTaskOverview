from __future__ import annotations
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy, QWidget
from PyQt6.QtCore import Qt, pyqtSignal, QPoint, QMimeData
from PyQt6.QtGui import QCursor, QPainter, QColor, QPen, QPainterPath, QDrag, QPixmap

from models import Task
import ui.theme as theme

DRAG_MIME = "application/x-lvtask-id"
DRAG_THRESHOLD = 8


class _ProgressBar(QWidget):
    def __init__(self, pct: float, color: str = "#22c55e", parent=None):
        super().__init__(parent)
        self._pct = max(0.0, min(1.0, pct))
        self._color = color
        self.setFixedHeight(3)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect()
        p.setBrush(QColor(theme._current.BORDER))
        p.setPen(Qt.PenStyle.NoPen)
        path = QPainterPath()
        path.addRoundedRect(r.x(), r.y(), r.width(), r.height(), 1.5, 1.5)
        p.drawPath(path)
        if self._pct > 0:
            p.setBrush(QColor(self._color))
            fill_w = max(6, int(r.width() * self._pct))
            fill_path = QPainterPath()
            fill_path.addRoundedRect(r.x(), r.y(), fill_w, r.height(), 1.5, 1.5)
            p.drawPath(fill_path)
        p.end()


class TaskCard(QFrame):
    clicked = pyqtSignal(Task)

    def __init__(self, task: Task, parent=None):
        super().__init__(parent)
        self.task = task
        self._drag_start: QPoint | None = None
        self._did_drag = False
        self._build()
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setMouseTracking(True)

    def _build(self):
        p = theme._current
        color = theme.project_color(self.task.project)
        self.setStyleSheet(
            f"TaskCard{{background:{p.BG_CARD};border-radius:9px;border:1px solid {p.BORDER};}}"
            f"TaskCard:hover{{background:{p.BG_CARD_HOVER};border-color:{p.TEXT_MUTED};}}"
        )
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        strip = QFrame()
        strip.setFixedWidth(3)
        strip.setStyleSheet(f"background:{color};border-radius:3px;margin:6px 0 6px 6px;")
        outer.addWidget(strip)

        content = QWidget()
        content.setStyleSheet("background:transparent;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(10, 10, 12, 10)
        layout.setSpacing(6)

        title_row = QHBoxLayout()
        title_row.setSpacing(8)
        title_lbl = QLabel(self.task.title)
        title_lbl.setWordWrap(True)
        title_lbl.setStyleSheet(f"color:{p.TEXT_PRIMARY};font-weight:600;font-size:13px;")
        title_row.addWidget(title_lbl, 1)

        indicators = QHBoxLayout()
        indicators.setSpacing(6)
        if self.task.comments:
            c_lbl = QLabel(f"💬 {len(self.task.comments)}")
            c_lbl.setStyleSheet(f"color:{p.TEXT_MUTED};font-size:10px;")
            indicators.addWidget(c_lbl)
        if self.task.subtasks:
            done = sum(1 for s in self.task.subtasks if s.done)
            s_lbl = QLabel(f"☑ {done}/{len(self.task.subtasks)}")
            s_lbl.setStyleSheet(f"color:{p.TEXT_MUTED};font-size:10px;")
            indicators.addWidget(s_lbl)
        title_row.addLayout(indicators)
        layout.addLayout(title_row)

        if self.task.description:
            text = self.task.description[:90].replace("\n", " ")
            if len(self.task.description) > 90:
                text += "…"
            desc_lbl = QLabel(text)
            desc_lbl.setWordWrap(True)
            desc_lbl.setStyleSheet(f"color:{p.TEXT_MUTED};font-size:11px;")
            layout.addWidget(desc_lbl)

        if self.task.subtasks:
            done = sum(1 for s in self.task.subtasks if s.done)
            pct = done / len(self.task.subtasks)
            bar_color = p.SUCCESS if pct == 1.0 else "#3b82f6"
            layout.addWidget(_ProgressBar(pct, bar_color))

        badge = QLabel(self.task.project)
        badge.setStyleSheet(
            f"background:{color}18;color:{color};"
            f"border-radius:4px;padding:2px 7px;font-size:10px;font-weight:600;"
        )
        badge.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        layout.addWidget(badge)

        outer.addWidget(content, 1)

    # ── Drag support ──────────────────────────────────────────────────────────

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start = event.pos()
            self._did_drag = False
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if (
            event.buttons() & Qt.MouseButton.LeftButton
            and self._drag_start is not None
            and not self._did_drag
        ):
            if (event.pos() - self._drag_start).manhattanLength() >= DRAG_THRESHOLD:
                self._did_drag = True
                self._start_drag()
                return  # widget may be deleted after drag; never touch self again
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self._did_drag:
            self.clicked.emit(self.task)
        self._drag_start = None
        self._did_drag = False
        super().mouseReleaseEvent(event)

    def _start_drag(self):
        mime = QMimeData()
        mime.setData(DRAG_MIME, self.task.id.encode())

        # Semi-transparent card pixmap as drag image
        px = self.grab()
        faded = QPixmap(px.size())
        faded.fill(Qt.GlobalColor.transparent)
        painter = QPainter(faded)
        painter.setOpacity(0.75)
        painter.drawPixmap(0, 0, px)
        painter.end()

        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.setPixmap(faded)
        drag.setHotSpot(self._drag_start or QPoint(faded.width() // 2, 20))
        drag.exec(Qt.DropAction.MoveAction)

