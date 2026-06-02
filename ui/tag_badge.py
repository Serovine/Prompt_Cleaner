from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout, QSizePolicy
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor

class TagBadge(QWidget):
    clicked = Signal(str)
    right_clicked = Signal()

    CATEGORY_COLORS = {
        # Group 1
        "quality control": "#43A896",
        "rating":          "#2E8B6E",
        "style":           "#1E7A8C",

        # Group 2
        "character":       "#3F6FD1",
        "appearance":      "#6A4FC8",
        "face tags":       "#9B3FA8",
        "attire":          "#C2407A",
        "posture":         "#D45B3A",
        "gesture":         "#E07830",

        # Group 3
        "backgrounds":      "#D6A467",
        "location":        "#B34CB3",

        # Image Composition
        "composition": "#1A7F74",

        # Misc
        "non-human":       "#4A6FA8",
        "object":          "#48B14A",
        "general":         "#257A4C",

        # Group X
        "nsfw":            "#C62828",
        "lora":            "#F9A825",

        # Neutral
        "unknown":         "#757575",
        "negative":        "#1A1A1A",
    }

    def __init__(self, tag_name, category="unknown", subcategory="none"):
        super().__init__()
        self.tag_name = tag_name
        self.category = category.lower()
        self.subcategory = subcategory.lower()
        self.init_ui()

    def init_ui(self):
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setObjectName("TagBadge")
        self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)

        bg_color = self.CATEGORY_COLORS.get(self.category, self.CATEGORY_COLORS["unknown"])

        if self.category != "unknown":
            cat_title = self.category.title()
            sub_title = self.subcategory.title() if self.subcategory != "none" else "Uncategorized"
            tooltip_html = (
                f"<div style='margin: 4px;'>"
                f"<b>{cat_title}</b><br/>group : {sub_title}"
                f"<hr style='border: none; border-top: 1px solid #555555; margin: 4px 0;'/>"
                f"<span style='color: #AAAAAA; font-size: 10px;'>Right-click to rearrange tags</span>"
                f"</div>"
            )
            self.setToolTip(tooltip_html)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(14, 6, 14, 6)
        layout.setSpacing(0)

        self.label = QLabel(self.tag_name)
        self.label.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Preferred)

        text_color = "black" if self.category == "lora" else "white"
        self.label.setStyleSheet(
            f"color: {text_color}; font-weight: 600; "
            f"font-family: 'Segoe UI', Arial; font-size: 13px; background: transparent;"
        )
        layout.addWidget(self.label)

        self.setStyleSheet(f"""
            QWidget#TagBadge {{
                background-color: {bg_color};
                border-radius: 14px;
            }}
            QWidget#TagBadge:hover {{
                border: 2px solid rgba(255, 255, 255, 0.8);
            }}
            QToolTip {{
                background-color: #252525;
                color: #E0E4EC;
                border: 1px solid {bg_color};
                border-radius: 4px;
                padding: 4px;
                font-family: 'Segoe UI', Arial;
                font-size: 12px;
            }}
        """)

        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.tag_name)
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit()
        super().mousePressEvent(event)