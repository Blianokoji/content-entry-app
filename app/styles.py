
class QSS:
    MAIN_STYLE = """
    /* Main Window & Background */
    QMainWindow {
        background-color: #1e1e2e;
    }
    
    QWidget {
        font-family: "Segoe UI Variable Display", "Segoe UI", sans-serif;
        font-size: 14px;
        color: #cdd6f4;
    }

    /* Scrollbars */
    QScrollBar:vertical {
        border: none;
        background: rgba(0, 0, 0, 0);
        width: 8px;
        margin: 0px;
    }
    QScrollBar::handle:vertical {
        background: rgba(255, 255, 255, 0.1);
        min-height: 30px;
        border-radius: 4px;
    }
    QScrollBar::handle:vertical:hover {
        background: rgba(255, 255, 255, 0.2);
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }

    /* Generic Input Fields */
    QLineEdit, QTextEdit, QPlainTextEdit {
        background-color: rgba(30, 30, 46, 0.7); /* Slightly darker/opaque for readability */
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 8px;
        color: #cdd6f4;
        selection-background-color: #89b4fa;
        selection-color: #1e1e2e;
    }
    QLineEdit:focus, QTextEdit:focus {
        border: 1px solid #89b4fa;
        background-color: rgba(30, 30, 46, 0.9);
    }

    /* Buttons */
    QPushButton {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 8px;
        padding: 6px 12px;
        color: #cdd6f4;
        font-weight: 600;
    }
    QPushButton:hover {
        background-color: rgba(255, 255, 255, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    QPushButton:pressed {
        background-color: rgba(137, 180, 250, 0.3); /* Accent color tint */
        border: 1px solid #89b4fa;
    }
    
    /* Primary Action Buttons (e.g., Save) */
    QPushButton#PrimaryButton {
        background-color: rgba(137, 180, 250, 0.2);
        color: #89b4fa;
        border: 1px solid rgba(137, 180, 250, 0.5);
    }
    QPushButton#PrimaryButton:hover {
        background-color: rgba(137, 180, 250, 0.3);
    }
    
    /* Delete/Destructive Buttons */
    QPushButton#DeleteButton {
        background-color: rgba(243, 139, 168, 0.1);
        color: #f38ba8;
        border: 1px solid rgba(243, 139, 168, 0.3);
    }
    QPushButton#DeleteButton:hover {
        background-color: rgba(243, 139, 168, 0.2);
    }

    /* Lists */
    QListWidget {
        background-color: transparent;
        border: none;
        outline: none;
    }
    QListWidget::item {
        background-color: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        margin: 4px;
        padding: 8px;
        color: #cdd6f4;
    }
    QListWidget::item:hover {
        background-color: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    QListWidget::item:selected {
        background-color: rgba(137, 180, 250, 0.15);
        border: 1px solid rgba(137, 180, 250, 0.4);
    }

    /* Card Widget */
    QWidget#CardWidget {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 12px;
    }
    QWidget#CardWidget:hover {
        background-color: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(137, 180, 250, 0.3);
    }
    
    QLabel#CardTitle {
        font-size: 16px;
        font-weight: bold;
        color: #ffffff;
    }
    
    QLabel#CardPreview {
        font-size: 13px;
        color: #a6adc8;
    }

    QLabel#CardBadge {
        font-size: 12px;
        font-weight: bold;
        color: #1e1e2e;
        background-color: #89b4fa;
        border-radius: 4px;
        padding: 2px 6px;
    }

    /* Sidebar */
    QFrame#Sidebar {
        background-color: rgba(24, 24, 37, 0.8); /* Slightly darker sidebar */
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    
    QPushButton#SidebarButton {
        text-align: left;
        padding-left: 20px;
        border-radius: 0px; /* Full width feel or slight curve if preferred */
        border: none;
        background-color: transparent;
        margin: 2px 10px;
        border-radius: 8px;
        font-size: 15px;
    }
    QPushButton#SidebarButton:hover {
        background-color: rgba(255, 255, 255, 0.05);
    }
    QPushButton#SidebarButton:checked {
        background-color: rgba(137, 180, 250, 0.1);
        color: #89b4fa;
        border-right: 3px solid #89b4fa; /* Active indicator */
    }

    /* Labels */
    QLabel {
        color: #cdd6f4;
    }
    QLabel#PageTitle {
        font-size: 24px;
        font-weight: bold;
        color: #ffffff;
        margin-bottom: 20px;
    }
    QLabel#SectionHeader {
        font-size: 16px;
        font-weight: 600;
        color: #bac2de;
        margin-top: 10px;
    }
    
    /* CheckBox */
    QCheckBox {
        spacing: 8px;
    }
    QCheckBox::indicator {
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 1px solid rgba(255, 255, 255, 0.3);
        background: transparent;
    }
    QCheckBox::indicator:checked {
        background: #89b4fa;
        border: 1px solid #89b4fa;
    }

    """
