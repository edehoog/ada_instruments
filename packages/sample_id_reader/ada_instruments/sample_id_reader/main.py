from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QLabel, QLineEdit, QHBoxLayout, \
    QVBoxLayout, QFileDialog, QSizePolicy, QGroupBox, QCheckBox
from PyQt5.QtGui import QIntValidator, QPixmap, QImage, QIcon
from .sample_id_reader import SampleReader  # packages.sample_id_reader.ada_instruments.sample_id_reader
# from ..sample_id_reader import SampleReader
# from .config import config
from .GUI.config import config  # packages.sample_id_reader.ada_instruments.sample_id_reader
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
    def __init__(self, sample_reader=None):
        super(MainWindow, self).__init__()
        self.logger = logger.getChild(self.__class__.__name__)

        self.setWindowIcon(QIcon('GUI/Ada_Logo.jpg'))

        self.logger.info("Instantiating sample reader GUI.")

        self.sample_reader = sample_reader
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

        module_layout = QHBoxLayout()
        module_group_box = QGroupBox("Module setup")

        module_selection_layout = QVBoxLayout()

        self.spraycoater_cb = QCheckBox(text="Spraycoater", parent=self)
        self.dosing_station_cb = QCheckBox(text="Dosing Station", parent=self)
        self.XRF_cb = QCheckBox(text="XRF", parent=self)
        self.shenron_cb = QCheckBox(text="Shenron", parent=self)

        module_selection_layout.addWidget(self.spraycoater_cb)
        module_selection_layout.addWidget(self.dosing_station_cb)
        module_selection_layout.addWidget(self.XRF_cb)
        module_selection_layout.addWidget(self.shenron_cb)

        module_sample_layout = QVBoxLayout()

        self.spraycoater_label = QLabel("No sample")
        self.dosing_station_label = QLabel("No sample")
        self.XRF_label = QLabel("No sample")
        self.shenron_label = QLabel("No sample")

        module_sample_layout.addWidget(self.spraycoater_label)
        module_sample_layout.addWidget(self.dosing_station_label)
        module_sample_layout.addWidget(self.XRF_label)
        module_sample_layout.addWidget(self.shenron_label)

        module_file_path_layout = QVBoxLayout()

        self.spraycoater_file_path_label = QLabel("No file path")
        self.dosing_station_file_path_label = QLabel("No file path")
        self.XRF_file_path_label = QLabel("No file path")
        self.shenron_file_path_label = QLabel("No file path")

        module_file_path_layout.addWidget(self.spraycoater_file_path_label)
        module_file_path_layout.addWidget(self.dosing_station_file_path_label)
        module_file_path_layout.addWidget(self.XRF_file_path_label)
        module_file_path_layout.addWidget(self.shenron_file_path_label)

        module_layout.addLayout(module_selection_layout)
        module_layout.addLayout(module_sample_layout)
        module_layout.addLayout(module_file_path_layout)

        module_group_box.setLayout(module_layout)

        module_completed_layout = QHBoxLayout()

        module_completed_layout.addWidget(module_group_box)

        warning_layout = QHBoxLayout()

        self.warning_label = QLabel(None)
        self.warning_label.setAlignment(QtCore.Qt.AlignCenter)
        self.warning_label.setStyleSheet("color: red; font-size: 11px;")

        warning_layout.addWidget(self.warning_label)

        interaction_layout = QHBoxLayout()

        self.btn_scan = QPushButton("Scan")
        self.btn_scan.setFixedSize(QSize(200, 50))
        self.btn_commit = QPushButton("Commit")
        self.btn_commit.setEnabled(False)
        self.btn_commit.setFixedSize(QSize(200, 50))

        interaction_layout.addWidget(self.btn_scan)
        interaction_layout.addWidget(self.btn_commit)

        layout = QVBoxLayout()
        layout.addLayout(self.video_layout)
        layout.addLayout(select_directory_layout)
        layout.addLayout(module_completed_layout)
        layout.addLayout(warning_layout)
        layout.addLayout(interaction_layout)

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

        sample = self.sample
        file_path = self.file_path if self.file_path is not None else config["base_path"]
        print(file_path)

        self.sample_reader.create_sample_entry(sample, file_path, self.duplicate_flag, self.duplicate)
        self.logger.info("Sample data committed to database.")

        self.update_module_data(sample, file_path)

        self.btn_commit.setEnabled(False)
        self.line_edit_duplicate.clear()
        self.warning_label.setText(None)
        self.directory_label.setText("No directory selected")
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

        if self.sample_reader is None:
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

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)

        file_path, sample = self.sample_reader.read(10, 1, True,
                                                    self.file_path if self.file_path is not None else config[
                                                        "base_path"],
                                                    self.duplicate_flag, self.duplicate)

        self.logger.info(f"File path: {file_path}, Sample: {sample}")

        if file_path is not None:
            self.update_module_data(sample, file_path)
        else:
            print("Hello from the error")
            print(self.file_path)

            if self.file_path is not None:
                self.warning_label.setText("New sample ID: commit to database")
                self.btn_commit.setEnabled(True)
            else:
                self.warning_label.setText("New sample ID: select directory and commit to database")

        self.sample = sample
        print(file_path)
        print(sample)
        QApplication.restoreOverrideCursor()

    def update_module_data(self, sample, file_path):
        module_data = {}

        if self.spraycoater_cb.isChecked():
            module_data["spraycoater"] = {"sample": sample, "file_path": file_path}
            self.spraycoater_cb.setChecked(False)
            self.spraycoater_label.setText(f"Sample: {sample}")
            self.spraycoater_file_path_label.setText(f"File path: {file_path}")
        if self.dosing_station_cb.isChecked():
            module_data["dosing_station"] = {"sample": sample, "file_path": file_path}
            self.dosing_station_cb.setChecked(False)
            self.dosing_station_label.setText(f"Sample: {sample}")
            self.dosing_station_file_path_label.setText(f"File path: {file_path}")
        if self.XRF_cb.isChecked():
            module_data["xrf"] = {"sample": sample, "file_path": file_path}
            self.XRF_cb.setChecked(False)
            self.XRF_label.setText(f"Sample: {sample}")
            self.XRF_file_path_label.setText(f"File path: {file_path}")
        if self.shenron_cb.isChecked():
            module_data["shenron"] = {"sample": sample, "file_path": file_path}
            self.shenron_cb.setChecked(False)
            self.shenron_label.setText(f"Sample: {sample}")
            self.shenron_file_path_label.setText(f"File path: {file_path}")

        self.sample_reader.set_module_sample_data(module_data)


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
