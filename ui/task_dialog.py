from __future__ import annotations
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QPushButton, QComboBox, QScrollArea, QWidget, QCheckBox, QFrame,
    QSizePolicy, QMessageBox,
)
from PyQt6.QtCore import Qt, pyqtSignal

from models import Task, Subtask, Comment, STATUSES, STATUS_LABELS
import ui.theme as theme


def _section(text: str) -> QLabel:
    lbl = QLabel(text.upper())
    lbl.setObjectName("section")
    lbl.setContentsMargins(0, 6, 0, 3)
    return lbl


def _divider() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setFixedHeight(1)
    line.setStyleSheet(f"background:{theme._current.BORDER};border:none;")
    return line


class _SubtaskRow(QWidget):
    removed = pyqtSignal(object)

    def __init__(self, subtask: Subtask, parent=None):
        super().__init__(parent)
        self.subtask = subtask
        self.setStyleSheet("background:transparent;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 1, 0, 1)
        layout.setSpacing(8)

        self.check = QCheckBox(subtask.title)
        self.check.setChecked(subtask.done)
        self._apply_check_style(subtask.done)
        self.check.toggled.connect(self._on_toggle)

        rm = QPushButton("×")
        rm.setFixedSize(20, 20)
        rm.setCursor(Qt.CursorShape.PointingHandCursor)
        rm.setStyleSheet(
            f"QPushButton{{background:transparent;color:{theme._current.TEXT_MUTED};"
            f"border:none;font-size:14px;font-weight:300;}}"
            f"QPushButton:hover{{color:{theme._current.DANGER};}}"
        )
        rm.clicked.connect(lambda: self.removed.emit(self))

        layout.addWidget(self.check, 1)
        layout.addWidget(rm)

    def _on_toggle(self, checked: bool):
        self.subtask.done = checked
        self._apply_check_style(checked)

    def _apply_check_style(self, checked: bool):
        if checked:
            self.check.setStyleSheet(
                f"color:{theme._current.TEXT_MUTED};text-decoration:line-through;"
            )
        else:
            self.check.setStyleSheet(f"color:{theme._current.TEXT_PRIMARY};")


class _CommentBubble(QWidget):
    removed = pyqtSignal(object)

    def __init__(self, comment: Comment, parent=None):
        super().__init__(parent)
        self.comment = comment
        self.setStyleSheet("background:transparent;")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        bubble = QFrame()
        bubble.setStyleSheet(
            f"QFrame{{background:{theme._current.BG_BASE};border:1px solid {theme._current.BORDER};"
            f"border-radius:8px;}}"
        )
        b_lay = QVBoxLayout(bubble)
        b_lay.setContentsMargins(10, 8, 10, 8)
        b_lay.setSpacing(3)

        text_lbl = QLabel(comment.text)
        text_lbl.setWordWrap(True)
        text_lbl.setStyleSheet(f"color:{theme._current.TEXT_PRIMARY};border:none;background:transparent;")
        date_lbl = QLabel(comment.created_at[:16].replace("T", " "))
        date_lbl.setStyleSheet(
            f"color:{theme._current.TEXT_MUTED};font-size:10px;border:none;background:transparent;"
        )
        b_lay.addWidget(text_lbl)
        b_lay.addWidget(date_lbl)

        rm = QPushButton("×")
        rm.setFixedSize(20, 20)
        rm.setCursor(Qt.CursorShape.PointingHandCursor)
        rm.setStyleSheet(
            f"QPushButton{{background:transparent;color:{theme._current.TEXT_MUTED};"
            f"border:none;font-size:14px;font-weight:300;}}"
            f"QPushButton:hover{{color:{theme._current.DANGER};}}"
        )
        rm.clicked.connect(lambda: self.removed.emit(self))

        layout.addWidget(bubble, 1)
        layout.addWidget(rm, 0, Qt.AlignmentFlag.AlignTop)


class TaskDialog(QDialog):
    task_saved = pyqtSignal(Task)
    task_deleted = pyqtSignal(str)

    def __init__(self, task: Task, projects: list[str], parent=None):
        super().__init__(parent)
        self.task = task
        self.projects = projects
        self._subtask_rows: list[_SubtaskRow] = []
        self._comment_rows: list[_CommentBubble] = []

        self.setWindowTitle("Task")
        self.setMinimumSize(540, 680)
        self.resize(580, 720)
        self.setModal(True)
        self.setStyleSheet(f"QDialog{{background:{theme._current.BG_PANEL};}}")

        self._build_ui()
        self._populate()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(0)

        # ── Title ─────────────────────────────────────────────────────────────
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Task title…")
        self.title_edit.setStyleSheet(
            f"QLineEdit{{background:transparent;border:none;border-bottom:2px solid {theme._current.BORDER};"
            f"border-radius:0;font-size:18px;font-weight:700;color:{theme._current.TEXT_PRIMARY};"
            f"padding:4px 0 8px 0;}}"
            f"QLineEdit:focus{{border-bottom-color:{theme._current.ACCENT};}}"
        )
        root.addWidget(self.title_edit)
        root.addSpacing(16)

        # ── Project + Status row ──────────────────────────────────────────────
        meta_row = QHBoxLayout()
        meta_row.setSpacing(16)

        for label, attr in [("Project", "project_combo"), ("Status", "status_combo")]:
            col = QVBoxLayout()
            col.setSpacing(4)
            col.addWidget(_section(label))
            if label == "Project":
                self.project_combo = QComboBox()
                self.project_combo.addItems(self.projects)
                col.addWidget(self.project_combo)
            else:
                self.status_combo = QComboBox()
                for s in STATUSES:
                    self.status_combo.addItem(STATUS_LABELS[s], s)
                col.addWidget(self.status_combo)
            meta_row.addLayout(col)

        root.addLayout(meta_row)
        root.addSpacing(16)
        root.addWidget(_divider())
        root.addSpacing(12)

        # ── Description ───────────────────────────────────────────────────────
        root.addWidget(_section("Description"))
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Add context, notes, or a longer explanation…")
        self.desc_edit.setFixedHeight(80)
        root.addWidget(self.desc_edit)
        root.addSpacing(14)

        # ── Subtasks ──────────────────────────────────────────────────────────
        root.addWidget(_section("Subtasks"))

        self.subtask_container = QWidget()
        self.subtask_container.setStyleSheet("background:transparent;")
        self.subtask_layout = QVBoxLayout(self.subtask_container)
        self.subtask_layout.setContentsMargins(0, 0, 0, 0)
        self.subtask_layout.setSpacing(0)
        root.addWidget(self.subtask_container)

        sub_add_row = QHBoxLayout()
        sub_add_row.setSpacing(8)
        self.new_sub_edit = QLineEdit()
        self.new_sub_edit.setPlaceholderText("Add a subtask and press Enter…")
        self.new_sub_edit.returnPressed.connect(self._add_subtask)
        add_sub_btn = QPushButton("Add")
        add_sub_btn.setObjectName("pill")
        add_sub_btn.setFixedWidth(52)
        add_sub_btn.clicked.connect(self._add_subtask)
        sub_add_row.addWidget(self.new_sub_edit)
        sub_add_row.addWidget(add_sub_btn)
        root.addLayout(sub_add_row)
        root.addSpacing(14)

        # ── Comments ──────────────────────────────────────────────────────────
        root.addWidget(_section("Comments"))

        self.comment_scroll = QScrollArea()
        self.comment_scroll.setWidgetResizable(True)
        self.comment_scroll.setFixedHeight(130)
        self.comment_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.comment_scroll.setStyleSheet("background:transparent;border:none;")
        self.comment_inner = QWidget()
        self.comment_inner.setStyleSheet("background:transparent;")
        self.comment_layout = QVBoxLayout(self.comment_inner)
        self.comment_layout.setContentsMargins(0, 0, 0, 0)
        self.comment_layout.setSpacing(6)
        self.comment_layout.addStretch()
        self.comment_scroll.setWidget(self.comment_inner)
        root.addWidget(self.comment_scroll)

        c_add_row = QHBoxLayout()
        c_add_row.setSpacing(8)
        self.new_comment_edit = QLineEdit()
        self.new_comment_edit.setPlaceholderText("Write a comment…")
        self.new_comment_edit.returnPressed.connect(self._add_comment)
        post_btn = QPushButton("Post")
        post_btn.setObjectName("pill")
        post_btn.setFixedWidth(52)
        post_btn.clicked.connect(self._add_comment)
        c_add_row.addWidget(self.new_comment_edit)
        c_add_row.addWidget(post_btn)
        root.addLayout(c_add_row)

        root.addStretch()
        root.addSpacing(16)
        root.addWidget(_divider())
        root.addSpacing(12)

        # ── Actions ───────────────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        del_btn = QPushButton("Delete")
        del_btn.setObjectName("danger")
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.clicked.connect(self._delete)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("ghost")
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Task")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save)

        btn_row.addWidget(del_btn)
        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        root.addLayout(btn_row)

    def _populate(self):
        self.title_edit.setText(self.task.title)

        idx = self.project_combo.findText(self.task.project)
        if idx >= 0:
            self.project_combo.setCurrentIndex(idx)

        for i in range(self.status_combo.count()):
            if self.status_combo.itemData(i) == self.task.status:
                self.status_combo.setCurrentIndex(i)
                break

        self.desc_edit.setPlainText(self.task.description)

        for sub in self.task.subtasks:
            self._add_subtask_row(sub)
        for c in self.task.comments:
            self._add_comment_bubble(c)

    # ── Subtasks ──────────────────────────────────────────────────────────────

    def _add_subtask_row(self, sub: Subtask):
        row = _SubtaskRow(sub)
        row.removed.connect(self._remove_subtask_row)
        self._subtask_rows.append(row)
        self.subtask_layout.addWidget(row)

    def _remove_subtask_row(self, row: _SubtaskRow):
        self._subtask_rows.remove(row)
        row.deleteLater()

    def _add_subtask(self):
        text = self.new_sub_edit.text().strip()
        if not text:
            return
        self._add_subtask_row(Subtask(title=text))
        self.new_sub_edit.clear()

    # ── Comments ──────────────────────────────────────────────────────────────

    def _add_comment_bubble(self, comment: Comment):
        bubble = _CommentBubble(comment)
        bubble.removed.connect(self._remove_comment_bubble)
        self._comment_rows.append(bubble)
        self.comment_layout.insertWidget(self.comment_layout.count() - 1, bubble)
        self.comment_scroll.verticalScrollBar().setValue(
            self.comment_scroll.verticalScrollBar().maximum()
        )

    def _remove_comment_bubble(self, bubble: _CommentBubble):
        self._comment_rows.remove(bubble)
        bubble.deleteLater()

    def _add_comment(self):
        text = self.new_comment_edit.text().strip()
        if not text:
            return
        self._add_comment_bubble(Comment(text=text))
        self.new_comment_edit.clear()

    # ── Save / Delete ─────────────────────────────────────────────────────────

    def _save(self):
        title = self.title_edit.text().strip()
        if not title:
            self.title_edit.setFocus()
            return
        self.task.title = title
        self.task.project = self.project_combo.currentText()
        self.task.status = self.status_combo.currentData()
        self.task.description = self.desc_edit.toPlainText().strip()
        self.task.subtasks = [r.subtask for r in self._subtask_rows]
        self.task.comments = [r.comment for r in self._comment_rows]
        self.task_saved.emit(self.task)
        self.accept()

    def _delete(self):
        reply = QMessageBox.question(
            self, "Delete Task",
            f'Delete "{self.task.title}"? This cannot be undone.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.task_deleted.emit(self.task.id)
            self.accept()
