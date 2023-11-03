import cv2
import time
from pathlib import Path
from mysql.connector import Error as MySQLError
import logging
import os
from .db import SampleDB, db_config

logger = logging.getLogger(__name__)


class SampleReader:
    def __init__(self, camera, path="//ALFRED/ada-nas/data/samples"):
        self.logger = logger.getChild(self.__class__.__name__)
        self.camera = camera
        self.qcd = None
        self.capture = None
        self.file_path = path
        self.db = SampleDB(**db_config)
        self._initialize()

    def _initialize(self):
        """
        Initializes the QR code detector and the video capture. This function sets up the necessary components for QR
        code detection and video capturing.
        """

        self.qcd = cv2.QRCodeDetector()
        self.capture = cv2.VideoCapture(self.camera)

    def read(self, scans, delay, exp_dir=None):
        """
        Reads and decodes QR codes from video frames. This function captures video frames using the initialized video
        capture device and attempts to detect and decode QR codes from each frame. It repeats this process for the
        specified number of scans or until a QR code is successfully decoded. The function provides a delay between each
        scan to allow for processing and capturing new frames.

        :param scans: The maximum number of scans to perform.
        :param delay: The delay in seconds between each scan.
        :return: The decoded information from a QR code, if found. None if no QR code is found after the specified
        number of scans.
        """
        file_path = ''
        num = 0
        s = None
        while num in range(scans):
            ret, frame = self.capture.read()

            if ret:
                ret_qr, decoded_info, points, _ = self.qcd.detectAndDecodeMulti(frame)
                if ret_qr:
                    for s, p in zip(decoded_info, points):
                        if s:
                            file_path = self._get_file_path(s, exp_dir)
                            break

            time.sleep(delay)
            num += 1
        return file_path, s

    def _get_file_path(self, sample, exp_dir):
        """
        Retrieve or create a file path for a given sample. This function attempts to fetch a file path from a database
        transaction for the given sample. If the transaction is successful and the result contains at least 3 elements,
        it uses the result to construct a file path. Otherwise, it creates a new file path based on the sample and exp_dir.

        :param sample: The sample identifier to retrieve a file path for.
        :param exp_dir: The experiment directory where the file path should be created.
        :return: The file path for the sample if successful, 0 if there's a MySQL error.
        """
        self.logger.info("Getting file path.")

        try:
            result = self.db.fetchone_transaction(int(sample))

            self.logger.info(f"Result: {result}")

            if result is not None and len(result) >= 3:
                path = Path(result)
            else:
                path = self._create_sample_entry(f"sample_{sample}", exp_dir)

            self.logger.info(f"Path: {path}")
            self.file_path = path
            return self.file_path
        except MySQLError as e:
            self.logger.error(f"MySQL error: {e}")
            return 0

    def _create_sample_entry(self, sample, exp_dir):
        """
        Create a sample entry in the specified directory or the current file path directory. This function is
        responsible for creating a new directory entry for a given sample. The sample directory is created within the
        specified experiment directory (exp_dir) if provided, or within the current file path directory.

        :param sample: The name or identifier for the sample.
        :param exp_dir: The experiment directory where the sample directory should be created.
        :return:The Path object representing the newly created sample directory if successful, 0 if there's a MySQL
        error.
        """
        self.logger.info(f"Creating sample entry.")

        try:
            if exp_dir is None:
                base = Path(self.file_path)
            else:
                base = exp_dir
            path = base / str(sample)
            if not os.path.exists(path):
                os.makedirs(path)
            self.logger.info(f"Committing data for {sample}")
            self.db.commit_transaction(int(sample), str(path))
            return path
        except MySQLError as e:
            self.logger.error(f"MySQL error: {e}")
            self.db.db.rollback()
            return 0


if __name__ == "__main__":
    sample_reader = SampleReader(1, 'temp/samples')
    data = sample_reader.read(100, 1)
