import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QLabel, QLineEdit, QHBoxLayout, QVBoxLayout
from PyQt5.QtGui import QIntValidator
from PyQt5.QtGui import QPalette, QColor
from packages.sample_id_reader.ada_instruments.sample_id_reader.sample_id_reader import SampleReader
# from ..sample_id_reader import SampleReader
# from .config import config
from packages.sample_id_reader.ada_instruments.sample_id_reader.GUI.config import config
from PyQt5.QtCore import Qt
import logging
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.logger = logger.getChild(self.__class__.__name__)
        self.sample_reader = None

        self.home = r'\\ALFRED\ada-nas'
        self.file_path = None
        self.campaign = None
        self.duplicate = None

        self.setWindowTitle("Data Organization")

        new_campaign_layout = QHBoxLayout()

        self.label_new_campaign = QLabel("New Campaign?")
        self.btn_new_campaign = QPushButton("Yes")
        self.btn_new_campaign.clicked.connect(self.set_new_campaign)

        new_campaign_layout.addWidget(self.label_new_campaign)
        new_campaign_layout.addWidget(self.btn_new_campaign)

        campaign_layout = QHBoxLayout()

        self.label_campaign = QLabel("Campaign ID")
        self.line_edit_campaign = QLineEdit()
        self.btn_campaign = QPushButton("Enter")
        self.btn_campaign.clicked.connect(self.set_campaign)

        campaign_layout.addWidget(self.label_campaign)
        campaign_layout.addWidget(self.line_edit_campaign)
        campaign_layout.addWidget(self.btn_campaign)

        duplicate_layout = QHBoxLayout()

        self.label_duplicate = QLabel("Duplicate Sample ID")
        self.line_edit_duplicate = QLineEdit()
        self.line_edit_duplicate.setValidator(QIntValidator())
        self.btn_duplicate = QPushButton("Enter")
        self.btn_duplicate.clicked.connect(self.set_duplicate)

        duplicate_layout.addWidget(self.label_duplicate)
        duplicate_layout.addWidget(self.line_edit_duplicate)
        duplicate_layout.addWidget(self.btn_duplicate)

        self.btn_scan = QPushButton("Scan")

        layout = QVBoxLayout()
        layout.addLayout(new_campaign_layout)
        layout.addLayout(campaign_layout)
        layout.addLayout(duplicate_layout)
        layout.addWidget(self.btn_scan)

        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

        self._connect_camera()

    def _connect_camera(self):
        self.sample_reader = SampleReader(config["camera"], config["base_path"])
        self.btn_scan.clicked.connect(self.scan)

    def set_campaign(self):
        self.campaign = self.line_edit_campaign.text()

    def set_new_campaign(self):
        _DATE_FORMAT = '%Y-%m-%d_%H-%M-%S'
        _CAMPAIGN_NAME = f'{datetime.now().strftime(_DATE_FORMAT)}'
        print(self.file_path)
        self.file_path = Path(config["base_path"], _CAMPAIGN_NAME)
        print(self.file_path)

    def set_duplicate(self):
        self.duplicate = self.line_edit_duplicate.text()

    def scan(self):
        self.logger.info("Reading QR Code.")
        self.logger.info(f"SampleReader:{self.sample_reader}")

        if self.sample_reader is None:
            self.logger.error("Sample Reader is not instantiated.")
            return

        self.logger.info("Sample Reader is not None.")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        file_path = self.sample_reader.read(10, 1, self.file_path if self.file_path is not None else config["base_path"])
        print(file_path)
        self.logger.debug(f"File path: {file_path}")
        QApplication.restoreOverrideCursor()


app = QApplication([])

window = MainWindow()
window.show()

app.exec()
