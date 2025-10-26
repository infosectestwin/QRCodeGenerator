import sys
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QTextEdit, QComboBox, QFileDialog, QMessageBox
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtCore import Qt
import re
from datetime import datetime
from qr_generator import QRGenerator

class QRLaunchApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QR Code Generator")
        self.setGeometry(300, 200, 400, 500)

        # UI
        self.input_field = QTextEdit()
        self.input_field.setPlaceholderText("Enter website, email, or phone...")
        self.input_field.setFixedHeight(80)

        self.style_box_label = QLabel("Please choose the style you like")
        self.style_box_label.setStyleSheet("font-size: 12px; font-weight: bold; margin: 0px;")
        self.style_box_label.setFixedHeight(20)
        self.style_box = QComboBox()
        self.style_box.addItems(["square", "round", "circle"])
        self.style_box.currentIndexChanged.connect(self.style_box_changed)

        # --- Upload logo section ---
        self.logo_label = QLabel("Please upload logo if needed")
        self.logo_label.setStyleSheet("font-size: 12px; font-weight: bold; margin: 0px;")
        self.logo_label.setFixedHeight(20)
        self.upload_btn = QPushButton("Upload Logo")
        self.upload_btn.clicked.connect(self.upload_logo)

        self.preview_label = QLabel("QR preview will appear here")
        self.preview_label.setStyleSheet("font-size: 12px; font-weight: bold; margin: 0px;")

        self.generate_button = QPushButton("Generate QR")
        self.save_button = QPushButton("Save as Image")
        self.save_button.setEnabled(False)

        layout = QVBoxLayout()
        layout.addWidget(self.input_field)
        layout.addWidget(self.style_box_label)
        layout.addWidget(self.style_box)
        layout.addWidget(self.logo_label)
        layout.addWidget(self.upload_btn)
        layout.addWidget(self.generate_button)
        layout.addWidget(self.preview_label)
        layout.addWidget(self.save_button)
        self.setLayout(layout)
        self.logo_path = None

        # Connections
        self.generate_button.clicked.connect(self.generate_qr)
        self.save_button.clicked.connect(self.save_qr)

        self.generated_img = None
    def validate_input(self, data):
        # --- 1. Check for URL / website ---
        url_pattern = re.compile(
            r"^(https?:\/\/)?([\w\-]+\.)+[\w\-]+(\/[\w\-._~:\/?#[\]@!$&'()*+,;=]*)?$",
            re.IGNORECASE
        )
        if url_pattern.match(data):
            # Normalize: ensure "https://" prefix
            if not data.startswith(("http://", "https://")):
                data = "https://" + data
            return True, data

        # --- 2. Check for Email ---
        email_pattern = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")
        if email_pattern.match(data):
            return True, f"mailto:{data}"

        # --- 3. Check for Phone number ---
        phone_pattern = re.compile(r"^\+?\d[\d\s\-]{6,}$")
        if phone_pattern.match(data):
            # Normalize: remove spaces and dashes
            normalized = "tel:" + re.sub(r"[\s\-]", "", data)
            return True, normalized

        # --- Invalid ---
        return False, data

    def upload_logo(self,):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Logo",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.ico)"
        )
        if file_path:
            self.logo_path = file_path
            self.logo_label.setText(f"Logo: {file_path.split('/')[-1]}")
        else:
            self.logo_label.setText("No logo uploaded")

    def generate_qr(self):
        data = self.input_field.toPlainText().strip()
        style = self.style_box.currentText()
        #QMessageBox.warning(self,style,style)
        if not data:
            QMessageBox.warning(self, "Error", "Please enter some data.")
            return
        valid, normalized_data = self.validate_input(data)
        if not valid:
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid URL, email address, or phone number.")
            return
        generator = QRGenerator(data, style)
        img = generator.generate_qr(logo_path=self.logo_path)
        self.generated_img = img

        qimage = self.pil_to_qimage(img)
        self.preview_label.setPixmap(QPixmap.fromImage(qimage).scaled(250, 250, Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        self.preview_label.repaint()
        self.save_button.setEnabled(True)

    def style_box_changed(self, new_style):
        #Called automatically when user selects a different style.
        self.generate_qr()

    def pil_to_qimage(self, pil_img):
        pil_img = pil_img.convert("RGBA")
        data = pil_img.tobytes("raw", "RGBA")
        return QImage(data, pil_img.width, pil_img.height, QImage.Format.Format_RGBA8888)

    def save_qr(self):
        if not self.generated_img:
            return
        file_defaultname = f"qr_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        file_path, _ = QFileDialog.getSaveFileName(self, "Save QR", file_defaultname, "PNG Files (*.png);;JPEG Files (*.jpg)")
        if file_path:
            self.generated_img.save(file_path)
            QMessageBox.information(self, "Saved", f"QR Code saved to:\n{file_path}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QRLaunchApp()
    window.show()
    sys.exit(app.exec())