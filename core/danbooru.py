import re
from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QPushButton
from PySide6.QtCore import Qt

class DanbooruPasteDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Danbooru Paste")
        self.resize(450, 500)
        self.setStyleSheet("QDialog { background-color: #252525; color: white; }")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        
        self.text_edit = QPlainTextEdit()
        self.text_edit.setPlaceholderText(
            "Paste raw Danbooru tags here...\n\n"
            "Sample:\n"
            "General\n"
            "? 1girl 7.9M\n"
            "? aged up 35k\n"
            "? black hairband 138k\n"
            "? blonde hair 2.1M\n"
            "? blue sweater 17k\n"
            "? blush 3.9M\n"
            "? breasts 4.7M\n"
            "? fang 429k"
        )
        self.text_edit.setStyleSheet("""
            QTextEdit {
                background-color: #1E1E1E; border: 1px solid #555555;
                border-radius: 4px; padding: 10px; color: white; font-size: 13px;
            }
            QTextEdit:focus { border: 1px solid #FF9800; }
        """)
        layout.addWidget(self.text_edit)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.convert_btn = QPushButton("CONVERT")
        self.convert_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.convert_btn.setStyleSheet("""
            QPushButton { background-color: #9C27B0; color: white; border-radius: 4px; padding: 10px; font-weight: bold; }
            QPushButton:hover { background-color: #AB47BC; }
        """)
        self.convert_btn.clicked.connect(self.convert_text)
        
        self.add_btn = QPushButton("ADD")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.setEnabled(False) # Closed until Converted
        self.add_btn.setStyleSheet("""
            QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; padding: 10px; font-weight: bold; }
            QPushButton:hover { background-color: #45A049; }
            QPushButton:disabled { background-color: #555555; color: #888888; }
        """)
        self.add_btn.clicked.connect(self.accept)
        
        btn_layout.addWidget(self.convert_btn)
        btn_layout.addWidget(self.add_btn)
        layout.addLayout(btn_layout)

    def convert_text(self):
        raw_text = self.text_edit.toPlainText()
        lines = raw_text.split('\n')
        
        clean_tags = []
        exclude_words = {"artist", "general", "copyright", "character", "meta"}
        
        for line in lines:
            line = line.lstrip('?').strip()
            
            if not line:
                continue
                
            if line.lower() in exclude_words:
                continue
            
            # Regex
            match = re.search(r'^(.*?)\s+\d+(?:\.\d+)?[a-zA-Z]*$', line)
            if match:
                tag = match.group(1).strip()
            else:
                tag = line.strip()
                
            if tag:
                clean_tags.append(tag)
        
        if clean_tags:
            converted_string = ",".join(clean_tags) + ","
            self.text_edit.setPlainText(converted_string)
            self.add_btn.setEnabled(True) 
            self.convert_btn.setStyleSheet("QPushButton { background-color: #555555; color: white; border-radius: 4px; padding: 10px; font-weight: bold; }")

    def get_tags(self):
        return self.text_edit.toPlainText()