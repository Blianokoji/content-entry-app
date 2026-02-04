
import sys
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QListWidgetItem, QPushButton, QFrame, QSizePolicy, QTabWidget

from database import init_db
from diary import DiaryTab
from projects import ProjectsTab
from misc import MiscTab
from styles import QSS
from animations import SmoothStackedWidget

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Content Entries App")
        self.resize(1000, 700)
        
        # Apply Global Styles
        self.setStyleSheet(QSS.MAIN_STYLE)

        # Main Layout Container
        container = QWidget()
        self.setCentralWidget(container)
        main_layout = QHBoxLayout(container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        sidebar_layout.setSpacing(10)

        # Sidebar Buttons
        self.btn_diary = self.create_sidebar_btn("Diary", "diary")
        self.btn_projects = self.create_sidebar_btn("Projects", "projects")
        self.btn_misc = self.create_sidebar_btn("Misc", "misc")
        
        sidebar_layout.addWidget(self.btn_diary)
        sidebar_layout.addWidget(self.btn_projects)
        sidebar_layout.addWidget(self.btn_misc)
        sidebar_layout.addStretch()

        # Content Area
        self.content_area = SmoothStackedWidget()
        
        # Add Pages
        self.diary_tab = DiaryTab()
        self.projects_tab = ProjectsTab()
        self.misc_tab = MiscTab()
        
        self.content_area.addWidget(self.diary_tab)
        self.content_area.addWidget(self.projects_tab)
        self.content_area.addWidget(self.misc_tab)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_area)

        # Connect Sidebar
        self.btn_diary.clicked.connect(lambda: self.switch_page(0, self.btn_diary))
        self.btn_projects.clicked.connect(lambda: self.switch_page(1, self.btn_projects))
        self.btn_misc.clicked.connect(lambda: self.switch_page(2, self.btn_misc))

        # Defaults
        self.btn_diary.click()

    def create_sidebar_btn(self, text, icon_name):
        btn = QPushButton(text)
        btn.setObjectName("SidebarButton")
        btn.setCheckable(True)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(45)
        return btn

    def switch_page(self, index, button):
        self.content_area.setCurrentIndex(index)
        
        # Reset all buttons
        for btn in [self.btn_diary, self.btn_projects, self.btn_misc]:
            btn.setChecked(False)
        
        button.setChecked(True)

def main():
    init_db()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()