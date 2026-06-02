import webbrowser
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QLabel, QScrollArea, QFrame, QMessageBox,
                               QStackedWidget, QTableWidget, QTableWidgetItem, 
                               QHeaderView, QLineEdit, QGridLayout, QSizePolicy)
from PySide6.QtCore import Qt

from core.categories import CATEGORIES

CATEGORY_EMOJIS = {
    "quality control": "⭐", "rating": "🔞", "style": "🎨", "character": "👤",
    "appearance": "💇", "face tags": "😊", "attire": "👗", "posture": "🧍",
    "gesture": "🤙", "backgrounds": "🌄", "location": "📍", "composition": "📐",
    "non-human": "🐾", "object": "📦", "general": "🗂️", "nsfw": "🔥",
    "lora": "💎", "unknown": "❓", "negative": "🚫"
}

ACCORDION_COLORS = {
    "quality control": "#2E7D32", "style": "#59D35B", "character": "#1565C0", "attire": "#6A1B9A",
    "gesture": "#E65100", "backgrounds": "#4E342E", "composition": "#00695C",
    "posture": "#AD1457", "rating": "#C62828", "lora": "#F57F17",
    "nsfw": "#B71C1C", "unknown": "#424242", "appearance": "#EB17A5", "location": "#036520", 
    "face tags": "#75B3DF", "non-human": "#E19418", "object":"#270B6E", "negative": "#000000"
}

SUBCATEGORY_ORDER = {
    "quality control": {"score": 1, "quality": 2, "size": 3},
    "style": {"format": 1, "year": 2, "art style": 3, "art years": 4, "aesthetics": 5, "atmosphere": 6, "techniques": 7, "light effect": 8},
    "character": {"person count": 1, "looks": 2, "body": 3, "race": 4, "occupation": 5},
    "appearance": {"eyes color": 1, "eyes focus": 2, "eyes tag": 3, "hair color": 4, "hair length": 5, "hair texture": 6, "hair style": 7, "hair front": 8, "hair parts": 9, "hair buns": 10, "braids": 11, "ears": 12, "mouth parts": 13},
    "face tags": {"face parts": 1, "emotion": 2, "smile": 3, "mouth": 4},
    "attire": {"fashion": 1, "styles": 2, "uniform": 3, "fullbody": 4, "tradition": 5, "headwears": 6, "eyewears": 7, "topwears": 8, "neck": 9, "bottomwears": 10, "legwears": 11, "footwear": 12, "hand": 13, "limb": 14, "accessories": 15, "skin exposure": 16},
    "posture": {"basic": 1, "body move": 2, "body pose": 3, "head pose": 4, "torso pose": 5, "arm pose": 6, "low body pose": 7, "knee location": 8, "foot position": 9},
    "composition": {"view angle": 1, "perspective": 2, "composition": 3, "lighting": 4, "border": 5, "frame shot": 6}
}

class TagRowWidget(QFrame):
    def __init__(self, tag_data, main_window, db_dialog):
        super().__init__()
        self.tag_data = tag_data
        self.main_window = main_window
        self.db_dialog = db_dialog
        self.setObjectName("TagRow")
        self.setStyleSheet("""
            QFrame#TagRow { background-color: #2D2D2D; border-radius: 6px; margin-bottom: 3px; }
            QFrame#TagRow:hover { background-color: #383838; }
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
        tag_label.setWordWrap(True)
        
        # เช็ค Favorite เพื่อแสดงผลสีทอง
        is_fav = str(tag_data.get("is_favorite", "False")).lower() == "true"
        if is_fav:
            tag_label.setStyleSheet("font-weight: bold; color: #FFD700; font-size: 14px;")
        else:
            tag_label.setStyleSheet("font-weight: bold; color: #FFFFFF; font-size: 14px;")
            
        layout.addWidget(tag_label, stretch=1)

        model_label = QLabel(tag_data.get("model", "all"))
        model_label.setFixedWidth(60)
        model_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        model_label.setStyleSheet("color: #888888; background-color: #1A1A1A; border-radius: 4px; padding: 3px; font-size: 11px;")
        layout.addWidget(model_label)

        info_btn = QPushButton("INFO")
        info_btn.setFixedSize(45, 26)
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
    def __init__(self, category_name, tags_data, main_window, db_dialog, bg_color):
        super().__init__()
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 10)
        self.layout.setSpacing(0)

        self.toggle_btn = QPushButton(f"▼  {category_name.upper()}")
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {bg_color};
                color: white; border: 1px solid #111111; border-radius: 6px;
                padding: 12px; font-size: 14px; font-weight: bold; text-align: left;
            }}
            QPushButton:hover {{ border: 1px solid #FFFFFF; }}
        """)
        self.toggle_btn.clicked.connect(self.toggle_content)
        self.layout.addWidget(self.toggle_btn)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(5, 5, 5, 5)
        self.content_layout.setSpacing(2)

        tags_data.sort(key=lambda x: (
            0 if str(x.get("is_favorite", "False")).lower() == "true" else 1,
            x.get("subcategory", ""),
            x.get("tag", "").lower()
        ))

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

