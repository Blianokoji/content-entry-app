from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QTextEdit, QPushButton, QMessageBox, QLabel, QLineEdit, QHBoxLayout)
from datetime import datetime
from database import get_db_connection
from contextlib import closing
class DiaryTab(QWidget):
    '''
    This is the diary tab ui which has a setup ui method,
    save entry method.
    '''
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()


        #todays date
        today = datetime.now().strftime("%A, %d %B %Y")
        self.date_label = QLabel(today)
        self.date_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(self.date_label)


        #Title input
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Entry Title")
        layout.addWidget(self.title_input)


        #Content 
        self.content_input = QTextEdit()
        self.content_input.setPlaceholderText("Write your diary entry here...")
        layout.addWidget(self.content_input)


        #Buttons
        btn_layout = QHBoxLayout()

        self.save_button = QPushButton("Save Entry")
        self.save_button.clicked.connect(self.save_entry)
        btn_layout.addWidget(self.save_button)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def save_entry(self):
        title = self.title_input.text().strip()
        content = self.content_input.toPlainText().strip()
        date = datetime.now().strftime("%Y-%m-%d")
        time = datetime.now().strftime("%H:%M:%S")

        if not title or not content:
            QMessageBox.warning(self, "Input Error", "Title and Content cannot be empty.")
            return

        with closing(get_db_connection()) as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO diary (title, content, date, time) VALUES (?, ?, ?, ?)",
                           (title, content, date, time))
            conn.commit()

        QMessageBox.information(self, "Success", "Diary entry saved successfully!")
        self.title_input.clear()
        self.content_input.clear()
