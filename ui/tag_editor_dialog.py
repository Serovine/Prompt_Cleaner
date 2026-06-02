import re
import webbrowser
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QComboBox, QPushButton, QMessageBox)
from PySide6.QtCore import Qt
from core.categories import CATEGORIES, MODELS

SUBCATEGORY_MAP = {
    "quality control": ["score", "quality", "size"],
    "rating": [], 
    "style": ["format", "year", "art style", "art years", "aesthetics", "atmosphere", "techniques", "light effect"],
    "character": ["person count", "looks", "body", "race", "occupation"],
    "appearance": ["eyes color", "eyes focus", "eyes tag", "hair color", "hair length", "hair texture", "hair style", "hair front", "hair parts", "hair buns", "braids", "ears", "mouth parts"],
    "face tags": ["face parts", "emotion", "smile", "mouth"],
    "attire": ["fashion", "styles", "uniform", "fullbody", "tradition", "headwears", "eyewears", "topwears", "neck", "bottomwears", "legwears", "footwear", "hand", "limb", "accessories", "skin exposure"],
    "posture": ["basic", "body move", "body pose", "head pose", "torso pose", "arm pose", "low body pose", "knee location", "foot position"],
    "gesture": [],
    "backgrounds": [],
    "location": [],
    "composition": ["view angle", "perspective", "composition", "lighting", "border", "frame"],
    "non-human": [],
    "object": [],
    "general": [],
    "nsfw": [],
    "lora": [],
    "unknown": [],
    "negative": []
}