class DatabaseViewWidget(QWidget):
    def __init__(self, csv_manager, parent=None):
        super().__init__(parent)
        self.csv_manager = csv_manager
        self.main_window = parent
        self.grouped_data = {}

        self.active_btn_style = "background-color: #9C27B0; color: white; padding: 6px 12px; font-weight: bold; border: 1px solid #9C27B0;"
        self.inactive_btn_style = "background-color: #2D2D2D; color: #888888; padding: 6px 12px; font-weight: bold; border: 1px solid #555555;"

        self.setObjectName("DatabaseViewWidget")
        self.setStyleSheet("""
            QWidget#DatabaseViewWidget { background-color: #1A1D24; border-left: 2px solid #2A2D3A; }
            QWidget { color: white; font-family: Arial; }
            QScrollArea { border: none; background-color: transparent; }
        """)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        # === Header ส่วนควบคุมใน Panel ย่อย ===
        header_layout = QHBoxLayout()
        title_label = QLabel("TAGS LIBRARY")
        title_label.setStyleSheet("font-size: 15px; font-weight: bold; color: white;")
        header_layout.addWidget(title_label)
        
        # -----------------------------------------------------
        # แก้ปัญหาที่ 2: เอาช่อง Search อันเป็นที่รักกลับคืนมา!
        # -----------------------------------------------------
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 ค้นหา Tags...")
        self.search_input.setStyleSheet("""
            QLineEdit { background-color: #2D2D2D; color: white; padding: 6px; 
            border: 1px solid #555555; border-radius: 4px; font-size: 13px; margin-left: 10px; margin-right: 10px;}
            QLineEdit:focus { border: 1px solid #9C27B0; }
        """)
        # ต่อ Signal ให้ไปกรองข้อมูลใน Table
        self.search_input.textChanged.connect(self.filter_table)
        header_layout.addWidget(self.search_input, stretch=1)

        self.reindex_btn = QPushButton("Reindex")
        self.reindex_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reindex_btn.setStyleSheet("""
            QPushButton { background-color: #607D8B; color: white; border-radius: 4px; 
            padding: 5px 10px; font-weight: bold; font-size: 11px; }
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
        self.btn_table.clicked.connect(lambda: self.switch_mode(2))

        switch_layout.addWidget(self.btn_modern)
        switch_layout.addWidget(self.btn_table)
        header_layout.addLayout(switch_layout)
        layout.addLayout(header_layout)

        # === Stacked Layout บรรจุหน้าย่อยภายใน Panel ===
        self.stacked_widget = QStackedWidget()
        layout.addWidget(self.stacked_widget)

        # ---- Page 0: Grid View ----
        self.page_grid = QWidget()
        grid_scroll = QScrollArea()
        grid_scroll.setWidgetResizable(True)
        grid_container = QWidget()
        self.layout_grid = QGridLayout(grid_container)
        self.layout_grid.setSpacing(10)
        self.layout_grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.setup_category_grid()
        grid_scroll.setWidget(grid_container)
        self.stacked_widget.addWidget(grid_scroll)

        # ---- Page 1: Accordion View ----
        self.page_accordion = QWidget()
        self.layout_accordion = QVBoxLayout(self.page_accordion)
        self.layout_accordion.setContentsMargins(0, 0, 0, 0)
        
        self.btn_back = QPushButton("⬅️ กลับไปหน้าหมวดหมู่หลัก")
        self.btn_back.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_back.setStyleSheet("""
            QPushButton { background-color: #424242; color: white; padding: 10px; 
            font-size: 13px; font-weight: bold; border-radius: 6px; text-align: left; }
            QPushButton:hover { background-color: #555555; }
        """)
        self.btn_back.clicked.connect(lambda: self.switch_mode(0))
        self.layout_accordion.addWidget(self.btn_back)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.accordion_container = QWidget()
        self.acc_inner_layout = QVBoxLayout(self.accordion_container)
        self.acc_inner_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll_area.setWidget(self.accordion_container)
        self.layout_accordion.addWidget(self.scroll_area)
        self.stacked_widget.addWidget(self.page_accordion)

        # ---- Page 2: Table View ----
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
            QTableWidget { background-color: #252525; color: white; gridline-color: #444444; border: 1px solid #555555; font-size: 12px; }
            QHeaderView::section { background-color: #333333; color: white; padding: 4px; font-weight: bold; border: 1px solid #555555; }
            QTableWidget::item:selected { background-color: #2196F3; }
        """)
        self.stacked_widget.addWidget(self.table_widget)

        self.load_data()

    def setup_category_grid(self):
        row, col = 0, 0
        max_cols = 3

        for cat_name, emoji in CATEGORY_EMOJIS.items():
            btn = QPushButton(f"{emoji}\n{cat_name.title()}")
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setMinimumHeight(75)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            bg_color = ACCORDION_COLORS.get(cat_name, "#424242")
            
            btn.setStyleSheet(f"""
                QPushButton {{
                    font-size: 12px; font-weight: bold; color: white;
                    background-color: {bg_color}; border-radius: 8px;
                }}
                QPushButton:hover {{ background-color: #555555; border: 1px solid white; }}
            """)
            btn.clicked.connect(lambda checked, c=cat_name: self.open_category(c))
            
            self.layout_grid.addWidget(btn, row, col)
            col += 1
            if col >= max_cols:
                col = 0
                row += 1

    def open_category(self, category_name):
        while self.acc_inner_layout.count():
            item = self.acc_inner_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        self.btn_back.setText(f"⬅️ กลับ ({category_name.title()})")
        bg_color = ACCORDION_COLORS.get(category_name, "#424242")

        tags_in_cat = self.grouped_data.get(category_name, [])
        sub_dict = {}
        for tag_info in tags_in_cat:
            raw_sub = tag_info.get("subcategory", "none").strip()
            if not raw_sub: raw_sub = "none"
            sub_key = raw_sub.lower()

            if sub_key not in sub_dict:
                sub_dict[sub_key] = []
            sub_dict[sub_key].append(tag_info)

        if not sub_dict:
            no_data = QLabel("ไม่มีข้อมูลในหมวดหมู่นี้")
            no_data.setStyleSheet("color: gray; font-size: 13px;")
            no_data.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.acc_inner_layout.addWidget(no_data)
        else:
            cat_key = category_name.lower().strip()
            order_map = SUBCATEGORY_ORDER.get(cat_key, {})

            def sort_sub(sub_name):
                priority = order_map.get(sub_name.lower(), 99)
                return (priority, sub_name.lower())

            for sub_name in sorted(sub_dict.keys(), key=sort_sub):
                display_name = sub_name.upper()
                
                # --- จัดเรียง Tag ภายในให้ Favorite ขึ้นก่อน! ---
                tags_in_cat = sub_dict[sub_name]
                tags_in_cat.sort(key=lambda x: (
                    0 if x.get("is_favorite") == "True" else 1, # Favorite (0) ขึ้นก่อน
                    x.get("tag", "").lower()                    # ตามด้วยตัวอักษร
                ))
                
                section = AccordionSection(display_name, tags_in_cat, self.main_window, self, bg_color)
                self.acc_inner_layout.addWidget(section)

        self.stacked_widget.setCurrentIndex(1)

    def switch_mode(self, index):
        self.stacked_widget.setCurrentIndex(index)
        if index in [0, 1]:
            self.btn_modern.setStyleSheet(self.active_btn_style + "border-top-left-radius: 4px; border-bottom-left-radius: 4px;")
            self.btn_table.setStyleSheet(self.inactive_btn_style + "border-top-right-radius: 4px; border-bottom-right-radius: 4px;")
        elif index == 2:
            self.btn_modern.setStyleSheet(self.inactive_btn_style + "border-top-left-radius: 4px; border-bottom-left-radius: 4px;")
            self.btn_table.setStyleSheet(self.active_btn_style + "border-top-right-radius: 4px; border-bottom-right-radius: 4px;")

    def filter_table(self, search_text):
        if search_text and self.stacked_widget.currentIndex() != 2:
            self.switch_mode(2)
            
        for row in range(self.table_widget.rowCount()):
            tag_item = self.table_widget.item(row, 1)
            if tag_item and search_text in tag_item.text().lower():
                self.table_widget.setRowHidden(row, False)
            else:
                self.table_widget.setRowHidden(row, True)

    def load_data(self):
        tags_list = sorted(self.csv_manager.tags_db.values(), key=lambda x: int(x['id']))
        self.grouped_data.clear()
        for tag_info in tags_list:
            cat = tag_info.get("category", "unknown").lower().strip()
            if cat not in self.grouped_data:
                self.grouped_data[cat] = []
            self.grouped_data[cat].append(tag_info)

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