import os
import shutil
from PySide6.QtWidgets import (QApplication, QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QListWidget, QMessageBox, 
                               QFileDialog, QFormLayout)
from PySide6.QtCore import Qt, Signal, QUrl
from PySide6.QtGui import QPixmap, QDragEnterEvent, QDropEvent, QDesktopServices

BACKUP_DIR = os.path.join("data", "backup")

class DropImageLabel(QLabel):
    image_dropped = Signal(str)

    def __init__(self):
        super().__init__("📥 Drag & Drop Image Here\n(or Click to Browse)")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedSize(250, 250)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #555555; border-radius: 10px;
                background-color: #1E1E1E; color: #888888; font-weight: bold; font-size: 14px;
            }
            QLabel:hover { border: 2px dashed #4CAF50; background-color: #252525; color: white; }
        """)
        self.setAcceptDrops(True)
        self.image_path = None
        self.clipboard_pixmap = None

    def mousePressEvent(self, event):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.set_image(file_path)

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg')):
                self.set_image(file_path)

    def set_image(self, file_path):
        self.image_path = file_path
        self.clipboard_pixmap = None
        pixmap = QPixmap(file_path)
        self.setPixmap(pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.setStyleSheet("border: 2px solid #4CAF50; border-radius: 10px; background-color: black;")
        self.image_dropped.emit(file_path)

    def set_pasted_pixmap(self, pixmap):
        self.image_path = None
        self.clipboard_pixmap = pixmap
        self.setPixmap(pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        self.setStyleSheet("border: 2px solid #FF9800; border-radius: 10px; background-color: black;")


class SavePresetDialog(QDialog):
    def __init__(self, pos_text, neg_text, parent=None):
        super().__init__(parent)
        self.pos_text = pos_text
        self.neg_text = neg_text
        self.setWindowTitle("Save Preset")
        self.resize(350, 600)
        self.setStyleSheet("QDialog { background-color: #252525; color: white; }")
        
        os.makedirs(BACKUP_DIR, exist_ok=True)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        layout.addWidget(QLabel("Preset Name:", styleSheet="font-weight: bold; color: white;"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. realistic_portrait")
        self.name_input.setStyleSheet("background-color: #1E1E1E; border: 1px solid #555555; border-radius: 4px; padding: 8px; color: white;")
        layout.addWidget(self.name_input)

        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        input_style = "background-color: #1E1E1E; border: 1px solid #555555; border-radius: 4px; padding: 5px; color: white;"
        
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("e.g. WAI-illustrious v15")
        self.model_input.setStyleSheet(input_style)
        
        self.steps_input = QLineEdit()
        self.steps_input.setPlaceholderText("e.g. 25")
        self.steps_input.setStyleSheet(input_style)
        
        self.cfg_input = QLineEdit()
        self.cfg_input.setPlaceholderText("e.g. 7")
        self.cfg_input.setStyleSheet(input_style)

        form_layout.addRow(QLabel("Model:", styleSheet="color: #AAAAAA;"), self.model_input)
        form_layout.addRow(QLabel("Steps:", styleSheet="color: #AAAAAA;"), self.steps_input)
        form_layout.addRow(QLabel("CFG Scale:", styleSheet="color: #AAAAAA;"), self.cfg_input)
        layout.addLayout(form_layout)

        layout.addWidget(QLabel("Preview Image (Optional):", styleSheet="font-weight: bold; color: white; margin-top: 10px;"))

        img_layout = QVBoxLayout()
        img_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_layout.setSpacing(5)

        self.drop_label = DropImageLabel()
        layout.addWidget(self.drop_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.paste_btn = QPushButton("📋 Paste from Clipboard")
        self.paste_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.paste_btn.setFixedWidth(250)
        self.paste_btn.setStyleSheet("""
            QPushButton { background-color: #FF9800; color: white; border-radius: 4px; padding: 6px; font-weight: bold; }
            QPushButton:hover { background-color: #FFA726; }
        """)
        self.paste_btn.clicked.connect(self.paste_image_from_clipboard)
        img_layout.addWidget(self.paste_btn)
        
        layout.addLayout(img_layout)

        self.save_btn = QPushButton("SAVE PRESET")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; border-radius: 4px; padding: 10px; font-weight: bold; } QPushButton:hover { background-color: #45A049; }")
        self.save_btn.clicked.connect(self.save_data)
        layout.addWidget(self.save_btn)

    def paste_image_from_clipboard(self):
        clipboard = QApplication.clipboard()
        mime_data = clipboard.mimeData()
        
        if mime_data.hasImage():
            pixmap = clipboard.pixmap()
            if not pixmap.isNull():
                self.drop_label.set_pasted_pixmap(pixmap)
        else:
            QMessageBox.information(self, "No Image", "No image found in clipboard!")

    def save_data(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Please enter a preset name.")
            return

        txt_path = os.path.join(BACKUP_DIR, f"{name}.txt")

        if os.path.exists(txt_path):
            reply = QMessageBox.warning(
                self, "Confirm Overwrite",
                f"A preset named '{name}' already exists.\nDo you want to overwrite it?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return 

        meta_parts = []
        if self.model_input.text().strip(): meta_parts.append(f"Model: {self.model_input.text().strip()}")
        if self.steps_input.text().strip(): meta_parts.append(f"Steps: {self.steps_input.text().strip()}")
        if self.cfg_input.text().strip(): meta_parts.append(f"CFG: {self.cfg_input.text().strip()}")

        try:
            with open(txt_path, 'w', encoding='utf-8') as f:
                if meta_parts:
                    f.write("[METADATA]\n")
                    f.write("\n".join(meta_parts))
                    f.write("\n\n")
                f.write(f"[POSITIVE]\n{self.pos_text}\n\n[NEGATIVE]\n{self.neg_text}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save text file:\n{str(e)}")
            return

        if self.drop_label.image_path:
            ext = os.path.splitext(self.drop_label.image_path)[1]
            img_path = os.path.join(BACKUP_DIR, f"{name}{ext}")
            try:
                shutil.copy(self.drop_label.image_path, img_path)
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save image:\n{str(e)}")
                
        elif self.drop_label.clipboard_pixmap:
            img_path = os.path.join(BACKUP_DIR, f"{name}.jpg")
            try:
                self.drop_label.clipboard_pixmap.save(img_path, "JPG")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save pasted image:\n{str(e)}")

        QMessageBox.information(self, "Success", f"Preset '{name}' saved successfully!")
        self.accept()


class LoadPresetDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Load Preset")
        self.resize(650, 480)
        self.setStyleSheet("QDialog { background-color: #252525; color: white; }")
        self.loaded_pos = ""
        self.loaded_neg = ""
        
        os.makedirs(BACKUP_DIR, exist_ok=True)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)

        self.header_label = QLabel("Select a Preset")
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #4CAF50; padding-bottom: 10px;")
        main_layout.addWidget(self.header_label)

        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)

        left_layout = QVBoxLayout()
        self.img_preview = QLabel("No Image")
        self.img_preview.setFixedSize(250, 250)
        self.img_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.img_preview.setStyleSheet("border: 2px dashed #555555; border-radius: 10px; background-color: #1E1E1E; color: #888888;")
        left_layout.addWidget(self.img_preview)

        self.meta_label = QLabel("Settings:\n- None")
        self.meta_label.setStyleSheet("background-color: #1A1D24; color: #A0AABF; padding: 10px; border-radius: 6px; font-size: 12px; border: 1px solid #333;")
        self.meta_label.setWordWrap(True)
        left_layout.addWidget(self.meta_label)
        left_layout.addStretch()
        content_layout.addLayout(left_layout)

        right_layout = QVBoxLayout()
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget { background-color: #1E1E1E; border: 1px solid #555555; border-radius: 6px; padding: 5px; color: white; font-size: 14px; }
            QListWidget::item:selected { background-color: #2196F3; border-radius: 3px; }
        """)
        self.list_widget.itemSelectionChanged.connect(self.on_preset_selected)
        right_layout.addWidget(self.list_widget)

        self.open_folder_btn = QPushButton("📂 OPEN BACKUP FOLDER")
        self.open_folder_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.open_folder_btn.setStyleSheet("""
            QPushButton { background-color: #555555; color: white; border-radius: 4px; padding: 10px; font-weight: bold; font-size: 13px; margin-bottom: 5px; }
            QPushButton:hover { background-color: #666666; }
        """)
        self.open_folder_btn.clicked.connect(self.open_backup_folder)
        right_layout.addWidget(self.open_folder_btn)

        self.use_btn = QPushButton("USE PRESET")
        self.use_btn.setEnabled(False)
        self.use_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.use_btn.setStyleSheet("""
            QPushButton { background-color: #2196F3; color: white; border-radius: 4px; padding: 12px; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background-color: #1E88E5; }
            QPushButton:disabled { background-color: #555555; color: #888888; }
        """)
        self.use_btn.clicked.connect(self.load_preset)
        right_layout.addWidget(self.use_btn)

        content_layout.addLayout(right_layout)
        main_layout.addLayout(content_layout)

        self.populate_list()

    def open_backup_folder(self):
        abs_path = os.path.abspath(BACKUP_DIR)
        QDesktopServices.openUrl(QUrl.fromLocalFile(abs_path))

    def populate_list(self):
        self.list_widget.clear()
        for f in os.listdir(BACKUP_DIR):
            if f.endswith(".txt"):
                self.list_widget.addItem(f)

    def on_preset_selected(self):
        items = self.list_widget.selectedItems()
        if not items:
            return
        
        filename = items[0].text()
        self.header_label.setText(filename)
        self.use_btn.setEnabled(True)

        txt_path = os.path.join(BACKUP_DIR, filename)
        try:
            with open(txt_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            if "[METADATA]" in content:
                meta_block = content.split("[METADATA]")[1].split("[POSITIVE]")[0].strip()
                self.meta_label.setText(f"⚙️ Settings:\n{meta_block}")
            else:
                self.meta_label.setText("⚙️ Settings:\n- No data saved")
        except Exception:
            self.meta_label.setText("⚙️ Settings:\n- Error reading file")

        base_name = os.path.splitext(filename)[0]
        img_found = False
        for ext in ['.png', '.jpg', '.jpeg']:
            img_path = os.path.join(BACKUP_DIR, base_name + ext)
            if os.path.exists(img_path):
                pixmap = QPixmap(img_path)
                self.img_preview.setPixmap(pixmap.scaled(self.img_preview.size(), Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                self.img_preview.setStyleSheet("border: 2px solid #2196F3; border-radius: 10px; background-color: black;")
                img_found = True
                break
        
        if not img_found:
            self.img_preview.clear()
            self.img_preview.setText("No Image")
            self.img_preview.setStyleSheet("border: 2px dashed #555555; border-radius: 10px; background-color: #1E1E1E; color: #888888;")

    def load_preset(self):
        items = self.list_widget.selectedItems()
        if not items: return
        
        txt_path = os.path.join(BACKUP_DIR, items[0].text())
        try:
            with open(txt_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            if "[METADATA]" in content:
                content = content.split("[POSITIVE]")[1]
            else:
                if "[POSITIVE]" in content:
                    content = content.split("[POSITIVE]")[1]
                
            parts = content.split("[NEGATIVE]")
            self.loaded_pos = parts[0].strip()
            if len(parts) > 1:
                self.loaded_neg = parts[1].strip()
                
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load preset:\n{str(e)}")