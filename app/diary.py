from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTextEdit, QPushButton, QMessageBox, QLabel, QLineEdit, QHBoxLayout, QListWidget, QListWidgetItem,
    QStackedWidget)
from datetime import datetime
from database import get_db_connection
from contextlib import closing

class DiaryTab(QWidget):
    '''
    This is the diary tab ui which has a setup ui method,
    save entry method and a load latest entries method mainly.
    '''
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_latest_entries()
        self.current_entry_id = None
    def setup_ui(self):
        main_layout = QVBoxLayout()

        # Top bar
        top_bar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by title...")
        self.search_input.textChanged.connect(self.search_entries)

        self.add_entry_btn = QPushButton("Add Entry")
        self.add_entry_btn.clicked.connect(self.show_add_page)

        self.view_entries_btn = QPushButton("View Entries")
        self.view_entries_btn.clicked.connect(self.show_list_page)

        top_bar.addWidget(self.search_input)
        top_bar.addWidget(self.add_entry_btn)
        top_bar.addWidget(self.view_entries_btn)

        main_layout.addLayout(top_bar)

        # Stacked pages
        self.stack = QStackedWidget()

        self.list_page = self.create_list_page()
        self.add_page = self.create_add_page()

        self.view_page = self.create_view_page()

        self.stack.addWidget(self.list_page)
        self.stack.addWidget(self.add_page)
        self.stack.addWidget(self.view_page)


        main_layout.addWidget(self.stack)
        self.setLayout(main_layout)


    def create_list_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.entries_list = QListWidget()
        self.entries_list.itemClicked.connect(self.open_entry)

        layout.addWidget(self.entries_list)
        page.setLayout(layout)
        return page
    
    def create_add_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        today = datetime.now().strftime("%A, %d %B %Y")
        layout.addWidget(QLabel(today))

        #Title input
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Title (optional)")

        #Content 
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText("Write your diary entry...")

        save_btn = QPushButton("Save Entry")
        save_btn.clicked.connect(self.save_entry)

        layout.addWidget(self.title_input)
        layout.addWidget(self.content_input)
        layout.addWidget(save_btn)

        page.setLayout(layout)
        return page
    
    def load_latest_entries(self, keyword=None):
        with closing(get_db_connection()) as conn:
            with conn:

                cur = conn.cursor()

            if keyword:
                cur.execute("""
                    SELECT id, title, date, time
                    FROM diary
                    WHERE title LIKE ?
                    ORDER BY date DESC, time DESC
                """, (f"%{keyword}%",))
            else:
                cur.execute("""
                    SELECT id, title, date, time
                    FROM diary
                    ORDER BY date DESC, time DESC
                """)

            rows = cur.fetchall()

        self.entries_list.clear()

        current_date = None
        for entry_id, title, date, time in rows:
            if date != current_date:
                header = QListWidgetItem(date)
                header.setFlags(header.flags() & ~header.flags())
                self.entries_list.addItem(header)
                current_date = date

            item = QListWidgetItem(f"  {time} | {title if title else '(No Title)'}")
            item.setData(256, entry_id)
            self.entries_list.addItem(item)

    def save_entry(self):
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()
        date = datetime.now().strftime("%Y-%m-%d")
        time = datetime.now().strftime("%H:%M:%S")

        if not content:
            return

        with closing(get_db_connection()) as conn:
            with conn:

        
                cur = conn.cursor()

                cur.execute("""
                    INSERT INTO diary (title, content, date, time)
                    VALUES (?, ?, ?, ?)
                """, (title, content, date, time))

        QMessageBox.information(self, "Success", "Diary entry saved successfully!")
        self.title_input.clear()
        self.content_input.clear()
        self.show_list_page()

    def show_add_page(self):
        self.stack.setCurrentWidget(self.add_page)

    def show_list_page(self):
        self.stack.setCurrentWidget(self.list_page)
        self.load_latest_entries()

    def search_entries(self, text):
        self.load_latest_entries(keyword=text)

    def open_entry(self, item):
        entry_id = item.data(256)
        if not entry_id:
            return

        self.current_entry_id = entry_id
        with closing(get_db_connection()) as conn:
            with conn:

        
                cur = conn.cursor()

                cur.execute("""
                    SELECT title, content, date, time
                    FROM diary
                    WHERE id = ?
                """, (entry_id,))

                row = cur.fetchone()
        if row:
            title, content, date, time = row
            self.view_date_label.setText(f"{date} {time}")
            self.view_title_input.setText(title if title else "")
            self.view_content_input.setText(content)

            self.stack.setCurrentWidget(self.view_page)

        
    def create_view_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.view_date_label = QLabel()
        self.view_date_label.setStyleSheet("font-weight: bold;")

        self.view_title_input = QLineEdit()
        self.view_content_input = QTextEdit()

        btn_layout = QHBoxLayout()

        self.edit_btn = QPushButton("Save Changes")
        self.edit_btn.clicked.connect(self.update_entry)

        self.delete_btn = QPushButton("Delete Entry")
        self.delete_btn.clicked.connect(self.delete_entry)

        self.back_btn = QPushButton("Back")
        self.back_btn.clicked.connect(self.show_list_page)

        btn_layout.addWidget(self.edit_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.back_btn)

        layout.addWidget(self.view_date_label)
        layout.addWidget(self.view_title_input)
        layout.addWidget(self.view_content_input)
        layout.addLayout(btn_layout)

        page.setLayout(layout)
        return page
    def update_entry(self):
        title = self.view_title_input.text().strip()
        content = self.view_content_input.toPlainText().strip()

        if not content:
            return

        with closing(get_db_connection()) as conn:
            with conn:
                cur = conn.cursor()

                cur.execute("""
                    UPDATE diary
                    SET title = ?, content = ?
                    WHERE id = ?
                """, (title, content, self.current_entry_id))



        self.show_list_page()
    def delete_entry(self):
        with closing(get_db_connection()) as conn:
            with conn:
                cur = conn.cursor()

                cur.execute("""
                    DELETE FROM diary
                    WHERE id = ?
                """, (self.current_entry_id,))

        self.show_list_page()
