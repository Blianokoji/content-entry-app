from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QStackedWidget, QTextEdit, QLineEdit, QLabel, QCheckBox, 
    QScrollArea, QFrame
)
from PyQt6.QtCore import QSize, Qt
from animations import SmoothStackedWidget
from components import CardWidget
from datetime import datetime
from contextlib import closing
import json

from database import get_db_connection


class MiscTab(QWidget):
    def __init__(self):
        super().__init__()
        self.current_item_id = None
        self.current_item_type = None  #note or list
        self.setup_ui()
        self.load_items()

    #UI

    def setup_ui(self):
        main_layout = QVBoxLayout()

        # Top bar
        top_bar = QHBoxLayout()

        self.add_note_btn = QPushButton("Add Note")
        self.add_note_btn.clicked.connect(self.show_add_note)

        self.add_list_btn = QPushButton("Add List")
        self.add_list_btn.clicked.connect(self.show_add_list)

        top_bar.addWidget(self.add_note_btn)
        top_bar.addWidget(self.add_list_btn)
        main_layout.addLayout(top_bar)

        # Stack
        # Stack
        self.stack = SmoothStackedWidget()

        self.list_page = self.create_items_page()
        self.add_note_page = self.create_add_note_page()
        self.add_list_page = self.create_add_list_page()
        self.view_page = self.create_view_page()

        self.stack.addWidget(self.list_page)
        self.stack.addWidget(self.add_note_page)
        self.stack.addWidget(self.add_list_page)
        self.stack.addWidget(self.view_page)

        main_layout.addWidget(self.stack)
        self.setLayout(main_layout)

    #MAIN LIST

    def create_items_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        # Scroll Area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll_area.setObjectName("TransparentScrollArea") # Add to styles if needed specific styling

        # Container for list items
        self.items_container = QWidget()
        self.items_container.setObjectName("ItemsContainer")
        self.items_layout = QVBoxLayout(self.items_container)
        self.items_layout.setContentsMargins(0, 0, 0, 0)
        self.items_layout.setSpacing(10)
        self.items_layout.addStretch() # Push items up

        self.scroll_area.setWidget(self.items_container)

        layout.addWidget(self.scroll_area)
        page.setLayout(layout)
        return page

    def clear_items(self):
        # Remove all widgets from layout (except the spacer/stretch)
        while self.items_layout.count() > 1: # Keep the stretch at the end
            item = self.items_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()


    def load_items(self):
        self.clear_items()
        
        # Temporarily remove stretch to add items in order
        stretch_item = self.items_layout.takeAt(self.items_layout.count() - 1)

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                # Updated query to fetch content/items snippet
                cur.execute("""
                    SELECT id, title, created_at, 'note', content
                    FROM notes
                    UNION ALL
                    SELECT id, title, created_at, 'list', items
                    FROM list
                    ORDER BY created_at DESC
                """)
                rows = cur.fetchall()

        for item_id, title, ts, item_type, content_raw in rows:
            preview = ""
            badge = item_type.upper()
            
            if item_type == "note":
                # First 300 chars for preview, retain newlines via HTML
                if content_raw:
                    clean_content = content_raw.replace("\n", "<br>")
                    preview = (clean_content[:300] + '...') if len(clean_content) > 300 else clean_content
            else:
                # parse json list
                try:
                    items = json.loads(content_raw)
                    # Use HTML list
                    preview = "<ul>" + "".join([f"<li>{i}</li>" for i in items]) + "</ul>"
                except:
                    preview = "Invalid List Data"

            # Create Card
            card = CardWidget(title if title else "(No Title)", preview, badge)
            # Connect Click
            card.clicked.connect(lambda i=item_id, t=item_type: self.open_item(i, t))
            
            self.items_layout.addWidget(card)
        
        # Put stretch back
        self.items_layout.addItem(stretch_item)

        self.stack.setCurrentWidget(self.list_page)

    #ADD NOTE

    def create_add_note_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.note_title = QLineEdit()
        self.note_title.setPlaceholderText("Note title")

        self.note_content = QTextEdit()
        self.note_content.setPlaceholderText("Note content")

        self.note_temp = QCheckBox("Temporary (auto delete in 1 day)")

        save_btn = QPushButton("Save Note")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self.save_note)

        cancel_btn = QPushButton("Cancel")
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.show_list_page)

        layout.addWidget(self.note_title)
        layout.addWidget(self.note_content)
        layout.addWidget(self.note_temp)
        layout.addWidget(save_btn)
        layout.addWidget(cancel_btn)

        page.setLayout(layout)
        return page

    def show_add_note(self):
        self.note_title.clear()
        self.note_content.clear()
        self.note_temp.setChecked(False)
        self.stack.setCurrentWidget(self.add_note_page)

    def save_note(self):
        title = self.note_title.text().strip()
        content = self.note_content.toPlainText().strip()
        is_temp = 1 if self.note_temp.isChecked() else 0

        if not title or not content:
            return

        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    INSERT INTO notes (title, content, is_temp, created_at)
                    VALUES (?, ?, ?, ?)
                """, (title, content, is_temp, ts))
                conn.commit()

        self.load_items()

    #ADD LIST

    def create_add_list_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.list_title = QLineEdit()
        self.list_title.setPlaceholderText("List title")

        self.list_items_input = QTextEdit()
        self.list_items_input.setPlaceholderText(
            "Enter one item per line"
        )

        self.list_temp = QCheckBox("Temporary (auto delete in 1 day)")

        save_btn = QPushButton("Save List")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self.save_list)

        cancel_btn = QPushButton("Cancel")
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.show_list_page)

        layout.addWidget(self.list_title)
        layout.addWidget(self.list_items_input)
        layout.addWidget(self.list_temp)
        layout.addWidget(save_btn)
        layout.addWidget(cancel_btn)

        page.setLayout(layout)
        return page

    def show_add_list(self):
        self.list_title.clear()
        self.list_items_input.clear()
        self.list_temp.setChecked(False)
        self.stack.setCurrentWidget(self.add_list_page)

    def save_list(self):
        title = self.list_title.text().strip()
        raw_items = self.list_items_input.toPlainText().strip()
        is_temp = 1 if self.list_temp.isChecked() else 0

        if not title or not raw_items:
            return

        items = [i.strip() for i in raw_items.splitlines() if i.strip()]
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                cur.execute("""
                    INSERT INTO list (title, items, is_temp, created_at)
                    VALUES (?, ?, ?, ?)
                """, (title, json.dumps(items), is_temp, ts))
                conn.commit()

        self.load_items()

    # VIEW / EDIT

    def create_view_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.view_title = QLineEdit()
        self.view_content = QTextEdit()

        save_btn = QPushButton("Save Changes")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self.update_item)

        delete_btn = QPushButton("Delete")
        delete_btn.setObjectName("DeleteButton")
        delete_btn.clicked.connect(self.delete_item)

        back_btn = QPushButton("Back")
        back_btn = QPushButton("Back")
        back_btn.clicked.connect(self.show_list_page)

        layout.addWidget(self.view_title)
        layout.addWidget(self.view_content)
        layout.addWidget(save_btn)
        layout.addWidget(delete_btn)
        layout.addWidget(back_btn)

        page.setLayout(layout)
        return page

    def open_item(self, item_id, item_type):
        self.current_item_id = item_id
        self.current_item_type = item_type

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                if self.current_item_type == "note":
                    cur.execute(
                        "SELECT title, content FROM notes WHERE id = ?",
                        (self.current_item_id,)
                    )
                    title, content = cur.fetchone()
                else:
                    cur.execute(
                        "SELECT title, items FROM list WHERE id = ?",
                        (self.current_item_id,)
                    )
                    title, items = cur.fetchone()
                    content = "\n".join(json.loads(items))

        self.view_title.setText(title)
        self.view_content.setText(content)
        self.stack.setCurrentWidget(self.view_page)

    def update_item(self):
        title = self.view_title.text().strip()
        content = self.view_content.toPlainText().strip()

        if not title or not content:
            return

        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                if self.current_item_type == "note":
                    cur.execute("""
                        UPDATE notes
                        SET title = ?, content = ?
                        WHERE id = ?
                    """, (title, content, self.current_item_id))
                else:
                    items = json.dumps(
                        [i.strip() for i in content.splitlines() if i.strip()]
                    )
                    cur.execute("""
                        UPDATE list
                        SET title = ?, items = ?
                        WHERE id = ?
                    """, (title, items, self.current_item_id))
                conn.commit()

        self.load_items()

    def delete_item(self):
        with closing(get_db_connection()) as conn:
            with closing(conn.cursor()) as cur:
                table = "notes" if self.current_item_type == "note" else "list"
                cur.execute(
                    f"DELETE FROM {table} WHERE id = ?",
                    (self.current_item_id,)
                )
                conn.commit()

        self.load_items()

    def show_list_page(self):
        self.stack.setCurrentWidget(self.list_page)
