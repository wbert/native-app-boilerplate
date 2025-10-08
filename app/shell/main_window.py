from PyQt6.QtWidgets import (
    QLabel, QMainWindow, QWidget, QHBoxLayout,
    QListWidget, QStackedWidget, QListWidgetItem, QVBoxLayout
)
from PyQt6.QtGui import QPixmap, QIcon
from PyQt6.QtCore import Qt
import os


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Food Service")
        self.setGeometry(100, 100, 1200, 800)

        # Set icons and styling
        self.set_application_icon()
        self.setStyleSheet("QMainWindow { background: #1E90FF; }")

        # Setup main layout
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        self.setCentralWidget(container)

        # Create sidebar with background
        sidebar_container = self.create_sidebar()
        layout.addWidget(sidebar_container)

        # Main content area
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("""
            QStackedWidget {
                background-color: rgba(255, 255, 255, 0.95);
                border: 2px solid #FFD700;
                border-radius: 10px;
            }
        """)
        layout.addWidget(self.stack)

        self.features = {}
        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)

    def create_sidebar(self):
        """Create sidebar with background image"""
        sidebar_container = QWidget()
        sidebar_container.setFixedWidth(200)
        sidebar_layout = QVBoxLayout(sidebar_container)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)

        # Background label
        self.sidebar_background = QLabel()
        self.set_sidebar_background()
        sidebar_layout.addWidget(self.sidebar_background)

        # Sidebar list
        self.sidebar = QListWidget()
        self.sidebar.setStyleSheet("""
            QListWidget {
                background: rgba(255, 255, 255, 0.3);
                border: 2px solid #FFD700;
                border-radius: 10px;
                font-size: 14px;
                font-weight: bold;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid rgba(255, 215, 0, 0.3);
                color: #1E3A8A;
                background: rgba(255, 255, 255, 0.8);
                margin: 2px 5px;
                border-radius: 5px;
            }
            QListWidget::item:selected {
                background-color: rgba(30, 144, 255, 0.9);
                color: white;
            }
            QListWidget::item:hover {
                background-color: rgba(30, 144, 255, 0.7);
            }
        """)

        # Add sidebar to background
        background_layout = QVBoxLayout(self.sidebar_background)
        background_layout.setContentsMargins(5, 5, 5, 5)
        background_layout.addWidget(self.sidebar)

        return sidebar_container

    def set_application_icon(self):
        """Set application window icon"""
        icon_path = r"C:\Users\erdel\PycharmProjects\native-app-boilerplate\app\features\items\UM LOGO.png"
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

    def set_sidebar_background(self):
        """Set sidebar background image"""
        bg_path = r"C:\Users\erdel\PycharmProjects\native-app-boilerplate\app\features\items\des1_000000.png"
        if os.path.exists(bg_path):
            pixmap = QPixmap(bg_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaledToWidth(190, Qt.TransformationMode.SmoothTransformation)
                self.sidebar_background.setPixmap(scaled_pixmap)
                self.sidebar_background.setAlignment(Qt.AlignmentFlag.AlignCenter)
                return

        # Fallback gradient
        self.sidebar_background.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #FFD700, stop:0.5 #87CEEB, stop:1 #1E90FF);
                border-radius: 10px;
            }
        """)

    def add_feature(self, name: str, factory, use_icon=False):
        """Add feature to sidebar with optional icon"""
        widget = factory()
        self.features[name] = widget

        item = QListWidgetItem(name)

        if use_icon:
            icon_path = r"C:\Users\erdel\PycharmProjects\native-app-boilerplate\app\features\items\UM LOGO.png"
            if os.path.exists(icon_path):
                item.setIcon(QIcon(icon_path))

        self.sidebar.addItem(item)
        self.stack.addWidget(widget)