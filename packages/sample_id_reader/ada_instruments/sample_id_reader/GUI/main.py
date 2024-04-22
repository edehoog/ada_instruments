import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QLabel, QLineEdit, QHBoxLayout, QVBoxLayout
from PyQt5.QtGui import QIntValidator
from PyQt5.QtGui import QPalette, QColor


class MainWindow(QMainWindow):

    def __init__(self):
        super(MainWindow, self).__init__()

        self.campaign = None
        self.duplicate = None

        self.setWindowTitle("Data Organization")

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
        self.btn_scan.clicked.connect(self.scan)

        layout = QVBoxLayout()
        layout.addLayout(campaign_layout)
        layout.addLayout(duplicate_layout)
        layout.addWidget(self.btn_scan)

        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

    def set_campaign(self):
        self.campaign = self.line_edit_campaign.text()

    def set_duplicate(self):
        self.duplicate = self.line_edit_duplicate.text()

    def scan(self):
        pass


app = QApplication([])

window = MainWindow()
window.show()

app.exec()
