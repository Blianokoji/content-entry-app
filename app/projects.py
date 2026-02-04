from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QListWidget, QListWidgetItem,
    QStackedWidget, QTextEdit, QLabel
)
from animations import SmoothStackedWidget
from datetime import datetime
from contextlib import closing
from database import get_db_connection


class ProjectsTab(QWidget):
    def __init__(self):
        super().__init__()
        self.current_project_id = None
        self.current_entry_id = None
        self.setup_ui()
        self.load_projects()

    #UI

    def setup_ui(self):
        main_layout = QVBoxLayout()

        # Top bar
        top_bar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search projects...")
        self.search_input.textChanged.connect(self.search_projects)
        self.new_project_input = QLineEdit()
        self.new_project_input.setPlaceholderText("New project name")
        self.new_project_btn = QPushButton("New Project")
        self.new_project_btn.setObjectName("PrimaryButton")
        self.new_project_btn.clicked.connect(self.create_project)

        top_bar.addWidget(self.search_input)
        top_bar.addWidget(self.new_project_input)
        top_bar.addWidget(self.new_project_btn)
        main_layout.addLayout(top_bar)

        # Stack
        # Stack
        self.stack = SmoothStackedWidget()

        self.projects_page = self.create_projects_page()
        self.project_view_page = self.create_project_view_page()
        self.add_entry_page = self.create_add_entry_page()
        self.entry_view_page = self.create_entry_view_page()
        self.stack.addWidget(self.projects_page)
        self.stack.addWidget(self.project_view_page)
        self.stack.addWidget(self.add_entry_page)
        self.stack.addWidget(self.entry_view_page)

        main_layout.addWidget(self.stack)
        self.setLayout(main_layout)

    # ---------------- PROJECT LIST PAGE ----------------

    def create_projects_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.projects_list = QListWidget()
        self.projects_list.itemClicked.connect(self.open_project)

        layout.addWidget(self.projects_list)
        page.setLayout(layout)
        return page

    def load_projects(self, keyword=None):
        query = "SELECT id, name FROM projects"
        params = ()

        if keyword:
            query += " WHERE name LIKE ?"
            params = (f"%{keyword}%",)

        query += " ORDER BY name"

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute(query, params)
                rows = cur.fetchall()

        self.projects_list.clear()
        for project_id, name in rows:
            item = QListWidgetItem(name)
            item.setData(256, project_id)
            self.projects_list.addItem(item)

    def search_projects(self, text):
        self.load_projects(keyword=text)

    def create_project(self):
        name = self.new_project_input.text().strip()
        if not name:
            return

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute(
                    "INSERT OR IGNORE INTO projects (name) VALUES (?)",
                    (name,)
                )
                conn.commit()
        self.new_project_input.clear()
        self.load_projects()

    #PROJECT VIEW PAGE

    def create_project_view_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.project_title = QLabel()
        self.project_title.setObjectName("PageTitle")

        self.entries_list = QListWidget()
        self.entries_list.itemClicked.connect(self.open_project_entry)

        self.add_entry_btn = QPushButton("Add Entry")
        self.add_entry_btn.setObjectName("PrimaryButton")
        self.add_entry_btn.clicked.connect(self.add_project_entry)

        self.back_btn = QPushButton("Back")
        self.back_btn.clicked.connect(self.back_to_projects)

        layout.addWidget(self.project_title)
        layout.addWidget(self.entries_list)
        layout.addWidget(self.add_entry_btn)
        layout.addWidget(self.back_btn)

        page.setLayout(layout)
        return page

    def open_project(self, item):
        self.current_project_id = item.data(256)
        self.project_title.setText(item.text())
        self.load_project_entries()
        self.stack.setCurrentWidget(self.project_view_page)

    def load_project_entries(self):
        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    SELECT id, title, timestamp
                    FROM project_entries
                    WHERE project_id = ?
                    ORDER BY timestamp DESC
                """, (self.current_project_id,))
                rows = cur.fetchall()

        self.entries_list.clear()
        for entry_id, title, ts in rows:
            item = QListWidgetItem(f"{ts} | {title}")
            item.setData(256, entry_id)
            self.entries_list.addItem(item)

    #ADD ENTRY PAGE

    def create_add_entry_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.new_entry_title = QLineEdit()
        self.new_entry_title.setPlaceholderText("Entry title (required)")

        self.new_entry_content = QTextEdit()
        self.new_entry_content.setPlaceholderText("Entry content")

        save_btn = QPushButton("Save Entry")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self.save_project_entry)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.back_to_project_view)

        layout.addWidget(self.new_entry_title)
        layout.addWidget(self.new_entry_content)
        layout.addWidget(save_btn)
        layout.addWidget(cancel_btn)

        page.setLayout(layout)
        return page

    def add_project_entry(self):
        self.new_entry_title.clear()
        self.new_entry_content.clear()
        self.stack.setCurrentWidget(self.add_entry_page)

    def save_project_entry(self):
        title = self.new_entry_title.text().strip()
        content = self.new_entry_content.toPlainText().strip()

        if not title:
            return

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    INSERT INTO project_entries (project_id, title, content, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (self.current_project_id, title, content, timestamp))
                conn.commit()

        self.back_to_project_view()

    #ENTRY VIEW / EDIT PAGE

    def create_entry_view_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.entry_timestamp_label = QLabel()
        self.entry_timestamp_label.setObjectName("SectionHeader")

        self.entry_title_input = QLineEdit()
        self.entry_content_input = QTextEdit()

        btn_layout = QHBoxLayout()

        save_btn = QPushButton("Save Changes")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self.update_project_entry)

        delete_btn = QPushButton("Delete Entry")
        delete_btn.setObjectName("DeleteButton")
        delete_btn.clicked.connect(self.delete_project_entry)

        back_btn = QPushButton("Back")
        back_btn.clicked.connect(self.back_to_project_view)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(back_btn)

        layout.addWidget(self.entry_timestamp_label)
        layout.addWidget(self.entry_title_input)
        layout.addWidget(self.entry_content_input)
        layout.addLayout(btn_layout)

        page.setLayout(layout)
        return page

    def open_project_entry(self, item):
        entry_id = item.data(256)
        if not entry_id:
            return

        self.current_entry_id = entry_id

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    SELECT title, content, timestamp
                    FROM project_entries
                    WHERE id = ?
                """, (entry_id,))
                row = cur.fetchone()

        if row:
            title, content, ts = row
            self.entry_timestamp_label.setText(ts)
            self.entry_title_input.setText(title)
            self.entry_content_input.setText(content)
            self.stack.setCurrentWidget(self.entry_view_page)

    def update_project_entry(self):
        title = self.entry_title_input.text().strip()
        content = self.entry_content_input.toPlainText().strip()

        if not title:
            return

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    UPDATE project_entries
                    SET title = ?, content = ?
                    WHERE id = ?
                """, (title, content, self.current_entry_id))
                conn.commit()

        self.back_to_project_view()

    def delete_project_entry(self):
        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute(
                    "DELETE FROM project_entries WHERE id = ?",
                    (self.current_entry_id,)
                )
                conn.commit()

        self.back_to_project_view()

    #NAVIGATION HELPERS

    def back_to_project_view(self):
        self.load_project_entries()
        self.stack.setCurrentWidget(self.project_view_page)

    def back_to_projects(self):
        self.stack.setCurrentWidget(self.projects_page)
        self.load_projects()
