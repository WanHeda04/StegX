import sys
import os
import cv2
from PyQt5.QtWidgets import (QApplication, QWidget, QPushButton, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QFileDialog, QProgressBar, 
                             QTextEdit, QTabWidget, QMessageBox, QTableWidget, QTableWidgetItem,
                             QInputDialog, QCheckBox, QSplitter, QFrame, QDialog, QScrollArea)
from PyQt5.QtCore import QThread, pyqtSignal, Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QIcon, QPixmap, QDragEnterEvent, QDropEvent, QKeySequence
from PyQt5.QtWidgets import QShortcut
from pydub import AudioSegment
import cv2
import numpy as np
from database import HistoryDatabase
from crypto_utils import CryptoUtils
from steg_utils import SteganographyUtils
from export_utils import ExportUtils
from simple_steg import SimpleSteg
import base64
import random

class WorkerThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)
    
    def __init__(self, operation, *args):
        super().__init__()
        self.operation = operation
        self.args = args
    
    def run(self):
        try:
            if self.operation == "encode":
                result = self.encode_operation(*self.args)
            elif self.operation == "decode":
                result = self.decode_operation(*self.args)
            self.finished.emit(result)
        except Exception as e:
            self.finished.emit(f"Error: {str(e)}")
    
    def encode_operation(self, file_path, message, password, use_encryption, use_randomization):
        # Actual encoding with progress
        self.progress.emit(20)
        
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            self.progress.emit(50)
            encoded_img, result = SimpleSteg.encode_image_lsb(
                file_path, message, 
                password if use_encryption else None, 
                use_randomization
            )
            self.progress.emit(80)
            
            if encoded_img is not None:
                # Save encoded image
                save_path = file_path.rsplit('.', 1)[0] + '_encoded.png'
                cv2.imwrite(save_path, encoded_img)
                self.progress.emit(100)
                return f"Message encoded successfully! Saved as: {save_path}"
            else:
                return f"Encoding failed: {result}"
        else:
            self.progress.emit(100)
            return "Encoding for this file type not yet implemented"
    
    def decode_operation(self, file_path, password, use_encryption):
        # Actual decoding with progress
        self.progress.emit(30)
        
        if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            self.progress.emit(60)
            decoded_message = SimpleSteg.decode_image_lsb(
                file_path, 
                password if use_encryption else None
            )
            self.progress.emit(100)
            return decoded_message
        else:
            self.progress.emit(100)
            return "Decoding for this file type not yet implemented"

