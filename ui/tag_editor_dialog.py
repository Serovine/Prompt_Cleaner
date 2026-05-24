import re
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QComboBox, QPushButton, QMessageBox)
from PySide6.QtCore import Qt
from core.categories import CATEGORIES, MODELS

class WeightDialog(QDialog):
    def __init__(self, current_weight="1", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Tag Weight")
        self.resize(220, 80)
        self.setStyleSheet("""
            QDialog { background-color: #252525; color: white; }
            QLineEdit { 
                background-color: #1E1E1E; 
                border: 1px solid #555555; 
                border-radius: 4px; 
                padding: 6px; 
                color: white; 
                font-size: 14px;
                text-align: center;
            }
            QLineEdit:focus { border: 1px solid #2196F3; }
            QPushButton { 
                background-color: #2196F3; 
                color: white; 
                border-radius: 4px; 
                padding: 6px 15px; 
                font-weight: bold; 
            }
            QPushButton:hover { background-color: #1E88E5; }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        self.input_box = QLineEdit(current_weight)
        self.input_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.input_box)

        self.ok_btn = QPushButton("OK")
        self.ok_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ok_btn.clicked.connect(self.accept)
        layout.addWidget(self.ok_btn)

    def get_weight_value(self):
        return self.input_box.text().strip()

class TagEditorDialog(QDialog):
    def __init__(self, csv_manager, tag_name, raw_tag="", parent=None):
        super().__init__(parent)
        self.csv_manager = csv_manager
        self.tag_name = tag_name
        self.new_raw_tag = raw_tag if raw_tag else tag_name
        self.action_type = "none"
        
        self.setWindowTitle(f"Manage Tag: {tag_name}")
        self.resize(400, 280)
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
        btn_layout.setSpacing(8)
        
        self.save_btn = QPushButton("ADD TO DATABASE")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setStyleSheet("""
            QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; padding: 8px; font-weight: bold; font-size: 11px; }
            QPushButton:hover { background-color: #45A049; }
        """)
        self.save_btn.clicked.connect(self.save_tag)
        
        self.weight_btn = QPushButton("TAG WEIGHTS")
        self.weight_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.weight_btn.setStyleSheet("""
            QPushButton { background-color: #9C27B0; color: white; border-radius: 4px; padding: 8px; font-weight: bold; font-size: 11px; }
            QPushButton:hover { background-color: #AB47BC; }
        """)
        self.weight_btn.clicked.connect(self.open_weight_dialog)

        self.delete_btn = QPushButton("PROMPT REMOVE")
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.setStyleSheet("""
            QPushButton { background-color: #F44336; color: white; border-radius: 4px; padding: 8px; font-weight: bold; font-size: 11px; }
            QPushButton:hover { background-color: #D32F2F; }
        """)
        self.delete_btn.clicked.connect(self.remove_tag)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.weight_btn)
        btn_layout.addWidget(self.delete_btn)
        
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

    def open_weight_dialog(self):
        current_val = "1"
        match = re.search(r":([\d.]+)\)$", self.new_raw_tag)
        if match:
            current_val = match.group(1)

        dialog = WeightDialog(current_val, self)
        if dialog.exec():
            weight_val = dialog.get_weight_value()
            try:
                if float(weight_val) == 1.0:
                    self.new_raw_tag = self.tag_name
                else:
                    self.new_raw_tag = f"({self.tag_name}:{weight_val})"
            except ValueError:
                self.new_raw_tag = self.tag_name
            
            self.action_type = "weight"
            self.accept()

    def save_tag(self):
        existing_info = self.csv_manager.get_tag_info(self.tag_name)
        if existing_info:
            reply = QMessageBox.warning(
                self, "Duplicate Tag Found",
                f"The tag '{self.tag_name}' already exists in the database.\nDo you want to update its information?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return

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