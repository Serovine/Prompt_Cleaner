from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QComboBox, QPushButton, QMessageBox)
from PySide6.QtCore import Qt
from core.categories import CATEGORIES, MODELS

class TagEditorDialog(QDialog):
    def __init__(self, csv_manager, tag_name, parent=None):
        super().__init__(parent)
        self.csv_manager = csv_manager
        self.tag_name = tag_name
        self.action_type = "save"
        
        self.setWindowTitle(f"Manage Tag: {tag_name}")
        self.resize(380, 280)
        self.setStyleSheet("""
            QDialog { background-color: #252525; color: white; }
            QLabel { font-weight: bold; font-size: 13px; margin-top: 5px; }
            QLineEdit, QComboBox { 
                background-color: #1E1E1E; 
                border: 1px solid #555555; 
                border-radius: 4px; 
                padding: 6px; 
                color: white; 
                font-size: 13px;
            }
            QLineEdit:focus, QComboBox:focus { border: 1px solid #2196F3; }
        """)
        
        self.init_ui()
        self.load_data()
        
        self.category_combo.currentTextChanged.connect(self.update_subcategories)
        self.update_subcategories()
        
        info = self.csv_manager.get_tag_info(self.tag_name)
        if info and info.get("subcategory"):
            self.subcategory_combo.setCurrentText(info["subcategory"])

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        layout.addWidget(QLabel("Tag Name:"))
        self.tag_input = QLineEdit()
        self.tag_input.setText(self.tag_name)
        self.tag_input.setReadOnly(True)
        self.tag_input.setStyleSheet(self.tag_input.styleSheet() + "color: #888888; background-color: #151515;")
        layout.addWidget(self.tag_input)
        
        layout.addWidget(QLabel("Category:"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(CATEGORIES)
        layout.addWidget(self.category_combo)
        
        layout.addWidget(QLabel("Subcategory:"))
        self.subcategory_combo = QComboBox()
        self.subcategory_combo.setEditable(True)
        layout.addWidget(self.subcategory_combo)
        
        layout.addWidget(QLabel("Model Compatibility:"))
        self.model_combo = QComboBox()
        self.model_combo.addItems(MODELS)
        layout.addWidget(self.model_combo)
        
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.save_btn = QPushButton("SAVE TO DB")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setStyleSheet("""
            QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #45A049; }
        """)
        self.save_btn.clicked.connect(self.save_tag)
        
        self.delete_btn = QPushButton("REMOVE FROM PROMPT")
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.setStyleSheet("""
            QPushButton { background-color: #F44336; color: white; border-radius: 4px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #D32F2F; }
        """)
        self.delete_btn.clicked.connect(self.remove_tag)
        
        self.cancel_btn = QPushButton("CANCEL")
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.setStyleSheet("""
            QPushButton { background-color: #555555; color: white; border-radius: 4px; padding: 8px; font-weight: bold; }
            QPushButton:hover { background-color: #666666; }
        """)
        self.cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)

    def load_data(self):
        info = self.csv_manager.get_tag_info(self.tag_name)
        if info:
            self.category_combo.setCurrentText(info.get("category", "unknown"))
            self.model_combo.setCurrentText(info.get("model", "all"))

    def update_subcategories(self):
        current_category = self.category_combo.currentText()
        current_text = self.subcategory_combo.currentText()
        self.subcategory_combo.clear()
        
        subs = set()
        for info in self.csv_manager.tags_db.values():
            if info.get("category") == current_category and info.get("subcategory"):
                subs.add(info["subcategory"])
        
        self.subcategory_combo.addItems(sorted(list(subs)))
        self.subcategory_combo.setCurrentText(current_text)

    def save_tag(self):
        self.action_type = "save"
        self.csv_manager.add_or_update_tag(
            self.tag_name,
            self.category_combo.currentText(),
            self.subcategory_combo.currentText().strip(),
            self.model_combo.currentText()
        )
        self.accept()

    def remove_tag(self):
        self.action_type = "delete"
        self.accept()