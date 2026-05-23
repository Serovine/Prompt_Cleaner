from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QScrollArea, QLabel,
                               QLineEdit, QMessageBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from core.csv_manager import CSVManager
from ui.tag_badge import TagBadge
from ui.flow_layout import FlowLayout
from ui.tag_editor_dialog import TagEditorDialog
from ui.prompt_input import PromptInput

from core.parser import parse_prompt, count_tags
from core.duplicate_checker import find_duplicates
from core.normalizer import normalize_tag

import os
import sys

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Prompt Cleaner")
        self.resize(1000, 700)
        self.setStyleSheet("background-color: #1E1E1E; color: white;")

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

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        input_label = QLabel("Prompt Input")
        input_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #CCCCCC;")
        main_layout.addWidget(input_label)

        self.prompt_input = PromptInput()
        main_layout.addWidget(self.prompt_input)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        
        self.check_btn = QPushButton("PROCESS")
        self.check_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.check_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                border-radius: 6px; 
                padding: 12px; 
                font-weight: bold; 
                font-size: 13px;
            }
            QPushButton:hover { background-color: #45A049; }
        """)
        self.check_btn.clicked.connect(self.process_prompt)

        self.export_btn = QPushButton("EXPORT")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3; 
                color: white; 
                border-radius: 6px; 
                padding: 12px; 
                font-weight: bold; 
                font-size: 13px;
            }
            QPushButton:hover { background-color: #1E88E5; }
        """)
        self.export_btn.clicked.connect(self.export_prompt)

        btn_layout.addWidget(self.check_btn)
        btn_layout.addWidget(self.export_btn)
        main_layout.addLayout(btn_layout)

        header_layout = QHBoxLayout()
        
        self.tag_count_label = QLabel("Tag Count : 0")
        self.tag_count_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #CCCCCC;")
        header_layout.addWidget(self.tag_count_label)
        
        header_layout.addStretch()
        
        self.show_add_btn = QPushButton("Add Tag")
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
        raw_tags = parse_prompt(raw_text)
        
        duplicates = find_duplicates(raw_tags)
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
                self.active_tags.append({
                    "raw": tag_str,
                    "clean": clean_tag
                })
                seen_tags.add(clean_tag)

        self.display_tags()

    def display_tags(self):
        self.clear_flow_layout()

        current_raw_tags = [item["raw"] for item in self.active_tags]
        total_count = count_tags(current_raw_tags)
        self.tag_count_label.setText(f"Tag Count : {total_count}")

        for i, item in enumerate(self.active_tags):
            info = self.csv_manager.get_tag_info(item["clean"])
            category = info['category'] if info else "unknown"

            badge = TagBadge(item["clean"], category)
            badge.clicked.connect(lambda t, idx=i: self.on_tag_clicked(idx))
            self.flow_layout.addWidget(badge)

    def clear_flow_layout(self):
        while self.flow_layout.count():
            item = self.flow_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    def on_tag_clicked(self, index):
        item = self.active_tags[index]
        dialog = TagEditorDialog(self.csv_manager, item["clean"], self)
        if dialog.exec():
            if dialog.action_type == "delete":
                self.active_tags.pop(index)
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

    def export_prompt(self):
        exported_text = ", ".join([item["raw"] for item in self.active_tags])
        self.prompt_input.setPlainText(exported_text)