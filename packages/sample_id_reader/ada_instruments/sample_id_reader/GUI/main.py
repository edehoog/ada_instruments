from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QLabel, QLineEdit, QHBoxLayout, \
    QVBoxLayout, QFileDialog, QSizePolicy, QGroupBox
from PyQt5.QtGui import QIntValidator, QPixmap, QImage
from packages.sample_id_reader.ada_instruments.sample_id_reader.sample_id_reader import SampleReader
# from ..sample_id_reader import SampleReader
# from .config import config
from packages.sample_id_reader.ada_instruments.sample_id_reader.GUI.config import config
from PyQt5.QtCore import Qt, pyqtSignal, QThread, QSize
import logging
from datetime import datetime
from pathlib import Path
import cv2
import time
import sys
from PyQt5 import QtCore

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.logger = logger.getChild(self.__class__.__name__)

        self.logger.info("Instantiating sample reader GUI.")

        self.sample_reader = None
        self.file_path = None
        self.sample = None
        self.duplicate = None
        self.duplicate_flag = False

        self.setWindowTitle("Data Organization")

        self.video_layout = QVBoxLayout()
        self.video_feed = QLabel()

        self.video_layout.addWidget(self.video_feed)

        select_directory_layout = QHBoxLayout()

        self.groupbox = QGroupBox("Storage data")
        select_directory_layout.addWidget(self.groupbox)

        groupbox_layout = QHBoxLayout()
        self.groupbox.setLayout(groupbox_layout)

        self.directory_btn = QPushButton("Select directory")
        self.directory_btn.clicked.connect(self.open_file_dialog)
        self.directory_label = QLabel("No directory selected")

        groupbox_layout.addWidget(self.directory_btn)
        groupbox_layout.addWidget(self.directory_label)
        groupbox_layout.addStretch()

        self.label_duplicate = QLabel("Duplicate Sample ID")
        self.line_edit_duplicate = QLineEdit()
        self.line_edit_duplicate.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.line_edit_duplicate.setFixedWidth(50)
        self.line_edit_duplicate.setValidator(QIntValidator())
        self.btn_duplicate = QPushButton("Enter")
        self.btn_duplicate.clicked.connect(self.set_duplicate)

        groupbox_layout.addWidget(self.label_duplicate)
        groupbox_layout.addWidget(self.line_edit_duplicate)
        groupbox_layout.addWidget(self.btn_duplicate)

        interaction_layout = QHBoxLayout()

        self.btn_scan = QPushButton("Scan")
        self.btn_scan.setFixedSize(QSize(200, 50))
        self.btn_commit = QPushButton("Commit")
        self.btn_commit.setEnabled(False)
        self.btn_commit.setFixedSize(QSize(200, 50))

        interaction_layout.addWidget(self.btn_scan)
        interaction_layout.addWidget(self.btn_commit)

        returned_data_layout = QHBoxLayout()
        self.file_path_label = QLabel("Please scan a sample")
        self.file_path_label.setAlignment(QtCore.Qt.AlignCenter)
        self.sample_id_label = QLabel("No sample ID")
        self.sample_id_label.setAlignment(QtCore.Qt.AlignCenter)

        returned_data_layout.addWidget(self.file_path_label)
        returned_data_layout.addWidget(self.sample_id_label)

        layout = QVBoxLayout()
        layout.addLayout(self.video_layout)
        layout.addLayout(select_directory_layout)
        layout.addLayout(interaction_layout)
        layout.addLayout(returned_data_layout)

        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

        self._connect_camera()

    def open_file_dialog(self):
        self.video_thread.pause()
        self.logger.info("Video thread paused.")

        file_dialog = QFileDialog(self)
        file_dialog.setFileMode(QFileDialog.FileMode.Directory)
        file_dialog.setOption(QFileDialog.Option.ShowDirsOnly, True)

        if file_dialog.exec():
            directory_path = file_dialog.selectedFiles()[0]

            if self.file_path is None and self.sample is not None:
                self.btn_commit.setEnabled(True)

            self.file_path = directory_path
            self.logger.info(f"Directory: {directory_path}")
            self.set_label_text(f"Directory: {directory_path}")
            self.directory_label.adjustSize()

        self.video_thread.resume()
        self.logger.info("Video thread resumed.")

    def commit(self):
        self.logger.info("Attempting to commit sample data to database.")
        self.sample_reader.create_sample_entry(self.sample, self.file_path if self.file_path is not None else config["base_path"],
                                               self.duplicate_flag, self.duplicate)
        self.logger.info("Sample data committed to database.")
        self.btn_commit.setEnabled(False)
        self.line_edit_duplicate.clear()
        self.directory_label.setText("No directory selected")
        self.file_path_label.setText("Please scan a sample")
        self.sample_id_label.setText('No sample ID')
        self.duplicate_flag = False
        self.duplicate = None
        self.sample = None
        self.file_path = None

    def set_label_text(self, text):
        max_length = 55
        if len(text) > max_length:
            text = text[:max_length] + '...'
        self.directory_label.setText(text)

    def ImageUpdateSlot(self, Image):
        self.video_feed.setPixmap(QPixmap.fromImage(Image))

    def _connect_camera(self):
        self.logger.info("Connecting camera.")
        self.sample_reader = SampleReader(config["camera"], config["base_path"])
        self.btn_scan.clicked.connect(self.scan)
        self.btn_commit.clicked.connect(self.commit)
        self.video_thread = VideoThread(self.sample_reader)

        self.video_thread.ImageUpdate.connect(self.ImageUpdateSlot)
        self.video_thread.start()
        self.logger.info("Camera connected.")

    def set_duplicate(self):
        self.duplicate = self.line_edit_duplicate.text()
        self.duplicate_flag = True

    def scan(self):
        self.logger.info("Attempting to start QR code reader.")
        if self.sample_reader is None:
            return

        self.btn_commit.setEnabled(True)
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

        file_path, sample = self.sample_reader.read(10, 1, True,
                                                    self.file_path if self.file_path is not None else config[
                                                        "base_path"],
                                                    self.duplicate_flag, self.duplicate)

        self.logger.info(f"File path: {file_path}, Sample: {sample}")

        if file_path is not None:
            self.file_path_label.setText(str(file_path))
        else:
            self.file_path_label.setText("New sample, commit to get file path")
            if self.file_path is not None:
                self.btn_commit.setEnabled(True)
        if sample is not None:
            self.sample_id_label.setText(str(sample))

        self.sample = sample
        print(file_path)
        print(sample)
        QApplication.restoreOverrideCursor()


class VideoThread(QThread):
    ImageUpdate = pyqtSignal(QImage)

    def __init__(self, sample_reader):
        super(VideoThread, self).__init__()
        self.ThreadActive = True
        self.sample_reader = sample_reader
        self.paused = False

    def run(self):
        while self.ThreadActive:
            if not self.paused:
                with self.sample_reader.capture_lock:
                    ret, frame = self.sample_reader.capture.read()
                if ret:
                    Image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    ConvertToQtFormat = QImage(Image.data, Image.shape[1], Image.shape[0], QImage.Format.Format_RGB888)
                    Pic = ConvertToQtFormat.scaled(640, 480, Qt.AspectRatioMode.KeepAspectRatio)
                    self.ImageUpdate.emit(Pic)
                time.sleep(0.05)

    def pause(self):
        self.paused = True

    def resume(self):
        self.paused = False

    def stop(self):
        self.ThreadActive = False
        self.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
