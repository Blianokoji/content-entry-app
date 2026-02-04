from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QStackedWidget, QTextEdit, QLabel,
    QScrollArea, QFrame, QSizePolicy
)
from PyQt6.QtCore import QSize
from animations import SmoothStackedWidget
from components import CardWidget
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

        # Scroll Area
        self.projects_scroll = QScrollArea()
        self.projects_scroll.setWidgetResizable(True)
        self.projects_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.projects_scroll.setObjectName("TransparentScrollArea")

        self.projects_container = QWidget()
        self.projects_container.setObjectName("ItemsContainer")
        self.projects_layout = QVBoxLayout(self.projects_container)
        self.projects_layout.setContentsMargins(0, 0, 0, 0)
        self.projects_layout.setSpacing(10)
        self.projects_layout.addStretch()

        self.projects_scroll.setWidget(self.projects_container)
        layout.addWidget(self.projects_scroll)
        
        page.setLayout(layout)
        return page
    
    def clear_layout(self, layout):
        while layout.count() > 1:
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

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

                cur.execute(query, params)
                rows = cur.fetchall()

        self.clear_layout(self.projects_layout)
        stretch = self.projects_layout.takeAt(self.projects_layout.count() - 1)
        
        for project_id, name in rows:
            # Using CardWidget for projects too for consistency
            card = CardWidget(name, "Project Folder", "PROJECT")
            card.clicked.connect(lambda i=project_id, n=name: self.open_project(i, n))
            self.projects_layout.addWidget(card)
            
        self.projects_layout.addItem(stretch)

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

        # Scroll Area for Entries
        self.entries_scroll = QScrollArea()
        self.entries_scroll.setWidgetResizable(True)
        self.entries_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.entries_scroll.setObjectName("TransparentScrollArea")

        self.entries_container = QWidget()
        self.entries_container.setObjectName("ItemsContainer")
        self.entries_layout = QVBoxLayout(self.entries_container)
        self.entries_layout.setContentsMargins(0, 0, 0, 0)
        self.entries_layout.setSpacing(10)
        self.entries_layout.addStretch()

        self.entries_scroll.setWidget(self.entries_container)

        self.add_entry_btn = QPushButton("Add Entry")
        self.add_entry_btn.setObjectName("PrimaryButton")
        self.add_entry_btn.clicked.connect(self.add_project_entry)

        self.back_btn = QPushButton("Back")
        self.back_btn = QPushButton("Back")
        self.back_btn.clicked.connect(self.show_projects_page)

        layout.addWidget(self.project_title)
        layout.addWidget(self.entries_scroll)
        layout.addWidget(self.add_entry_btn)
        layout.addWidget(self.back_btn)

        page.setLayout(layout)
        return page

    def open_project(self, project_id, name):
        self.current_project_id = project_id
        self.project_title.setText(name)
        self.load_project_entries()
        self.stack.setCurrentWidget(self.project_view_page)

    def load_project_entries(self):
        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    SELECT id, title, timestamp, content
                    FROM project_entries
                    WHERE project_id = ?
                    ORDER BY timestamp DESC
                """, (self.current_project_id,))
                rows = cur.fetchall()

                rows = cur.fetchall()

        self.clear_layout(self.entries_layout)
        stretch = self.entries_layout.takeAt(self.entries_layout.count() - 1)

        for entry_id, title, ts, content in rows:
            # Preview
            preview = ""
            if content:
                 # Clean lines
                 clean_content = content.replace("\n", "<br>")
                 preview = (clean_content[:200] + '...') if len(clean_content) > 200 else clean_content

            card = CardWidget(title if title else "(No Title)", preview, ts)
            card.clicked.connect(lambda i=entry_id: self.open_project_entry(i))
            
            self.entries_layout.addWidget(card)
        self.entries_layout.addItem(stretch)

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
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.show_project_view_page)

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
        back_btn = QPushButton("Back")
        back_btn.clicked.connect(self.show_project_view_page)

        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addWidget(back_btn)

        layout.addWidget(self.entry_timestamp_label)
        layout.addWidget(self.entry_title_input)
        layout.addWidget(self.entry_content_input)
        layout.addLayout(btn_layout)

        page.setLayout(layout)
        return page

    def open_project_entry(self, entry_id):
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

    #NAVIGATION HELPERS
    
    def show_projects_page(self):
        self.stack.setCurrentWidget(self.projects_page)

    def show_project_view_page(self):
        self.stack.setCurrentWidget(self.project_view_page)
    
    def back_to_project_view(self):
        self.load_project_entries()
        self.stack.setCurrentWidget(self.project_view_page)

    def back_to_projects(self):
        self.stack.setCurrentWidget(self.projects_page)
        self.load_projects()
