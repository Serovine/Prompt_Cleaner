from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout, QSizePolicy
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor

class TagBadge(QWidget):
    clicked = Signal(str)

    CATEGORY_COLORS = {
        "quality": "#4CAF50",
        "character": "#2196F3",
        "outfit": "#9C27B0",
        "gesture": "#FF9800",
        "background": "#795548",
        "camera": "#4E8AA9",
        "image composition": "#009688",
        "pose": "#E91E63",
        "rating": "#F44336",
        "lora": "#FFC107",
        "unknown": "#6C6C6C"
    }

    def __init__(self, tag_name, category="unknown"):
        super().__init__()
        self.tag_name = tag_name
        self.category = category.lower()
        self.init_ui()

    def init_ui(self):
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setObjectName("TagBadge")
        
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 6, 14, 6)
        layout.setSpacing(0)

        self.label = QLabel(self.tag_name)
        self.label.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)
        
        text_color = "black" if self.category == "lora" else "white"
        self.label.setStyleSheet(f"color: {text_color}; font-weight: 600; font-family: 'Segoe UI', Arial; font-size: 13px; background: transparent;")
        layout.addWidget(self.label)
        
        bg_color = self.CATEGORY_COLORS.get(self.category, self.CATEGORY_COLORS["unknown"])
        
        self.setStyleSheet(f"""
            QWidget#TagBadge {{
                background-color: {bg_color};
                border-radius: 14px;
            }}
            QWidget#TagBadge:hover {{
                border: 3px solid rgba(255, 255, 255, 0.6);
            }}
        """)
        
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.tag_name)
        super().mousePressEvent(event)