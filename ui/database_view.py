import webbrowser
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                               QLabel, QScrollArea, QWidget, QFrame, QMessageBox,
                               QStackedWidget, QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit)
from PySide6.QtCore import Qt

from core.categories import CATEGORIES

ACCORDION_COLORS = {
    "quality": "#2E7D32",
    "character": "#1565C0",
    "outfit": "#6A1B9A",
    "gesture": "#E65100",
    "background": "#4E342E",
    "camera": "#37474F",
    "image composition": "#00695C",
    "pose": "#AD1457",
    "rating": "#C62828",
    "lora": "#F57F17",
    "nsfw": "#B71C1C",
    "unknown": "#424242"
}

class TagRowWidget(QFrame):
    def __init__(self, tag_data, main_window, db_dialog):
        super().__init__()
        self.tag_data = tag_data
        self.main_window = main_window
        self.db_dialog = db_dialog

        self.setObjectName("TagRow")
        self.setStyleSheet("""
            QFrame#TagRow {
                background-color: #2D2D2D;
                border-radius: 6px;
                margin-bottom: 3px;
            }
            QFrame#TagRow:hover {
                background-color: #383838;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(12)

        add_btn = QPushButton("+")
        add_btn.setFixedSize(26, 26)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet("background-color: #4CAF50; color: white; border-radius: 4px; font-weight: bold; font-size: 14px;")
        add_btn.clicked.connect(self.add_to_prompt)
        layout.addWidget(add_btn)

        tag_label = QLabel(tag_data.get("tag", ""))
        tag_label.setStyleSheet("font-weight: bold; color: #FFFFFF; font-size: 14px;")
        layout.addWidget(tag_label, stretch=1)

        sub_label = QLabel(tag_data.get("subcategory", "none"))
        sub_label.setFixedWidth(120)
        sub_label.setStyleSheet("color: #AAAAAA; font-size: 12px;")
        layout.addWidget(sub_label)

        model_label = QLabel(tag_data.get("model", "all"))
        model_label.setFixedWidth(70)
        model_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        model_label.setStyleSheet("color: #888888; background-color: #1A1A1A; border-radius: 4px; padding: 3px; font-size: 11px;")
        layout.addWidget(model_label)

        info_btn = QPushButton("INFO")
        info_btn.setFixedSize(50, 26)
        info_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        info_btn.setStyleSheet("background-color: #2196F3; color: white; border-radius: 4px; font-weight: bold; font-size: 11px;")
        info_btn.clicked.connect(self.open_info)
        layout.addWidget(info_btn)

        del_btn = QPushButton("DEL")
        del_btn.setFixedSize(40, 26)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet("background-color: #F44336; color: white; border-radius: 4px; font-weight: bold; font-size: 11px;")
        del_btn.clicked.connect(self.delete_tag)
        layout.addWidget(del_btn)

    def add_to_prompt(self):
        if hasattr(self.main_window, 'add_tag_to_prompt'):
            self.main_window.add_tag_to_prompt(self.tag_data.get("tag", ""))

    def open_info(self):
        tag_name = self.tag_data.get("tag", "").replace(" ", "_")
        url = f"https://danbooru.donmai.us/wiki_pages/{tag_name}"
        webbrowser.open(url)

    def delete_tag(self):
        reply = QMessageBox.question(
            self, "Confirm Deletion",
            f"Delete '{self.tag_data.get('tag', '')}' from database?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db_dialog.csv_manager.delete_tag(self.tag_data.get("tag", ""))
            self.deleteLater()

class AccordionSection(QWidget):
    def __init__(self, category_name, tags_data, main_window, db_dialog):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 10)
        self.layout.setSpacing(0)

        bg_color = ACCORDION_COLORS.get(category_name.lower(), ACCORDION_COLORS["unknown"])

        self.toggle_btn = QPushButton(f"▼  {category_name.upper()}")
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_color};
                color: white;
                border: 1px solid #111111;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
                font-weight: bold;
                text-align: left;
            }}
            QPushButton:hover {{ border: 1px solid #FFFFFF; }}
        """)
        self.toggle_btn.clicked.connect(self.toggle_content)
        self.layout.addWidget(self.toggle_btn)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(5, 5, 5, 5)
        self.content_layout.setSpacing(2)

        tags_data.sort(key=lambda x: (x.get("subcategory", ""), x.get("tag", "")))

        for tag_info in tags_data:
            row = TagRowWidget(tag_info, main_window, db_dialog)
            self.content_layout.addWidget(row)

        self.content_widget.setVisible(False)
        self.layout.addWidget(self.content_widget)

        self.is_expanded = False

    def toggle_content(self):
        self.is_expanded = not self.is_expanded
        self.content_widget.setVisible(self.is_expanded)
        arrow = "▲" if self.is_expanded else "▼"
        cat_name = self.toggle_btn.text().split("  ")[1]
        self.toggle_btn.setText(f"{arrow}  {cat_name}")