class WeightDialog(QDialog):
    def __init__(self, current_weight="1", parent=None):
        super().__init__(parent)
        dialog_font = self.font()
        dialog_font.setPointSize(10)
        self.setFont(dialog_font)
        self.setWindowTitle("Tag Weight")
        self.resize(220, 80)
        self.setStyleSheet("""
            QDialog { background-color: #252525; color: white; }
            QLineEdit { background-color: #1E1E1E; border: 1px solid #555555; border-radius: 4px; padding: 6px; color: white; font-size: 14px; text-align: center; }
            QLineEdit:focus { border: 1px solid #2196F3; }
            QPushButton { background-color: #2196F3; color: white; border-radius: 4px; padding: 6px 15px; font-weight: bold; }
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
        self.is_favorite = False
        
        dialog_font = self.font()
        dialog_font.setPointSize(10)
        self.setFont(dialog_font)
        
        self.setWindowTitle(f"Manage Tag: {tag_name}")
        self.resize(400, 280)
        self.setStyleSheet("""
            QDialog { background-color: #252525; color: white; }
            QLabel { font-weight: bold; font-size: 13px; margin-top: 5px; }
            QLineEdit, QComboBox { background-color: #1E1E1E; border: 1px solid #555555; border-radius: 4px; padding: 6px; color: white; font-size: 13px; }
            QLineEdit:focus, QComboBox:focus { border: 1px solid #2196F3; }
        """)
        
        self.init_ui()
        self.category_combo.currentTextChanged.connect(self.update_subcategories)
        self.load_data()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        layout.addWidget(QLabel("Tag Name:"))
        tag_row_layout = QHBoxLayout()
        self.tag_input = QLineEdit()
        self.tag_input.setText(self.tag_name)
        self.tag_input.setReadOnly(True)
        self.tag_input.setStyleSheet(self.tag_input.styleSheet() + "color: #888888; background-color: #151515;")
        tag_row_layout.addWidget(self.tag_input)
        
        self.info_btn = QPushButton("INFO")
        self.info_btn.setFixedSize(50, 28)
        self.info_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.info_btn.setStyleSheet("QPushButton { background-color: #2196F3; color: white; border-radius: 4px; font-weight: bold; font-size: 11px; } QPushButton:hover { background-color: #1E88E5; }")
        self.info_btn.clicked.connect(self.open_info)
        tag_row_layout.addWidget(self.info_btn)
        layout.addLayout(tag_row_layout)
        
        cat_row_layout = QHBoxLayout()
        cat_row_layout.addWidget(QLabel("Category:"))
        cat_row_layout.addStretch()
        
        self.fav_btn = QPushButton("☆")
        self.fav_btn.setFixedSize(30, 30)
        self.fav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.fav_btn.clicked.connect(self.toggle_favorite)
        self.update_fav_button_style()
        cat_row_layout.addWidget(self.fav_btn)
        layout.addLayout(cat_row_layout)
        
        self.category_combo = QComboBox()
        self.category_combo.setStyleSheet("""
            QComboBox {
                background-color: #1E1E1E; 
                border: 1px solid #555555;
                border-radius: 4px; 
                padding: 8px; 
                color: white;
                font-size: 13px;
            }
        """)
        
        cat_list = [c.title() for c in CATEGORIES]
        tags_iterable = self.get_all_csv_tags()
        for info in tags_iterable:
            csv_cat = info.get("category", "").strip().title()
            if csv_cat and csv_cat not in cat_list:
                cat_list.append(csv_cat)
                
        self.category_combo.addItems(sorted(cat_list))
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
        self.save_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; padding: 8px; font-weight: bold; font-size: 11px; } QPushButton:hover { background-color: #45A049; }")
        self.save_btn.clicked.connect(self.save_tag)
        
        self.weight_btn = QPushButton("TAG WEIGHTS")
        self.weight_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.weight_btn.setStyleSheet("QPushButton { background-color: #9C27B0; color: white; border-radius: 4px; padding: 8px; font-weight: bold; font-size: 11px; } QPushButton:hover { background-color: #AB47BC; }")
        self.weight_btn.clicked.connect(self.open_weight_dialog)

        self.delete_btn = QPushButton("PROMPT REMOVE")
        self.delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.delete_btn.setStyleSheet("QPushButton { background-color: #F44336; color: white; border-radius: 4px; padding: 8px; font-weight: bold; font-size: 11px; } QPushButton:hover { background-color: #D32F2F; }")
        self.delete_btn.clicked.connect(self.remove_tag)
        
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.weight_btn)
        btn_layout.addWidget(self.delete_btn)
        layout.addLayout(btn_layout)

    def get_all_csv_tags(self):
        if hasattr(self.csv_manager, 'tags_db') and isinstance(self.csv_manager.tags_db, dict):
            return self.csv_manager.tags_db.values()
        elif hasattr(self.csv_manager, 'tags') and isinstance(self.csv_manager.tags, list):
            return self.csv_manager.tags
        return []

    def open_info(self):
        tag_encoded = self.tag_name.replace(" ", "_")
        url = f"https://danbooru.donmai.us/wiki_pages/{tag_encoded}"
        webbrowser.open(url)

    def toggle_favorite(self):
        self.is_favorite = not self.is_favorite
        self.update_fav_button_style()
        
        cat = self.category_combo.currentText()
        sub = self.subcategory_combo.currentText().strip().lower()
        if sub == "none": sub = ""
        mod = self.model_combo.currentText()
        
        self.csv_manager.add_or_update_tag(self.tag_name, cat, sub, mod, str(self.is_favorite))
        msg = "⭐ Saved as Favorite!" if self.is_favorite else "Removed from Favorites."
        QMessageBox.information(self, "Favorite Updated", msg)
        self.action_type = "save"

    def update_fav_button_style(self):
        if self.is_favorite:
            self.fav_btn.setText("⭐")
            self.fav_btn.setStyleSheet("background-color: transparent; color: #FFD700; font-size: 18px; border: none;")
        else:
            self.fav_btn.setText("☆")
            self.fav_btn.setStyleSheet("background-color: transparent; color: gray; font-size: 18px; border: none;")

    def update_subcategories(self):
        current_category = self.category_combo.currentText().lower().strip()
        self.subcategory_combo.blockSignals(True)
        self.subcategory_combo.clear()
        
        subs_set = {s.lower() for s in SUBCATEGORY_MAP.get(current_category, [])}
        for info in self.get_all_csv_tags():
            if info.get("category", "").lower() == current_category:
                db_sub = info.get("subcategory", "").strip().lower()
                if db_sub and db_sub != "none":
                    subs_set.add(db_sub)
        
        if subs_set:
            sorted_subs = sorted(list(subs_set))
            self.subcategory_combo.addItems([s.title() for s in sorted_subs])
        else:
            self.subcategory_combo.addItem("None")
            
        self.subcategory_combo.blockSignals(False)

    def load_data(self):
        info = self.csv_manager.get_tag_info(self.tag_name)
        if info:
            cat = info.get("category", "unknown").strip().title()
            
            if self.category_combo.findText(cat) == -1:
                self.category_combo.addItem(cat)
            self.category_combo.setCurrentText(cat)
            self.update_subcategories()
            
            sub = info.get("subcategory", "none").strip().title()
            if self.subcategory_combo.findText(sub) == -1:
                self.subcategory_combo.addItem(sub)
            self.subcategory_combo.setCurrentText(sub)

            self.model_combo.setCurrentText(info.get("model", "all"))
            self.is_favorite = str(info.get("is_favorite", "False")).lower() == "true"
            self.update_fav_button_style()
        else:
            self.update_subcategories()

    def open_weight_dialog(self):
        current_val = "1"
        match = re.search(r":([\d.]+)\)$", self.new_raw_tag)
        if match: current_val = match.group(1)
        dialog = WeightDialog(current_val, self)
        if dialog.exec():
            weight_val = dialog.get_weight_value()
            try:
                if float(weight_val) == 1.0: self.new_raw_tag = self.tag_name
                else: self.new_raw_tag = f"({self.tag_name}:{weight_val})"
            except ValueError:
                self.new_raw_tag = self.tag_name
            self.action_type = "weight"
            self.accept()

    def save_tag(self):
        reply = QMessageBox.question(
            self, "Confirm Save",
            f"Save changes to '{self.tag_name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes
        )
        if reply == QMessageBox.StandardButton.No:
            return

        self.action_type = "save"
        saved_subcategory = self.subcategory_combo.currentText().strip().lower()
        if saved_subcategory == "none":
            saved_subcategory = ""
            
        self.csv_manager.add_or_update_tag(
            self.tag_name,
            self.category_combo.currentText(),
            saved_subcategory,
            self.model_combo.currentText(),
            str(self.is_favorite)
        )
        QMessageBox.information(self, "Success", "Tag saved to database successfully!")
        self.accept()

    def remove_tag(self):
        self.action_type = "delete"
        self.accept()