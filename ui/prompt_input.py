from PySide6.QtWidgets import QTextEdit

class PromptInput(QTextEdit):
    def __init__(self, placeholder_text="Paste prompt here...", max_height=150, parent=None):
        super().__init__(parent)
        self.init_ui(placeholder_text, max_height)

    def init_ui(self, placeholder_text, max_height):
        self.setPlaceholderText(placeholder_text)
        self.setMaximumHeight(max_height)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #1A1D24; 
                border: 2px solid #2A2D3A; 
                border-radius: 8px; 
                padding: 10px; 
                font-size: 14px;
                color: white;
            }
            QTextEdit:focus {
                border: 2px solid #2196F3;
            }
        """)