class DatabaseViewDialog(QDialog):
    def __init__(self, csv_manager, parent=None):
        super().__init__(parent)
        self.csv_manager = csv_manager
        self.main_window = parent

        self.active_btn_style = "background-color: #9C27B0; color: white; padding: 6px 15px; font-weight: bold; border: 1px solid #9C27B0;"
        self.inactive_btn_style = "background-color: #2D2D2D; color: #888888; padding: 6px 15px; font-weight: bold; border: 1px solid #555555;"

        self.setWindowTitle("Tag Database Manager")
        self.resize(850, 600)
        self.setStyleSheet("""
            QDialog { background-color: #1E1E1E; color: white; font-family: Arial; }
            QScrollArea { border: none; background-color: transparent; }
        """)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        header_layout = QHBoxLayout()
        title_label = QLabel("TAGS LIBRARY")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search tag...")
        self.search_input.setFixedWidth(200)
        self.search_input.setStyleSheet("""
            QLineEdit { background-color: #2D2D2D; color: white; padding: 6px; 
            border: 1px solid #555555; border-radius: 4px; font-size: 13px; margin-right: 15px; }
            QLineEdit:focus { border: 1px solid #9C27B0; }
        """)
        self.search_input.textChanged.connect(self.filter_table)
        self.search_input.hide()
        header_layout.addWidget(self.search_input)

        self.reindex_btn = QPushButton("Reindex IDs")
        self.reindex_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reindex_btn.setStyleSheet("""
            QPushButton { background-color: #607D8B; color: white; border-radius: 4px; 
            padding: 8px 15px; font-weight: bold; font-size: 13px; margin-right: 10px; }
            QPushButton:hover { background-color: #546E7A; }
        """)
        self.reindex_btn.clicked.connect(self.run_reindex)
        header_layout.addWidget(self.reindex_btn)

        switch_layout = QHBoxLayout()
        switch_layout.setSpacing(0)        

        self.btn_modern = QPushButton("Modern")
        self.btn_modern.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_modern.setStyleSheet(self.active_btn_style + "border-top-left-radius: 4px; border-bottom-left-radius: 4px;")
        self.btn_modern.clicked.connect(lambda: self.switch_mode(0))

        self.btn_table = QPushButton("Table")
        self.btn_table.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_table.setStyleSheet(self.inactive_btn_style + "border-top-right-radius: 4px; border-bottom-right-radius: 4px;")
        self.btn_table.clicked.connect(lambda: self.switch_mode(1))

        switch_layout.addWidget(self.btn_modern)
        switch_layout.addWidget(self.btn_table)
        header_layout.addLayout(switch_layout)

        layout.addLayout(header_layout)

        self.stacked_widget = QStackedWidget()

        self.accordion_container = QWidget()
        acc_layout = QVBoxLayout(self.accordion_container)
        acc_layout.setContentsMargins(0, 10, 0, 0)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(5)
        
        scroll_area.setWidget(self.scroll_content)
        acc_layout.addWidget(scroll_area)
        self.stacked_widget.addWidget(self.accordion_container)

        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(5)
        self.table_widget.setHorizontalHeaderLabels(["ID", "Tag Name", "Category", "Subcategory", "Model"])
        self.table_widget.verticalHeader().setVisible(False)
        self.table_widget.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table_widget.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table_widget.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)

        self.table_widget.setStyleSheet("""
            QTableWidget { background-color: #252525; color: white; gridline-color: #444444; border: 1px solid #555555; }
            QHeaderView::section { background-color: #333333; color: white; padding: 5px; font-weight: bold; border: 1px solid #555555; }
            QTableWidget::item:selected { background-color: #2196F3; }
        """)
        self.stacked_widget.addWidget(self.table_widget)

        layout.addWidget(self.stacked_widget)
        self.load_data()

    def switch_mode(self, index):
        self.stacked_widget.setCurrentIndex(index)
        if index == 0:
            self.btn_modern.setStyleSheet(self.active_btn_style + "border-top-left-radius: 4px; border-bottom-left-radius: 4px;")
            self.btn_table.setStyleSheet(self.inactive_btn_style + "border-top-right-radius: 4px; border-bottom-right-radius: 4px;")
            self.search_input.hide()
        else:
            self.btn_modern.setStyleSheet(self.inactive_btn_style + "border-top-left-radius: 4px; border-bottom-left-radius: 4px;")
            self.btn_table.setStyleSheet(self.active_btn_style + "border-top-right-radius: 4px; border-bottom-right-radius: 4px;")
            self.search_input.show()
            self.search_input.clear()

    def filter_table(self, text):
        search_text = text.lower()
        for row in range(self.table_widget.rowCount()):
            tag_item = self.table_widget.item(row, 1)
            if tag_item and search_text in tag_item.text().lower():
                self.table_widget.setRowHidden(row, False)
            else:
                self.table_widget.setRowHidden(row, True)

    def load_data(self):
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        categories_dict = {}
        tags_list = sorted(self.csv_manager.tags_db.values(), key=lambda x: int(x['id']))

        for tag_info in tags_list:
            cat = tag_info.get("category", "unknown")
            if cat not in categories_dict:
                categories_dict[cat] = []
            categories_dict[cat].append(tag_info)

        sorted_cats = [c for c in CATEGORIES if c in categories_dict]
        for c in sorted(categories_dict.keys()):
            if c not in sorted_cats:
                sorted_cats.append(c)

        for cat in sorted_cats:
            section = AccordionSection(cat, categories_dict[cat], self.main_window, self)
            self.scroll_layout.addWidget(section)
        
        self.scroll_layout.addStretch()

        self.table_widget.setRowCount(len(tags_list))
        for row_idx, row_data in enumerate(tags_list):
            id_item = QTableWidgetItem(str(row_data.get("id", "")))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_widget.setItem(row_idx, 0, id_item)
            self.table_widget.setItem(row_idx, 1, QTableWidgetItem(row_data.get("tag", "")))
            self.table_widget.setItem(row_idx, 2, QTableWidgetItem(row_data.get("category", "")))
            self.table_widget.setItem(row_idx, 3, QTableWidgetItem(row_data.get("subcategory", "")))
            self.table_widget.setItem(row_idx, 4, QTableWidgetItem(row_data.get("model", "")))
    
    def run_reindex(self):
        reply = QMessageBox.question(
            self, "Confirm Reindex",
            "This will reset all IDs in the database sequentially from 1.\nDo you want to proceed?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.csv_manager.reindex_ids()
            self.load_data()
            QMessageBox.information(self, "Success", "Database IDs have been reindexed.")