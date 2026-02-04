
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QHBoxLayout, QSizePolicy
from PyQt6.QtCore import Qt, pyqtSignal

class CardWidget(QWidget):
    """
    A unified card widget for displaying a Title, a Content Preview, and metadata (Badge/Timestamp).
    """
    clicked = pyqtSignal()

    def __init__(self, title, preview_text, badge_text=None, parent=None):
        super().__init__(parent)
        self.setObjectName("CardWidget")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Sizing policy - expand horizontally, fixed/minimum vertically
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(5)

        # Header Row (Title + Badge)
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)

        self.title_label = QLabel(title)
        self.title_label.setObjectName("CardTitle")
        self.title_label.setWordWrap(True)
        header_layout.addWidget(self.title_label, stretch=1)

        if badge_text:
            self.badge_label = QLabel(badge_text)
            self.badge_label.setObjectName("CardBadge")
            header_layout.addWidget(self.badge_label)

        layout.addLayout(header_layout)

        # Preview Text
        if preview_text:
            self.preview_label = QLabel(preview_text)
            self.preview_label.setObjectName("CardPreview")
            self.preview_label.setWordWrap(True)
            # Allow HTML/Rich text
            self.preview_label.setTextFormat(Qt.TextFormat.RichText)
            layout.addWidget(self.preview_label)

        # Adjust size based on content
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)
