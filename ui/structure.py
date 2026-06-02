from PySide6.QtWidgets import (QDialog, QVBoxLayout, QScrollArea, QWidget, 
                               QLabel, QPushButton, QFrame)
from PySide6.QtCore import Qt
from ui.flow_layout import FlowLayout 

STRUCTURE_GROUPS = {
    "Quality": ["Quality Control", "Rating"],
    "Character": ["Character", "Appearance", "Face Tags", "Attire", "Posture", "Gesture"],
    "Backgrounds": ["Backgrounds", "Location"],
    "Image Composition": ["Style", "Composition"],
    "Lora": ["Lora"],
    "Negative": ["Negative"]
}

GROUP_COLORS = {
    "Quality": "#FFD700",         
    "Character": "#FF69B4",       
    "Backgrounds": "#4CAF50",      
    "Image Composition": "#2196F3",
    "Lora": "#9C27B0",            
    "Negative": "#F44336"         
}

class ImagePromptStructureDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent_window = parent
        self.setWindowTitle("Image Prompt Structure")
        self.resize(750, 650)
        self.setStyleSheet("QDialog { background-color: #1E1E1E; }")

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(15, 15, 15, 15)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("""
            QScrollArea { border: none; background-color: transparent; }
            QScrollBar:vertical { background: #2A2A2A; width: 10px; }
            QScrollBar::handle:vertical { background: #555555; border-radius: 5px; }
            QScrollBar::handle:vertical:hover { background: #777777; }
        """)
        self.main_layout.addWidget(self.scroll)

        self.scroll_widget = QWidget()
        self.scroll_widget.setStyleSheet("background-color: transparent;")
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setSpacing(15)
        self.scroll_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.scroll_widget)

        self.refresh_ui()

    def refresh_ui(self):
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        categorized_tags = {k: [] for k in STRUCTURE_GROUPS.keys()}
        
        if hasattr(self.parent_window, 'active_tags'):
            for item in self.parent_window.active_tags:
                clean_tag = item["clean"]
                raw_tag = item["raw"] 
                
                info = self.parent_window.csv_manager.get_tag_info(clean_tag)
                
                if info:
                    cat = info.get("category", "unknown").lower().strip()
                else:
                    cat = "unknown"

                is_neg = item.get("is_negative", False) or cat == "negative"
                
                if is_neg:
                    categorized_tags["Negative"].append(raw_tag)
                else:
                    found_group = None
                    for group_name, allowed_categories in STRUCTURE_GROUPS.items():
                        if group_name == "Negative": continue
                        
                        if any(cat == ac.lower().strip() for ac in allowed_categories):
                            found_group = group_name
                            break
                            
                    if found_group:
                        categorized_tags[found_group].append(raw_tag)

        #UI 
        for group_name, tags in categorized_tags.items():
            self.create_group_section(group_name, tags)

    def create_group_section(self, group_name, tags):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: #252525;
                border: 1px solid #333333;
                border-radius: 8px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(15, 15, 15, 15)

        color = GROUP_COLORS.get(group_name, "#FFFFFF")
        header = QLabel(f"✦ {group_name}")
        header.setStyleSheet(f"color: {color}; font-size: 16px; font-weight: bold; border: none;")
        layout.addWidget(header)

        flow_widget = QWidget()
        flow_widget.setStyleSheet("border: none; background: transparent;")
        flow_layout = FlowLayout(flow_widget)
        
        if not tags:
            if group_name == "Lora":
                pass 
            elif group_name == "Character":
                empty_label = QLabel("( nobody here )")
                empty_label.setStyleSheet("color: #666666; font-style: italic; font-size: 13px; border: none;")
                flow_layout.addWidget(empty_label)
            else:
                template_btn = QPushButton("[+ Template ]")
                template_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                template_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #1E3B22; color: #81C784;
                        border: 1px dashed #4CAF50; border-radius: 12px;
                        padding: 6px 14px; font-size: 13px; font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #2E5B32; border: 1px solid #A5D6A7; color: #FFFFFF;
                    }
                """)
                template_btn.clicked.connect(lambda checked=False, g=group_name: self.add_template_tags(g))
                flow_layout.addWidget(template_btn)
        else:
            for tag in tags:
                btn = QPushButton(tag)
                btn.setCursor(Qt.CursorShape.PointingHandCursor)
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: #303030; color: #E0E0E0;
                        border: 1px solid {color}; border-radius: 12px;
                        padding: 6px 14px; font-size: 13px;
                    }}
                    QPushButton:hover {{
                        background-color: #4A1414; border: 1px solid #FF5252;
                        color: #FF5252; text-decoration: line-through;
                    }}
                """)
                btn.clicked.connect(lambda checked=False, t=tag: self.remove_tag(t))
                flow_layout.addWidget(btn)

        layout.addWidget(flow_widget)
        self.scroll_layout.addWidget(frame)

    def add_template_tags(self, group_name):
        templates = {
            "Quality": "masterpiece, best quality, amazing quality",
            "Negative": "bad quality, worst quality, worst detail, sketch, censor",
            "Backgrounds": "random background, detailed background",
            "Image Composition": "dutch angle, portrait"
        }
        
        tags_to_add = templates.get(group_name, "")
        if not tags_to_add:
            return
        
        if group_name == "Negative":
            for neg_box_name in ['negative_input', 'negative_prompt_input', 'neg_prompt']:
                if hasattr(self.parent_window, neg_box_name):
                    neg_box = getattr(self.parent_window, neg_box_name)
                    current_text = neg_box.toPlainText().strip()
                    
                    if current_text:
                        if not current_text.endswith(","):
                            current_text += ", "
                        neg_box.setPlainText(current_text + tags_to_add + ",")
                    else:
                        neg_box.setPlainText(tags_to_add + ",")
                    break
        else:
            if hasattr(self.parent_window, 'prompt_input'):
                current_text = self.parent_window.prompt_input.toPlainText().strip()
                
                if current_text:
                    if not current_text.endswith(","):
                        current_text += ", "
                    self.parent_window.prompt_input.setPlainText(current_text + tags_to_add + ",")
                else:
                    self.parent_window.prompt_input.setPlainText(tags_to_add + ",")

        if hasattr(self.parent_window, 'process_prompt'):
            self.parent_window.process_prompt()
            
        self.refresh_ui()

    def remove_tag(self, tag_to_remove):

        if hasattr(self.parent_window, 'prompt_input'):
            text = self.parent_window.prompt_input.toPlainText()
            tags = [t.strip() for t in text.split(",")]
            if tag_to_remove in tags:
                tags.remove(tag_to_remove)
                self.parent_window.prompt_input.setPlainText(", ".join(tags) + ("," if tags else ""))

        for neg_box_name in ['negative_input', 'negative_prompt_input', 'neg_prompt']:
            if hasattr(self.parent_window, neg_box_name):
                neg_box = getattr(self.parent_window, neg_box_name)
                text = neg_box.toPlainText()
                tags = [t.strip() for t in text.split(",")]
                if tag_to_remove in tags:
                    tags.remove(tag_to_remove)
                    neg_box.setPlainText(", ".join(tags) + ("," if tags else ""))
                    break

        if hasattr(self.parent_window, 'process_prompt'):
            self.parent_window.process_prompt()
            
        self.refresh_ui()