from __future__ import annotations
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QFrame, QPushButton, QApplication, QMessageBox,
)
from PyQt6.QtCore import Qt

from models import Task
from storage import Storage
from ui.sidebar import Sidebar
from ui.board_widget import BoardWidget
from ui.task_dialog import TaskDialog
import ui.theme as theme


class MainWindow(QMainWindow):
    def __init__(self, storage: Storage):
        super().__init__()
        self.storage = storage
        self._current_project = ""

        # Load saved theme preference
        dark = storage.get_setting("dark_mode", True)
        theme.set_dark(dark)

        self.setWindowTitle("lvTaskOverview")
        self.resize(1220, 800)
        self.setMinimumSize(900, 600)

        self._build_ui()
        self._load()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Sidebar
        projects = self.storage.get_projects()
        self.sidebar = Sidebar(projects)
        self.sidebar.project_selected.connect(self._on_project_selected)
        self.sidebar.project_added.connect(self._on_project_added)
        root.addWidget(self.sidebar)

        self._sep = QFrame()
        self._sep.setFrameShape(QFrame.Shape.VLine)
        self._sep.setFixedWidth(1)
        root.addWidget(self._sep)

        # Right pane
        self._right = QWidget()
        right_layout = QVBoxLayout(self._right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Header bar
        self._header_bar = QWidget()
        self._header_bar.setFixedHeight(56)
        hb_layout = QHBoxLayout(self._header_bar)
        hb_layout.setContentsMargins(24, 0, 16, 0)
        hb_layout.setSpacing(12)

        self.header_lbl = QLabel("All Projects")
        self.header_lbl.setStyleSheet("font-weight:700;font-size:15px;")
        hb_layout.addWidget(self.header_lbl)
        hb_layout.addStretch()

        self.task_count_lbl = QLabel("")
        hb_layout.addWidget(self.task_count_lbl)

        right_layout.addWidget(self._header_bar)

        board_wrapper = QWidget()
        board_wrapper.setStyleSheet("background:transparent;")
        bw_layout = QVBoxLayout(board_wrapper)
        bw_layout.setContentsMargins(20, 20, 20, 20)

        self.board = BoardWidget()
        self.board.add_task_requested.connect(self._on_add_task)
        self.board.task_open_requested.connect(self._open_task_dialog)
        self.board.task_status_changed.connect(self._on_task_status_changed)
        bw_layout.addWidget(self.board)
        right_layout.addWidget(board_wrapper, 1)

        root.addWidget(self._right, 1)

        self.sidebar.theme_toggle_clicked.connect(self._toggle_theme)
        self.sidebar.project_renamed.connect(self._on_project_renamed)
        self.sidebar.project_delete_requested.connect(self._on_project_delete_requested)
        self._apply_structural_styles()

    def _apply_structural_styles(self):
        p = theme._current
        self._sep.setStyleSheet(f"background:{p.BORDER};border:none;")
        self._right.setStyleSheet(f"background:{p.BG_BASE};")
        self._header_bar.setStyleSheet(
            f"background:{p.BG_PANEL};border-bottom:1px solid {p.BORDER};"
        )
        self.header_lbl.setStyleSheet(
            f"color:{p.TEXT_PRIMARY};font-weight:700;font-size:15px;"
        )
        self.task_count_lbl.setStyleSheet(f"color:{p.TEXT_MUTED};font-size:12px;")

    def _load(self):
        self._refresh_board()

    def _visible_tasks(self) -> list[Task]:
        tasks = self.storage.get_tasks()
        if self._current_project:
            tasks = [t for t in tasks if t.project == self._current_project]
        return tasks

    def _refresh_board(self):
        tasks = self._visible_tasks()
        self.board.refresh(tasks)
        n = len(tasks)
        self.task_count_lbl.setText(f"{n} task{'s' if n != 1 else ''}")

    def _toggle_theme(self):
        dark = not theme.is_dark()
        theme.set_dark(dark)
        self.storage.set_setting("dark_mode", dark)

        # Re-apply global Qt stylesheet
        QApplication.instance().setStyleSheet(theme.stylesheet())

        # Re-apply structural widget styles
        self._apply_structural_styles()

        # Refresh sidebar and board (rebuilds all cards with new palette)
        self.sidebar.refresh_theme()
        self.board.refresh_theme(self._visible_tasks())

    def _on_project_selected(self, name: str):
        self._current_project = name
        self.header_lbl.setText(name if name else "All Projects")
        self._refresh_board()

    def _on_project_added(self, name: str):
        self.storage.add_project(name)

    def _on_add_task(self, status: str):
        project = self._current_project or self.storage.get_projects()[0]
        task = Task(title="New Task", project=project, status=status)
        self._open_task_dialog(task, is_new=True)

    def _open_task_dialog(self, task: Task, is_new: bool = False):
        old_status = task.status if not is_new else None
        dlg = TaskDialog(task, self.storage.get_projects(), parent=self)
        dlg.task_saved.connect(lambda t: self._on_task_saved(t, old_status))
        dlg.task_deleted.connect(self._on_task_deleted)
        dlg.exec()

    def _on_task_saved(self, task: Task, old_status: str | None):
        self.storage.save_task(task)
        if self._current_project and task.project != self._current_project:
            self._refresh_board()
            return
        self.board.apply_task_update(task, old_status)
        n = len(self._visible_tasks())
        self.task_count_lbl.setText(f"{n} task{'s' if n != 1 else ''}")

    def _on_task_status_changed(self, task_id: str, new_status: str):
        tasks = self.storage.get_tasks()
        task = next((t for t in tasks if t.id == task_id), None)
        if task is None or task.status == new_status:
            return
        old_status = task.status
        task.status = new_status
        self.storage.save_task(task)
        self.board.apply_task_update(task, old_status)

    def _on_project_renamed(self, old_name: str, new_name: str):
        self.storage.remove_project(old_name)
        self.storage.add_project(new_name)
        # Retag all tasks that belonged to the old project
        for task in self.storage.get_tasks():
            if task.project == old_name:
                task.project = new_name
                self.storage.save_task(task)
        if self._current_project == old_name:
            self._current_project = new_name
            self.header_lbl.setText(new_name)
        self._refresh_board()

    def _on_project_delete_requested(self, name: str):
        active_tasks = [
            t for t in self.storage.get_tasks()
            if t.project == name and t.status in ("open", "in_progress")
        ]
        if active_tasks:
            n = len(active_tasks)
            reply = QMessageBox.warning(
                self, "Delete Project",
                f'"{name}" still has {n} open task{"s" if n != 1 else ""}.\n\n'
                f'Are you sure you want to delete the project and all its tasks?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            )
            if reply != QMessageBox.StandardButton.Yes:
                return
        # Delete all tasks in the project, then remove it
        for task in self.storage.get_tasks():
            if task.project == name:
                self.storage.delete_task(task.id)
        self.storage.remove_project(name)
        self.sidebar.remove_project(name)
        if self._current_project == name:
            self._current_project = ""
            self.header_lbl.setText("All Projects")
        self._refresh_board()

    def _on_task_deleted(self, task_id: str):
        self.storage.delete_task(task_id)
        self._refresh_board()
