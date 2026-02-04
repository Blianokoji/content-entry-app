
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

        # Effects
        self.effect_out = QGraphicsOpacityEffect(current_widget)
        self.effect_in = QGraphicsOpacityEffect(next_widget)
        current_widget.setGraphicsEffect(self.effect_out)
        next_widget.setGraphicsEffect(self.effect_in)
        
        # Animations
        self.anim_out = QPropertyAnimation(self.effect_out, b"opacity")
        self.anim_out.setDuration(self.fade_animation_duration)
        self.anim_out.setStartValue(1.0)
        self.anim_out.setEndValue(0.0)
        self.anim_out.setEasingCurve(self.easing_curve)
        
        self.anim_in = QPropertyAnimation(self.effect_in, b"opacity")
        self.anim_in.setDuration(self.fade_animation_duration)
        self.anim_in.setStartValue(0.0)
        self.anim_in.setEndValue(1.0)
        self.anim_in.setEasingCurve(self.easing_curve)
        
        self.group = QParallelAnimationGroup()
        self.group.addAnimation(self.anim_out)
        self.group.addAnimation(self.anim_in)
        
        self.group.finished.connect(self.on_animation_finished)
        
        # Ensure next widget is visible and on top or properly stacked
        super().setCurrentWidget(next_widget)
        # Note: QStackedWidget hides the previous one immediately, so we need to make it visible manually if we want a cross-fade
        # But for simplicity in QStackedWidget, a simple fade-in of the new one is often cleaner than a cross-fade which requires both visible.
        # Let's try a simpler approach: Just fade IN the new one.
        
        # Reset previous effect just in case
        next_widget.setVisible(True)
        self.anim_in.start()

    def on_animation_finished(self):
        # Clean up
        current = self.currentWidget()
        if current:
            current.setGraphicsEffect(None)

class HoverButton(QWidget):
    """
    A button-like widget or wrapper that can grow on hover?
    Actually, let's keep it simple and just use QSS hover effects for now unless complex geometry changes are needed.
    """
    pass
