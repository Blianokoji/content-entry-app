import sys
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QTabWidget, QWidget
from database import init_db
from diary import DiaryTab
from projects import ProjectsTab
from misc import MiscTab
class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Content Entries App")
        self.resize(800, 600)

        tabs = QTabWidget()
        tabs.addTab(DiaryTab(), "Diary")
        tabs.addTab(ProjectsTab(), "Projects")
        tabs.addTab(MiscTab(), "Misc")

        self.setCentralWidget(tabs)
def main():
    init_db()
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()