from PySide6.QtWidgets import QTextEdit

class PromptInput(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()

    def init_ui(self):
        self.setPlaceholderText("Paste your AI generation prompt here (comma separated)...")
        self.setMaximumHeight(150)
        self.setStyleSheet("""
            QTextEdit {
                background-color: #2D2D2D; 
                border: 1px solid #444444; 
                border-radius: 8px; 
                padding: 10px; 
                font-size: 14px;
                color: white;
            }
            QTextEdit:focus {
                border: 1px solid #2196F3;
            }
        """)