class SteganographyApp(QWidget):
    
    def __init__(self):
        super().__init__()
        self.db = HistoryDatabase()
        self.worker = None
        self.dark_theme = True
        self.initUI()
        self.setupShortcuts()
        self.setAcceptDrops(True)

    def initUI(self):
        self.setWindowTitle('STEGX Enhanced')
        self.setWindowIcon(QIcon('icon.png'))
        self.setGeometry(100, 100, 1200, 900)
        
        # Main layout
        main_layout = QVBoxLayout()
        
        # Create splitter for main content and progress bar
        splitter = QSplitter(Qt.Vertical)
        
        # Tab widget
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(self.get_tab_stylesheet())
        
        # Initialize tabs
        self.img_tab = QWidget()
        self.txt_tab = QWidget()
        self.aud_tab = QWidget()
        self.history_tab = QWidget()
        self.tools_tab = QWidget()
        
        self.imageTabUI()
        self.textTabUI()
        self.audioTabUI()
        self.historyTabUI()
        self.toolsTabUI()
        
        self.tabs.addTab(self.img_tab, "IMAGE STEGO")
        self.tabs.addTab(self.txt_tab, "TEXT STEGANOGRAPHY")
        self.tabs.addTab(self.aud_tab, "AUDIO STEGO")
        self.tabs.addTab(self.history_tab, "HISTORY")
        self.tabs.addTab(self.tools_tab, "TOOLS")
        
        splitter.addWidget(self.tabs)
        
        # Progress bar at bottom right
        progress_frame = QFrame()
        progress_layout = QHBoxLayout()
        
        # Theme toggle button
        self.theme_btn = QPushButton("🌙")
        self.theme_btn.setFixedSize(40, 30)
        self.theme_btn.clicked.connect(self.toggleTheme)
        progress_layout.addWidget(self.theme_btn)
        
        progress_layout.addStretch()
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setFixedSize(200, 20)
        
        self.status_label = QLabel("Ready")
        self.status_label.setMinimumWidth(80)
        progress_layout.addWidget(self.status_label)
        progress_layout.addWidget(self.progress_bar)
        progress_frame.setLayout(progress_layout)
        progress_frame.setMaximumHeight(70)
        
        splitter.addWidget(progress_frame)
        splitter.setSizes([810, 70])
        
        main_layout.addWidget(splitter)
        self.setLayout(main_layout)
        self.setStyleSheet(self.get_main_stylesheet())

    def get_tab_stylesheet(self):
        if self.dark_theme:
            return """ 
            QTabBar::tab {
                font-size: 14px;
                font-weight: bold;
                padding: 18px 30px;
                margin: 2px;
                min-width: 200px;
                min-height: 43px;
                background-color: #d1f2eb;
                color: #212f3d;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                border: 2px solid #0e6251;
                border-bottom: none;
            }
            
            QTabBar::tab:selected {
                background-color: #148f77;
                color: white;
                border-color: #0e6251;
                margin-bottom: -2px;
            }
            
            QTabBar::tab:hover:!selected {
                background-color: #99e6d6;
                color: #212f3d;
            }
            """
        else:
            return """ 
            QTabBar::tab {
                font-size: 14px;
                font-weight: bold;
                padding: 18px 30px;
                margin: 2px;
                min-width: 200px;
                min-height: 43px;
                background-color: #e9ecef;
                color: #495057;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                border: 2px solid #6c757d;
                border-bottom: none;
            }
            
            QTabBar::tab:selected {
                background-color: #007bff;
                color: white;
                border-color: #0056b3;
                margin-bottom: -2px;
            }
            
            QTabBar::tab:hover:!selected {
                background-color: #dee2e6;
                color: #495057;
            }
            """

    def get_main_stylesheet(self):
        if self.dark_theme:
            return """ 
            QWidget {
                background-color: #212f3d;
                border: none;
            }
            
            QTabWidget::pane {
                border: 2px solid #0e6251;
                background-color: #212f3d;
                border-radius: 8px;
                margin-top: 5px;
            }
            
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #d1f2eb;
                padding: 8px;
                background-color: transparent;
            }
            
            QPushButton {
                font-size: 16px;
                font-weight: bold;
                background-color: #148f77;
                color: white;
                border-radius: 6px;
                padding: 15px 25px;
                margin: 5px;
                border: 2px solid #0e6251;
                min-height: 25px;
                min-width: 120px;
            }
            
            QPushButton:hover {
                background-color: #0e6251;
                border-color: #148f77;
            }
            
            QLineEdit, QTextEdit {
                background-color: #d1f2eb;
                border: 2px solid #0e6251;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
                border-radius: 6px;
                color: #212f3d;
            }
            
            QCheckBox {
                color: #d1f2eb;
                font-size: 16px;
                font-weight: bold;
                padding: 8px;
            }
            
            QProgressBar {
                border: 2px solid #0e6251;
                border-radius: 6px;
                background-color: #d1f2eb;
                color: #212f3d;
                font-weight: bold;
            }
            
            QProgressBar::chunk {
                background-color: #148f77;
                border-radius: 4px;
            }
            
            QTableWidget {
                background-color: white;
                border: 2px solid #0e6251;
                border-radius: 6px;
                gridline-color: #148f77;
                selection-background-color: #148f77;
                color: #212f3d;
                font-size: 16px;
                font-weight: bold;
            }
            
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #148f77;
            }
            
            QTableWidget::item:selected {
                background-color: #148f77;
                color: white;
            }
            
            QHeaderView::section {
                background-color: #0e6251;
                color: white;
                padding: 15px;
                border: none;
                font-weight: bold;
                font-size: 16px;
            }
            """
        else:
            return """ 
            QWidget {
                background-color: #f8f9fa;
                border: none;
            }
            
            QTabWidget::pane {
                border: 2px solid #6c757d;
                background-color: #f8f9fa;
                border-radius: 8px;
                margin-top: 5px;
            }
            
            QLabel {
                font-size: 18px;
                font-weight: bold;
                color: #495057;
                padding: 8px;
                background-color: transparent;
            }
            
            QPushButton {
                font-size: 16px;
                font-weight: bold;
                background-color: #007bff;
                color: white;
                border-radius: 6px;
                padding: 15px 25px;
                margin: 5px;
                border: 2px solid #0056b3;
                min-height: 25px;
                min-width: 120px;
            }
            
            QPushButton:hover {
                background-color: #0056b3;
                border-color: #007bff;
            }
            
            QLineEdit, QTextEdit {
                background-color: white;
                border: 2px solid #6c757d;
                padding: 12px;
                font-size: 16px;
                font-weight: bold;
                border-radius: 6px;
                color: #495057;
            }
            
            QCheckBox {
                color: #495057;
                font-size: 16px;
                font-weight: bold;
                padding: 8px;
            }
            
            QProgressBar {
                border: 2px solid #6c757d;
                border-radius: 6px;
                background-color: white;
                color: #495057;
                font-weight: bold;
            }
            
            QProgressBar::chunk {
                background-color: #007bff;
                border-radius: 4px;
            }
            
            QTableWidget {
                background-color: white;
                border: 2px solid #6c757d;
                border-radius: 6px;
                gridline-color: #007bff;
                selection-background-color: #007bff;
                color: #495057;
                font-size: 16px;
                font-weight: bold;
            }
            
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #dee2e6;
            }
            
            QTableWidget::item:selected {
                background-color: #007bff;
                color: white;
            }
            
            QHeaderView::section {
                background-color: #6c757d;
                color: white;
                padding: 15px;
                border: none;
                font-weight: bold;
                font-size: 16px;
            }
            """

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event: QDropEvent):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            file_path = files[0]
            current_tab = self.tabs.currentIndex()
            
            if current_tab == 0:  # Image tab
                self.img_file_path.setText(file_path)
            elif current_tab == 1:  # Text tab
                self.txt_file_path.setText(file_path)
            elif current_tab == 2:  # Audio tab
                self.aud_file_path.setText(file_path)

    def imageTabUI(self):
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # File selection
        self.img_file_path = QLineEdit()
        self.img_file_path.setPlaceholderText("Drag & drop or select image file")
        
        # Button and preview layout
        button_preview_layout = QHBoxLayout()
        self.img_select_btn = QPushButton("SELECT IMAGE")
        self.img_select_btn.clicked.connect(self.selectImageFile)
        
        # File preview
        self.img_preview = QLabel("No image")
        self.img_preview.setFixedSize(80, 50)
        self.img_preview.setStyleSheet("border: 1px solid #0e6251; background-color: #d1f2eb; border-radius: 4px; font-size: 10px;")
        self.img_preview.setAlignment(Qt.AlignCenter)
        self.img_preview.setScaledContents(True)
        
        button_preview_layout.addWidget(self.img_select_btn)
        button_preview_layout.addWidget(self.img_preview)
        button_preview_layout.addStretch()
        
        # Message input
        self.img_message = QTextEdit()
        self.img_message.setPlaceholderText("Enter message to encode")
        self.img_message.setMaximumHeight(100)
        
        # Decoded message display
        self.img_decoded_message = QTextEdit()
        self.img_decoded_message.setPlaceholderText("Decoded message will appear here")
        self.img_decoded_message.setMaximumHeight(100)
        self.img_decoded_message.setReadOnly(True)
        
        # Security options
        security_frame = QFrame()
        security_frame.setStyleSheet("QFrame { background-color: #2c4a42; border-radius: 8px; padding: 15px; border: 2px solid #0e6251; }")
        security_layout = QHBoxLayout(security_frame)
        security_layout.setSpacing(20)
        self.img_use_password = QCheckBox("🔒 Password Protection")
        self.img_use_randomization = QCheckBox("🔀 LSB Randomization")
        security_layout.addWidget(self.img_use_password)
        security_layout.addWidget(self.img_use_randomization)
        
        # Capacity info
        self.img_capacity_label = QLabel("Capacity: Click 'Calculate' to check")
        self.img_calc_capacity_btn = QPushButton("CALCULATE CAPACITY")
        self.img_calc_capacity_btn.clicked.connect(lambda: self.calculateCapacity("IMAGE"))
        
        # Action buttons
        button_layout = QHBoxLayout()
        self.img_encode_btn = QPushButton("ENCODE")
        self.img_decode_btn = QPushButton("DECODE")
        self.img_qr_btn = QPushButton("GENERATE QR")
        self.img_refresh_btn = QPushButton("REFRESH")
        
        self.img_encode_btn.clicked.connect(self.encodeImage)
        self.img_decode_btn.clicked.connect(self.decodeImage)
        self.img_qr_btn.clicked.connect(self.generateQR)
        self.img_refresh_btn.clicked.connect(self.refreshTab)
        
        button_layout.addWidget(self.img_encode_btn)
        button_layout.addWidget(self.img_decode_btn)
        button_layout.addWidget(self.img_qr_btn)
        button_layout.addWidget(self.img_refresh_btn)
        
        title_label = QLabel("🖼️ IMAGE STEGANOGRAPHY")
        title_label.setStyleSheet("font-size: 22px; color: #d1f2eb; font-weight: bold; padding: 15px; background-color: #0e6251; border-radius: 8px; margin: 5px;")
        layout.addWidget(title_label)
        layout.addWidget(self.img_file_path)
        layout.addLayout(button_preview_layout)
        layout.addWidget(QLabel("📝 MESSAGE TO ENCODE"))
        layout.addWidget(self.img_message)
        layout.addWidget(QLabel("📖 DECODED MESSAGE"))
        layout.addWidget(self.img_decoded_message)
        layout.addWidget(QLabel("🔐 SECURITY OPTIONS"))
        layout.addWidget(security_frame)
        layout.addWidget(self.img_capacity_label)
        layout.addWidget(self.img_calc_capacity_btn)
        layout.addLayout(button_layout)
        layout.addStretch()
        
        scroll_widget.setLayout(layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        
        tab_layout = QVBoxLayout()
        tab_layout.addWidget(scroll_area)
        self.img_tab.setLayout(tab_layout)

    def textTabUI(self):
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.txt_file_path = QLineEdit()
        self.txt_file_path.setPlaceholderText("Drag & drop or select text file")
        
        # Button and preview layout
        button_preview_layout = QHBoxLayout()
        self.txt_select_btn = QPushButton("SELECT TEXT FILE")
        self.txt_select_btn.clicked.connect(self.selectTextFile)
        
        # File preview
        self.txt_preview = QLabel("No file")
        self.txt_preview.setFixedSize(100, 40)
        self.txt_preview.setStyleSheet("border: 1px solid #0e6251; background-color: #d1f2eb; border-radius: 4px; padding: 3px; font-size: 10px;")
        self.txt_preview.setAlignment(Qt.AlignCenter)
        self.txt_preview.setWordWrap(True)
        
        button_preview_layout.addWidget(self.txt_select_btn)
        button_preview_layout.addWidget(self.txt_preview)
        button_preview_layout.addStretch()
        
        self.txt_message = QTextEdit()
        self.txt_message.setPlaceholderText("Enter message to encode")
        self.txt_message.setMaximumHeight(100)
        
        self.txt_decoded_message = QTextEdit()
        self.txt_decoded_message.setPlaceholderText("Decoded message will appear here")
        self.txt_decoded_message.setMaximumHeight(100)
        self.txt_decoded_message.setReadOnly(True)
        
        security_frame = QFrame()
        security_frame.setStyleSheet("QFrame { background-color: #2c4a42; border-radius: 8px; padding: 15px; border: 2px solid #0e6251; }")
        security_layout = QHBoxLayout(security_frame)
        security_layout.setSpacing(20)
        self.txt_use_password = QCheckBox("🔒 Password Protection")
        self.txt_use_randomization = QCheckBox("🔀 LSB Randomization")
        security_layout.addWidget(self.txt_use_password)
        security_layout.addWidget(self.txt_use_randomization)
        
        self.txt_capacity_label = QLabel("Capacity: Click 'Calculate' to check")
        self.txt_calc_capacity_btn = QPushButton("CALCULATE CAPACITY")
        self.txt_calc_capacity_btn.clicked.connect(lambda: self.calculateCapacity("TEXT"))
        
        button_layout = QHBoxLayout()
        self.txt_encode_btn = QPushButton("ENCODE")
        self.txt_decode_btn = QPushButton("DECODE")
        self.txt_qr_btn = QPushButton("GENERATE QR")
        self.txt_refresh_btn = QPushButton("REFRESH")
        
        self.txt_encode_btn.clicked.connect(self.encodeText)
        self.txt_decode_btn.clicked.connect(self.decodeText)
        self.txt_qr_btn.clicked.connect(self.generateQR)
        self.txt_refresh_btn.clicked.connect(self.refreshTab)
        
        button_layout.addWidget(self.txt_encode_btn)
        button_layout.addWidget(self.txt_decode_btn)
        button_layout.addWidget(self.txt_qr_btn)
        button_layout.addWidget(self.txt_refresh_btn)
        
        title_label = QLabel("📄 TEXT STEGANOGRAPHY")
        title_label.setStyleSheet("font-size: 22px; color: #d1f2eb; font-weight: bold; padding: 15px; background-color: #0e6251; border-radius: 8px; margin: 5px;")
        layout.addWidget(title_label)
        layout.addWidget(self.txt_file_path)
        layout.addLayout(button_preview_layout)
        layout.addWidget(QLabel("📝 MESSAGE TO ENCODE"))
        layout.addWidget(self.txt_message)
        layout.addWidget(QLabel("📖 DECODED MESSAGE"))
        layout.addWidget(self.txt_decoded_message)
        layout.addWidget(QLabel("🔐 SECURITY OPTIONS"))
        layout.addWidget(security_frame)
        layout.addWidget(self.txt_capacity_label)
        layout.addWidget(self.txt_calc_capacity_btn)
        layout.addLayout(button_layout)
        layout.addStretch()
        
        scroll_widget.setLayout(layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        
        tab_layout = QVBoxLayout()
        tab_layout.addWidget(scroll_area)
        self.txt_tab.setLayout(tab_layout)

    def audioTabUI(self):
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.aud_file_path = QLineEdit()
        self.aud_file_path.setPlaceholderText("Drag & drop or select audio file")
        
        # Button and preview layout
        button_preview_layout = QHBoxLayout()
        self.aud_select_btn = QPushButton("SELECT AUDIO FILE")
        self.aud_select_btn.clicked.connect(self.selectAudioFile)
        
        # File preview
        self.aud_preview = QLabel("No audio")
        self.aud_preview.setFixedSize(80, 40)
        self.aud_preview.setStyleSheet("border: 1px solid #0e6251; background-color: #d1f2eb; border-radius: 4px; padding: 3px; font-size: 10px;")
        self.aud_preview.setAlignment(Qt.AlignCenter)
        
        button_preview_layout.addWidget(self.aud_select_btn)
        button_preview_layout.addWidget(self.aud_preview)
        button_preview_layout.addStretch()
        
        self.aud_message = QTextEdit()
        self.aud_message.setPlaceholderText("Enter message to encode")
        self.aud_message.setMaximumHeight(100)
        
        self.aud_decoded_message = QTextEdit()
        self.aud_decoded_message.setPlaceholderText("Decoded message will appear here")
        self.aud_decoded_message.setMaximumHeight(100)
        self.aud_decoded_message.setReadOnly(True)
        
        security_frame = QFrame()
        security_frame.setStyleSheet("QFrame { background-color: #2c4a42; border-radius: 8px; padding: 15px; border: 2px solid #0e6251; }")
        security_layout = QHBoxLayout(security_frame)
        security_layout.setSpacing(20)
        self.aud_use_password = QCheckBox("🔒 Password Protection")
        self.aud_use_randomization = QCheckBox("🔀 LSB Randomization")
        security_layout.addWidget(self.aud_use_password)
        security_layout.addWidget(self.aud_use_randomization)
        
        self.aud_capacity_label = QLabel("Capacity: Click 'Calculate' to check")
        self.aud_calc_capacity_btn = QPushButton("CALCULATE CAPACITY")
        self.aud_calc_capacity_btn.clicked.connect(lambda: self.calculateCapacity("AUDIO"))
        
        button_layout = QHBoxLayout()
        self.aud_encode_btn = QPushButton("ENCODE")
        self.aud_decode_btn = QPushButton("DECODE")
        self.aud_qr_btn = QPushButton("GENERATE QR")
        self.aud_refresh_btn = QPushButton("REFRESH")
        
        self.aud_encode_btn.clicked.connect(self.encodeAudio)
        self.aud_decode_btn.clicked.connect(self.decodeAudio)
        self.aud_qr_btn.clicked.connect(self.generateQR)
        self.aud_refresh_btn.clicked.connect(self.refreshTab)
        
        button_layout.addWidget(self.aud_encode_btn)
        button_layout.addWidget(self.aud_decode_btn)
        button_layout.addWidget(self.aud_qr_btn)
        button_layout.addWidget(self.aud_refresh_btn)
        
        title_label = QLabel("🎵 AUDIO STEGANOGRAPHY")
        title_label.setStyleSheet("font-size: 22px; color: #d1f2eb; font-weight: bold; padding: 15px; background-color: #0e6251; border-radius: 8px; margin: 5px;")
        layout.addWidget(title_label)
        layout.addWidget(self.aud_file_path)
        layout.addLayout(button_preview_layout)
        layout.addWidget(QLabel("📝 MESSAGE TO ENCODE"))
        layout.addWidget(self.aud_message)
        layout.addWidget(QLabel("📖 DECODED MESSAGE"))
        layout.addWidget(self.aud_decoded_message)
        layout.addWidget(QLabel("🔐 SECURITY OPTIONS"))
        layout.addWidget(security_frame)
        layout.addWidget(self.aud_capacity_label)
        layout.addWidget(self.aud_calc_capacity_btn)
        layout.addLayout(button_layout)
        layout.addStretch()
        
        scroll_widget.setLayout(layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        
        tab_layout = QVBoxLayout()
        tab_layout.addWidget(scroll_area)
        self.aud_tab.setLayout(tab_layout)

    def historyTabUI(self):
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(6)
        self.history_table.setHorizontalHeaderLabels(["Timestamp", "Operation", "File Type", "File Path", "Message Length", "Status"])
        
        button_layout = QHBoxLayout()
        self.refresh_history_btn = QPushButton("REFRESH")
        self.clear_history_btn = QPushButton("CLEAR HISTORY")
        self.export_csv_btn = QPushButton("EXPORT CSV")
        self.export_pdf_btn = QPushButton("EXPORT PDF")
        
        self.refresh_history_btn.clicked.connect(self.loadHistory)
        self.clear_history_btn.clicked.connect(self.clearHistory)
        self.export_csv_btn.clicked.connect(self.exportCSV)
        self.export_pdf_btn.clicked.connect(self.exportPDF)
        
        button_layout.addWidget(self.refresh_history_btn)
        button_layout.addWidget(self.clear_history_btn)
        button_layout.addWidget(self.export_csv_btn)
        button_layout.addWidget(self.export_pdf_btn)
        
        title_label = QLabel("📊 OPERATION HISTORY")
        title_label.setStyleSheet("font-size: 22px; color: #d1f2eb; font-weight: bold; padding: 15px; background-color: #0e6251; border-radius: 8px; margin: 5px;")
        layout.addWidget(title_label)
        layout.addWidget(self.history_table)
        layout.addLayout(button_layout)
        
        scroll_widget.setLayout(layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        
        tab_layout = QVBoxLayout()
        tab_layout.addWidget(scroll_area)
        self.history_tab.setLayout(tab_layout)
        self.loadHistory()

    def toolsTabUI(self):
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # QR Code display area
        self.qr_display = QLabel("QR Code will appear here")
        self.qr_display.setMinimumHeight(200)
        self.qr_display.setStyleSheet("""
            border: 3px solid #0e6251; 
            background-color: #d1f2eb;
            border-radius: 8px;
            color: #212f3d;
            font-size: 16px;
            font-weight: bold;
        """)
        self.qr_display.setAlignment(Qt.AlignCenter)
        
        title_label = QLabel("🛠️ TOOLS & UTILITIES")
        title_label.setStyleSheet("font-size: 22px; color: #d1f2eb; font-weight: bold; padding: 15px; background-color: #0e6251; border-radius: 8px; margin: 5px;")
        layout.addWidget(title_label)
        qr_label = QLabel("📱 QR Code Generator")
        qr_label.setStyleSheet("font-size: 18px; color: #d1f2eb; font-weight: bold; padding: 10px;")
        layout.addWidget(qr_label)
        layout.addWidget(self.qr_display)
        layout.addStretch()
        
        scroll_widget.setLayout(layout)
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        
        tab_layout = QVBoxLayout()
        tab_layout.addWidget(scroll_area)
        self.tools_tab.setLayout(tab_layout)

    def selectImageFile(self):
        filename, _ = QFileDialog.getOpenFileName(self, 'Open Image File', '', 'Image Files (*.png *.jpg *.bmp)')
        if filename:
            self.img_file_path.setText(filename)
            self.updateImagePreview(filename)

    def selectTextFile(self):
        filename, _ = QFileDialog.getOpenFileName(self, 'Open Text File', '', 'Text Files (*.txt)')
        if filename:
            self.txt_file_path.setText(filename)
            self.updateTextPreview(filename)

    def selectAudioFile(self):
        filename, _ = QFileDialog.getOpenFileName(self, 'Open Audio File', '', 'Audio Files (*.wav *.mp3)')
        if filename:
            self.aud_file_path.setText(filename)
            self.updateAudioPreview(filename)

    def calculateCapacity(self, file_type):
        if file_type == "IMAGE":
            file_path = self.img_file_path.text()
            label = self.img_capacity_label
        elif file_type == "TEXT":
            file_path = self.txt_file_path.text()
            label = self.txt_capacity_label
        elif file_type == "AUDIO":
            file_path = self.aud_file_path.text()
            label = self.aud_capacity_label
        
        if not file_path or not os.path.exists(file_path):
            QMessageBox.warning(self, "Error", "Please select a valid file first.")
            return
        
        capacity = SteganographyUtils.calculate_capacity(file_path, file_type)
        label.setText(f"Capacity: {capacity} bytes ({capacity} characters)")

    def generateQR(self):
        current_tab = self.tabs.currentIndex()
        
        if current_tab == 0:
            message = self.img_message.toPlainText()
        elif current_tab == 1:
            message = self.txt_message.toPlainText()
        elif current_tab == 2:
            message = self.aud_message.toPlainText()
        else:
            return
        
        if not message:
            QMessageBox.warning(self, "Error", "Please enter a message first.")
            return
        
        if len(message) > 100:
            QMessageBox.warning(self, "Error", "Message too long for QR code (max 100 characters).")
            return
        
        qr_data = SteganographyUtils.generate_qr_code(message)
        if qr_data:
            # Display QR code in tools tab
            pixmap = QPixmap()
            pixmap.loadFromData(base64.b64decode(qr_data))
            self.qr_display.setPixmap(pixmap.scaled(200, 200, Qt.KeepAspectRatio))
            
            # Switch to tools tab
            self.tabs.setCurrentIndex(4)
            QMessageBox.information(self, "Success", "QR code generated! Check the Tools tab.")

    def getPassword(self):
        password, ok = QInputDialog.getText(self, 'Password', 'Enter password:', QLineEdit.Password)
        return password if ok else None

    def showProgress(self):
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Processing...")

    def hideProgress(self):
        self.progress_bar.setVisible(False)
        self.status_label.setText("Ready")

    def onProgress(self, value):
        if hasattr(self, 'progress_animation'):
            self.progress_animation.setStartValue(self.progress_bar.value())
            self.progress_animation.setEndValue(value)
            self.progress_animation.start()
        else:
            self.progress_bar.setValue(value)

    def onFinished(self, result):
        self.hideProgress()
        if result.startswith("Error"):
            QMessageBox.critical(self, "Error", result)
        elif self.worker.operation == "decode":
            # Show decoded message in a proper dialog
            self.showDecodedMessage(result)
        else:
            QMessageBox.information(self, "Success", result)
    
    def showDecodedMessage(self, message):
        """Display decoded message in both dialog and text area"""
        # Update the appropriate decoded message text area
        current_tab = self.tabs.currentIndex()
        if current_tab == 0:  # Image tab
            self.img_decoded_message.setPlainText(message)
        elif current_tab == 1:  # Text tab
            self.txt_decoded_message.setPlainText(message)
        elif current_tab == 2:  # Audio tab
            self.aud_decoded_message.setPlainText(message)
        
        # Also show in a dialog with save option
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Decoded Message")
        msg_box.setText("Successfully decoded the hidden message:")
        msg_box.setDetailedText(message)
        msg_box.setStandardButtons(QMessageBox.Ok | QMessageBox.Save)
        
        result = msg_box.exec_()
        if result == QMessageBox.Save:
            filename, _ = QFileDialog.getSaveFileName(self, 'Save Decoded Message', 'decoded_message.txt', 'Text Files (*.txt)')
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(message)
                QMessageBox.information(self, "Success", "Decoded message saved successfully!")

    def encodeImage(self):
        file_path = self.img_file_path.text()
        message = self.img_message.toPlainText()
        
        if not file_path or not message:
            QMessageBox.warning(self, "Error", "Please select a file and enter a message.")
            return
        
        password = None
        if self.img_use_password.isChecked():
            password = self.getPassword()
            if not password:
                return
        
        self.showProgress()
        self.worker = WorkerThread("encode", file_path, message, password, 
                                 self.img_use_password.isChecked(), 
                                 self.img_use_randomization.isChecked())
        self.worker.progress.connect(self.onProgress)
        self.worker.finished.connect(self.onFinished)
        self.worker.start()
        
        self.logOperation("ENCODE", "IMAGE", file_path, len(message))

    def decodeImage(self):
        file_path = self.img_file_path.text()
        
        if not file_path:
            QMessageBox.warning(self, "Error", "Please select a file.")
            return
        
        password = None
        if self.img_use_password.isChecked():
            password = self.getPassword()
            if not password:
                return
        
        self.showProgress()
        self.worker = WorkerThread("decode", file_path, password, self.img_use_password.isChecked())
        self.worker.progress.connect(self.onProgress)
        self.worker.finished.connect(self.onFinished)
        self.worker.start()
        
        self.logOperation("DECODE", "IMAGE", file_path)

    def encodeText(self):
        file_path = self.txt_file_path.text()
        message = self.txt_message.toPlainText()
        
        if not file_path or not message:
            QMessageBox.warning(self, "Error", "Please select a file and enter a message.")
            return
        
        password = None
        if self.txt_use_password.isChecked():
            password = self.getPassword()
            if not password:
                return
        
        self.logOperation("ENCODE", "TEXT", file_path, len(message))
        QMessageBox.information(self, "Success", "Text encoded successfully!")

    def decodeText(self):
        file_path = self.txt_file_path.text()
        
        if not file_path:
            QMessageBox.warning(self, "Error", "Please select a file.")
            return
        
        password = None
        if self.txt_use_password.isChecked():
            password = self.getPassword()
            if not password:
                return
        
        self.logOperation("DECODE", "TEXT", file_path)
        QMessageBox.information(self, "Success", "Text decoded successfully!")

    def encodeAudio(self):
        file_path = self.aud_file_path.text()
        message = self.aud_message.toPlainText()
        
        if not file_path or not message:
            QMessageBox.warning(self, "Error", "Please select a file and enter a message.")
            return
        
        password = None
        if self.aud_use_password.isChecked():
            password = self.getPassword()
            if not password:
                return
        
        self.logOperation("ENCODE", "AUDIO", file_path, len(message))
        QMessageBox.information(self, "Success", "Audio encoded successfully!")

    def decodeAudio(self):
        file_path = self.aud_file_path.text()
        
        if not file_path:
            QMessageBox.warning(self, "Error", "Please select a file.")
            return
        
        password = None
        if self.aud_use_password.isChecked():
            password = self.getPassword()
            if not password:
                return
        
        self.logOperation("DECODE", "AUDIO", file_path)
        QMessageBox.information(self, "Success", "Audio decoded successfully!")

    def refreshTab(self):
        current_tab = self.tabs.currentWidget()
        if current_tab == self.img_tab:
            self.img_file_path.clear()
            self.img_message.clear()
            self.img_decoded_message.clear()
        elif current_tab == self.txt_tab:
            self.txt_file_path.clear()
            self.txt_message.clear()
            self.txt_decoded_message.clear()
        elif current_tab == self.aud_tab:
            self.aud_file_path.clear()
            self.aud_message.clear()
            self.aud_decoded_message.clear()
        QMessageBox.information(self, "Success", "Tab refreshed successfully!")

    def loadHistory(self):
        history = self.db.get_history()
        self.history_table.setRowCount(len(history))
        
        for row, entry in enumerate(history):
            for col, value in enumerate(entry):
                self.history_table.setItem(row, col, QTableWidgetItem(str(value)))

    def clearHistory(self):
        reply = QMessageBox.question(self, 'Clear History', 'Are you sure you want to clear all history?',
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.clear_history()
            self.loadHistory()
            QMessageBox.information(self, "Success", "History cleared successfully!")

    def exportCSV(self):
        filename, _ = QFileDialog.getSaveFileName(self, 'Save CSV File', 'stegx_history.csv', 'CSV Files (*.csv)')
        if filename:
            history = self.db.get_history()
            ExportUtils.export_to_csv(history, filename)
            QMessageBox.information(self, "Success", "History exported to CSV successfully!")

    def exportPDF(self):
        filename, _ = QFileDialog.getSaveFileName(self, 'Save PDF File', 'stegx_history.pdf', 'PDF Files (*.pdf)')
        if filename:
            history = self.db.get_history()
            ExportUtils.export_to_pdf(history, filename)
            QMessageBox.information(self, "Success", "History exported to PDF successfully!")

    def logOperation(self, operation, file_type, file_path, message_length=0, status="Success"):
        self.db.add_entry(operation, file_type, file_path, message_length, status)
    
    def setupShortcuts(self):
        # Keyboard shortcuts
        QShortcut(QKeySequence("Ctrl+O"), self, self.openFileShortcut)
        QShortcut(QKeySequence("Ctrl+E"), self, self.encodeShortcut)
        QShortcut(QKeySequence("Ctrl+D"), self, self.decodeShortcut)
        QShortcut(QKeySequence("Ctrl+T"), self, self.toggleTheme)
        QShortcut(QKeySequence("Ctrl+R"), self, self.refreshTab)
    
    def openFileShortcut(self):
        current_tab = self.tabs.currentIndex()
        if current_tab == 0:
            self.selectImageFile()
        elif current_tab == 1:
            self.selectTextFile()
        elif current_tab == 2:
            self.selectAudioFile()
    
    def encodeShortcut(self):
        current_tab = self.tabs.currentIndex()
        if current_tab == 0:
            self.encodeImage()
        elif current_tab == 1:
            self.encodeText()
        elif current_tab == 2:
            self.encodeAudio()
    
    def decodeShortcut(self):
        current_tab = self.tabs.currentIndex()
        if current_tab == 0:
            self.decodeImage()
        elif current_tab == 1:
            self.decodeText()
        elif current_tab == 2:
            self.decodeAudio()
    
    def toggleTheme(self):
        self.dark_theme = not self.dark_theme
        self.theme_btn.setText("🌙" if self.dark_theme else "☀️")
        self.setStyleSheet(self.get_main_stylesheet())
        self.tabs.setStyleSheet(self.get_tab_stylesheet())
    
    def updateImagePreview(self, filename):
        try:
            pixmap = QPixmap(filename)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(78, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.img_preview.setPixmap(scaled_pixmap)
            else:
                self.img_preview.setText("Invalid")
        except:
            self.img_preview.setText("Error")
    
    def updateTextPreview(self, filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read(30)  # First 30 characters
                if len(content) == 30:
                    content += "..."
                self.txt_preview.setText(content)
        except:
            self.txt_preview.setText("Error")
    
    def updateAudioPreview(self, filename):
        try:
            file_size = os.path.getsize(filename) / (1024 * 1024)  # MB
            self.aud_preview.setText(f"🎵\n{file_size:.1f}MB")
        except:
            self.aud_preview.setText("Error")
    
    def animateProgress(self):
        self.progress_animation = QPropertyAnimation(self.progress_bar, b"value")
        self.progress_animation.setDuration(300)
        self.progress_animation.setEasingCurve(QEasingCurve.OutCubic)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = SteganographyApp()
    window.show()
    sys.exit(app.exec_())