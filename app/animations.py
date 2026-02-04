
from PyQt6.QtWidgets import QStackedWidget, QWidget, QGraphicsOpacityEffect
from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, Qt, QPoint

class SmoothStackedWidget(QStackedWidget):
    """
    A QStackedWidget with fade and slide animations.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.fade_animation_duration = 300
        self.slide_animation_duration = 300
        self.easing_curve = QEasingCurve.Type.OutCubic

    def setCurrentWidget(self, widget: QWidget):
        current_idx = self.currentIndex()
        next_idx = self.indexOf(widget)
        
        if current_idx == next_idx:
            return

        direction = 1 if next_idx > current_idx else -1
        offset_x = self.frameRect().width() * direction
        
        # Current Widget Animation (Slide Out)
        current_widget = self.currentWidget()
        
        # Next Widget Animation (Slide In)
        next_widget = widget
        next_widget.setGeometry(0, 0, self.width(), self.height())
        
        # Prepare next widget position (start from offset)
        # Note: In a real stacked widget, we can't easily position them side-by-side without a custom container.
        # So we'll use a Fade + slight Slide Up/Down effect for a simpler "modern" feel that works robustly in QStackedWidget.
        
        self.fade_transition(widget)

    def fade_transition(self, next_widget):
        """
        Fades out the current widget and fades in the next widget.
        """
        current_widget = self.currentWidget()
        if not current_widget:
            super().setCurrentWidget(next_widget)
            return

        # Optimization: Opacity effects on QScrollAreas with many children can be very slow.
        # Fallback to a simple slide animation or just instant switch if it's too heavy.
        # Let's try a pure slide animation (no opacity).
        
        offset_x = 0
        offset_y = 20 # Slight vertical slide
        
        next_widget.setGeometry(0, offset_y, self.width(), self.height())
        super().setCurrentWidget(next_widget)
        next_widget.setVisible(True)
        
        self.anim = QPropertyAnimation(next_widget, b"pos")
        self.anim.setDuration(self.slide_animation_duration)
        self.anim.setStartValue(QPoint(0, offset_y))
        self.anim.setEndValue(QPoint(0, 0))
        self.anim.setEasingCurve(self.easing_curve)
        self.anim.start()

    def on_animation_finished(self):
        # Clean up
        pass

class HoverButton(QWidget):
    """
    A button-like widget or wrapper that can grow on hover?
    Actually, let's keep it simple and just use QSS hover effects for now unless complex geometry changes are needed.
    """
    pass
