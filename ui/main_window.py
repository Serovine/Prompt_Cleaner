from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QScrollArea, QLabel,
                               QLineEdit, QMessageBox, QCompleter)
from PySide6.QtCore import Qt
from core.csv_manager import CSVManager
from ui.tag_badge import TagBadge
from ui.flow_layout import FlowLayout
from ui.tag_editor_dialog import TagEditorDialog
from ui.prompt_input import PromptInput
from ui.database_view import DatabaseViewDialog

from core.parser import parse_prompt, count_tags
from core.duplicate_checker import find_duplicates
from core.normalizer import normalize_tag
import os
import sys
from PySide6.QtGui import QIcon

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Prompt Cleaner")
        self.resize(1000, 850)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #12141A;
            }
            QWidget {
                color: #E0E4EC;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLabel {
                color: #A0AABF;
            }
            QScrollArea {
                border: 2px solid #2A2D3A;
                border-radius: 10px;
                background-color: #1A1D24;
            }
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

        icon_path = self.resource_path("assets/appicon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.csv_manager = CSVManager("data/tag_list.csv")
        self.active_tags = []
        self.init_ui()
    def resource_path(self, relative_path):
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath(".")
        return os.path.join(base_path, relative_path)

    def setup_completer(self):
        tag_list = list(self.csv_manager.tags_db.keys())
        self.completer = QCompleter(tag_list, self)
        self.completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.completer.setFilterMode(Qt.MatchFlag.MatchContains)
        
        popup = self.completer.popup()
        popup.setStyleSheet("""
            QListView {
                background-color: #2D2D2D;
                color: white;
                border: 1px solid #555555;
                font-size: 13px;
            }
            QListView::item:selected {
                background-color: #2196F3;
            }
        """)
        self.new_tag_input.setCompleter(self.completer)

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        top_header_layout = QHBoxLayout()
        input_label = QLabel("✍🏻 Prompt Input")
        input_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #CCCCCC;")
        top_header_layout.addWidget(input_label)
        
        top_header_layout.addStretch()
        
        self.db_btn = QPushButton("⚙️ TAG DATABASE")
        self.db_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.db_btn.setStyleSheet("""
            QPushButton { background-color: #555555; color: white; border-radius: 4px; padding: 6px 12px; font-weight: bold; }
            QPushButton:hover { background-color: #666666; }
        """)
        self.db_btn.clicked.connect(self.open_database_view)
        top_header_layout.addWidget(self.db_btn)
        
        main_layout.addLayout(top_header_layout)

        self.prompt_input = PromptInput("Paste your POSITIVE prompt here...", max_height=200)
        main_layout.addWidget(self.prompt_input)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        # --- Negative Prompt Section ---
        neg_label = QLabel("🚩 Negative Prompt")
        neg_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #CCCCCC;")
        main_layout.addWidget(neg_label)

        self.negative_input = PromptInput("Paste your NEGATIVE prompt here...", max_height=90)
        self.negative_input.setStyleSheet(self.negative_input.styleSheet().replace("#2196F3", "#F44336"))
        main_layout.addWidget(self.negative_input)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        self.check_btn = QPushButton("PROCESS")
        self.check_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.check_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; color: white; border-radius: 6px; 
                padding: 12px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #45A049; }
        """)
        self.check_btn.clicked.connect(self.process_prompt)

        self.export_btn = QPushButton("ADJUST ORIGINAL PROMPTS")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3; color: white; border-radius: 6px; 
                padding: 12px; font-weight: bold; font-size: 13px;
            }
            QPushButton:hover { background-color: #1E88E5; }
        """)
        self.export_btn.clicked.connect(self.export_prompt)

        btn_layout.addWidget(self.check_btn)
        btn_layout.addWidget(self.export_btn)
        main_layout.addLayout(btn_layout)

        header_layout = QHBoxLayout()
        
        header_layout = QHBoxLayout()
        
        self.tag_count_label = QLabel("Positive Tags : 0")
        self.tag_count_label.setStyleSheet("""
            QLabel {
                background-color: #1E3B22;
                color: #4CAF50;
                border: 1px solid #4CAF50;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        header_layout.addWidget(self.tag_count_label)
        
        header_layout.addStretch()

        self.rearrange_btn = QPushButton("🔄 Rearrange")
        self.rearrange_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.rearrange_btn.setStyleSheet("""
            QPushButton { background-color: #673AB7; color: white; border-radius: 4px; padding: 6px 12px; font-weight: bold; margin-right: 5px; }
            QPushButton:hover { background-color: #5E35B1; }
        """)
        self.rearrange_btn.clicked.connect(self.rearrange_tags)
        header_layout.addWidget(self.rearrange_btn)

        self.show_add_btn = QPushButton("✚ Add Tag")
        self.show_add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.show_add_btn.setStyleSheet("""
            QPushButton { background-color: #FF9800; color: white; border-radius: 4px; padding: 6px 12px; font-weight: bold; }
            QPushButton:hover { background-color: #F57C00; }
        """)
        self.show_add_btn.clicked.connect(self.toggle_add_widget)
        header_layout.addWidget(self.show_add_btn)
        main_layout.addLayout(header_layout)

        self.add_tag_widget = QWidget()
        add_tag_layout = QHBoxLayout(self.add_tag_widget)
        add_tag_layout.setContentsMargins(0, 0, 0, 0)
        
        self.new_tag_input = QLineEdit()
        self.new_tag_input.setPlaceholderText("Type new tag here...")
        self.new_tag_input.setStyleSheet("""
            QLineEdit {
                background-color: #2D2D2D; 
                border: 1px solid #555555; 
                border-radius: 4px; 
                padding: 6px; 
                color: white; 
            }
            QLineEdit:focus { border: 1px solid #FF9800; }
        """)
        self.setup_completer()
        add_tag_layout.addWidget(self.new_tag_input)
        
        self.add_confirm_btn = QPushButton("+")
        self.add_confirm_btn.setFixedSize(30, 30)
        self.add_confirm_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_confirm_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; font-weight: bold; font-size: 16px; } QPushButton:hover { background-color: #45A049; }")
        self.add_confirm_btn.clicked.connect(self.add_new_tag)
        add_tag_layout.addWidget(self.add_confirm_btn)
        
        self.add_close_btn = QPushButton("X")
        self.add_close_btn.setFixedSize(30, 30)
        self.add_close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_close_btn.setStyleSheet("QPushButton { background-color: #F44336; color: white; border-radius: 4px; font-weight: bold; } QPushButton:hover { background-color: #D32F2F; }")
        self.add_close_btn.clicked.connect(self.toggle_add_widget)
        add_tag_layout.addWidget(self.add_close_btn)
        
        self.add_tag_widget.hide()
        main_layout.addWidget(self.add_tag_widget)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea { 
                border: 1px solid #444444; 
                border-radius: 8px; 
                background-color: #252525; 
            }
        """)

        self.scroll_widget = QWidget()
        self.scroll_widget.setStyleSheet("background-color: transparent;")
        
        self.flow_layout = FlowLayout(self.scroll_widget, margin=15, h_spacing=10, v_spacing=10)
        scroll_area.setWidget(self.scroll_widget)
        main_layout.addWidget(scroll_area)

    def process_prompt(self):
        raw_text = self.prompt_input.toPlainText()
        raw_neg_text = self.negative_input.toPlainText()

        raw_tags = parse_prompt(raw_text)
        raw_neg_tags = parse_prompt(raw_neg_text)

        all_raw = raw_tags + raw_neg_tags
        duplicates = find_duplicates(all_raw)
        
        if duplicates:
            duplicate_count = len(duplicates)
            duplicate_names = ", ".join(duplicates.keys())
            msg_text = f"Found {duplicate_count} duplicate tag(s).\n\n{duplicate_names}\n\nAutomate deleted."
            QMessageBox.information(self, "Duplicate Found", msg_text)

        self.active_tags = []
        seen_tags = set()

        for tag_str in raw_tags:
            clean_tag = normalize_tag(tag_str)
            if clean_tag not in seen_tags:
                self.active_tags.append({"raw": tag_str, "clean": clean_tag, "is_negative": False})
                seen_tags.add(clean_tag)

        for tag_str in raw_neg_tags:
            clean_tag = normalize_tag(tag_str)
            if clean_tag not in seen_tags:
                self.active_tags.append({"raw": tag_str, "clean": clean_tag, "is_negative": True})
                seen_tags.add(clean_tag)
                
                info = self.csv_manager.get_tag_info(clean_tag)
                if not info:
                    self.csv_manager.add_or_update_tag(clean_tag, "negative", "none", "all")

        self.setup_completer()
        self.display_tags()

    def display_tags(self):
        self.clear_flow_layout()

        # แยกนับเฉพาะ Positive Tags
        pos_raw_tags = []
        for item in self.active_tags:
            info = self.csv_manager.get_tag_info(item["clean"])
            cat = info.get("category", "unknown") if info else "unknown"
            
            if not (item.get("is_negative", False) or cat == "negative"):
                pos_raw_tags.append(item["raw"])

        total_count = count_tags(pos_raw_tags)

        # อัปเดตป้ายเตือนถ้าเกิน 75 Tags
        if total_count > 75:
            self.tag_count_label.setText(f"Positive Tags : {total_count}  ( ⚠ Exceeds 75 Limit )")
            self.tag_count_label.setStyleSheet("""
                QLabel {
                    background-color: #3B1C1C;
                    color: #FF5252;
                    border: 1px solid #FF5252;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            warning_msg = (
                "Warning: AI Image Models like SDXL can only do 75 tags.\n"
                "If it's more than 75 tags. It gets broken up into batches of 75\n"
                "and that can really affect quality and become unpredictable."
            )
            self.tag_count_label.setToolTip(warning_msg)
        else:
            self.tag_count_label.setText(f"Positive Tags : {total_count}")
            self.tag_count_label.setStyleSheet("""
                QLabel {
                    background-color: #1E3B22;
                    color: #4CAF50;
                    border: 1px solid #4CAF50;
                    border-radius: 6px;
                    padding: 6px 12px;
                    font-size: 14px;
                    font-weight: bold;
                }
            """)
            self.tag_count_label.setToolTip("")

        # โค้ดเดิมสำหรับดึง Badge ลงไปแสดงผล
        for i, item in enumerate(self.active_tags):
            info = self.csv_manager.get_tag_info(item["clean"])
            if info:
                category = info.get("category", "unknown")
                subcategory = info.get("subcategory", "none")
            else:
                category = "unknown"
                subcategory = "none"

            display_category = "negative" if item.get("is_negative", False) else category

            badge = TagBadge(item["clean"], display_category, subcategory)
            badge.clicked.connect(lambda t, idx=i: self.on_tag_clicked(idx))
            badge.right_clicked.connect(self.rearrange_tags)
            self.flow_layout.addWidget(badge)

    def rearrange_tags(self):
        category_order = {
            "quality": 1, "rating": 2, "character": 3, "outfit": 4, 
            "pose": 5, "gesture": 6, "background": 7, "image composition": 8, 
            "camera": 9, "nsfw": 10, "unknown": 11, "lora": 12, "negative": 13
        }
        subcategory_order = {
            "quality": {"score": 1, "size": 2, "style": 3, "year": 4},
            "character": {"person count": 1, "name": 2, "eyes": 3, "hair": 4, "body": 5},
            "outfit": {"head": 1, "face": 2, "full body": 3, "upper body": 4, "low body": 5, "leg wear": 6, "accessories": 7}
        }

        def sort_key(item):
            clean_tag = item["clean"]
            info = self.csv_manager.get_tag_info(clean_tag)
            
            if info:
                cat = info.get("category", "unknown").lower()
                subcat = info.get("subcategory", "none").lower()
            else:
                cat = "unknown"
                subcat = "none"

            is_neg = item.get("is_negative", False) or cat == "negative"
            group_priority = 1 if is_neg else 0

            cat_priority = category_order.get(cat, 99)
            subcat_mapping = subcategory_order.get(cat, {})
            subcat_priority = subcat_mapping.get(subcat, 99)
            
            return (group_priority, cat_priority, subcat_priority, subcat, clean_tag)

        self.active_tags.sort(key=sort_key)
        self.display_tags()

    def clear_flow_layout(self):
        while self.flow_layout.count():
            item = self.flow_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def on_tag_clicked(self, index):
        item = self.active_tags[index]
        dialog = TagEditorDialog(self.csv_manager, item["clean"], item["raw"], self)
        if dialog.exec():
            if dialog.action_type == "delete":
                self.active_tags.pop(index)
            elif dialog.action_type == "weight":
                self.active_tags[index]["raw"] = dialog.new_raw_tag
                
            self.setup_completer()
            self.display_tags()

    def toggle_add_widget(self):
        if self.add_tag_widget.isHidden():
            self.add_tag_widget.show()
            self.new_tag_input.setFocus()
        else:
            self.add_tag_widget.hide()
            self.new_tag_input.clear()

    def add_new_tag(self):
        new_tag = self.new_tag_input.text().strip()
        if not new_tag:
            return

        current_raw_tags = [item["raw"] for item in self.active_tags]
        test_list = current_raw_tags + [new_tag]
        
        duplicates = find_duplicates(test_list)
        norm_new_tag = normalize_tag(new_tag)

        if norm_new_tag in duplicates:
            QMessageBox.warning(self, "Duplicate Warning", f"The tag '{new_tag}' is already in the prompt.")
            return

        self.active_tags.append({
            "raw": new_tag,
            "clean": norm_new_tag
        })
        
        self.new_tag_input.clear()
        self.display_tags()
    
    def add_tag_to_prompt(self, new_tag):
        if not new_tag:
            return

        current_raw_tags = [item["raw"] for item in self.active_tags]
        test_list = current_raw_tags + [new_tag]
        
        duplicates = find_duplicates(test_list)
        norm_new_tag = normalize_tag(new_tag)

        if norm_new_tag in duplicates:
            QMessageBox.warning(self, "Duplicate Warning", f"The tag '{new_tag}' is already in the prompt.")
            return

        self.active_tags.append({
            "raw": new_tag,
            "clean": norm_new_tag
        })
        
        self.display_tags()

    def export_prompt(self):
        pos_exports = []
        neg_exports = []

        for item in self.active_tags:
            info = self.csv_manager.get_tag_info(item["clean"])
            cat = info.get("category", "unknown") if info else "unknown"

            if item.get("is_negative", False) or cat == "negative":
                neg_exports.append(item["raw"])
            else:
                pos_exports.append(item["raw"])

        self.prompt_input.setPlainText(", ".join(pos_exports))
        self.negative_input.setPlainText(", ".join(neg_exports))

    def open_database_view(self):
        dialog = DatabaseViewDialog(self.csv_manager, self)
        dialog.exec()
        self.setup_completer()
        self.display_tags()