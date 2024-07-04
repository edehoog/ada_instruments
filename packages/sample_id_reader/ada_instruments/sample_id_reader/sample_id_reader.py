import cv2
import time
from pathlib import Path
from mysql.connector import Error as MySQLError
import logging
import os
from .db import SampleDB, db_config  # packages.sample_id_reader.ada_instruments.sample_id_reader
import threading

logger = logging.getLogger(__name__)


class SampleReader:
    def __init__(self, camera, campaign_directory="//ALFRED/ada-nas/data/experiments"):
        self.logger = logger.getChild(self.__class__.__name__)
        self.camera = camera
        self.qcd = None
        self.capture = None
        self.capture_lock = threading.Lock()
        self.base_path = Path(campaign_directory)
        self.db = SampleDB(**db_config)

        self.module_sample_data = {
            "dosing_station": {"sample": None, "file_path": None},
            "spraycoater": {"sample": None, "file_path": None},
            "xrf": {"sample": None, "file_path": None},
            "shenron": {"sample": None, "file_path": None},
        }

        self._initialize()

    def _initialize(self):
        """
        Initializes the QR code detector and the video capture. This function sets up the necessary components for QR
        code detection and video capturing.
        """
        self.qcd = cv2.QRCodeDetector()
        self.capture = cv2.VideoCapture(self.camera)

    def set_module_sample_data(self, modules_data):
        """
        Set the values for multiple modules in the module_sample_data dictionary.

        :param modules_data: A dictionary where keys are module names and values are dictionaries
                             with "sample" and "file_path" keys.
        """
        for module_name, data in modules_data.items():
            if module_name in self.module_sample_data:
                self.logger.info(f"Setting sample data for {module_name}")
                print(f"Setting sample data for {module_name}")
                self.module_sample_data[module_name]["sample"] = data.get("sample")
                self.module_sample_data[module_name]["file_path"] = data.get("file_path")

                print(self.module_sample_data)
            else:
                raise ValueError(f"Module '{module_name}' does not exist in module_sample_data.")

    def get_module_sample_data(self, module_name):
        """
        Get the values for a specific module in the module_sample_data dictionary.

        :param module_name: The key for the module to get data for (e.g., "dosing_station").
        :return: The dictionary with the "sample" and "file_path" for the specified module.
        """
        if module_name in self.module_sample_data:
            module_sample_data = self.module_sample_data[module_name]
            sample = module_sample_data["sample"]
            file_path = module_sample_data["file_path"]
            self.logger.info(f"Sample: {sample}, File path: {file_path}")
            return self.module_sample_data[module_name]
        else:
            raise ValueError(f"Module '{module_name}' does not exist in module_sample_data.")

    def read(self, scans, delay, manual_flag=False, data_path=None, duplicate_flag=False, duplicate=None):
        """
        Reads and decodes QR codes from video frames. This function captures video frames using the initialized video
        capture device and attempts to detect and decode QR codes from each frame. It repeats this process for the
        specified number of scans or until a QR code is successfully decoded. The function provides a delay between each
        scan to allow for processing and capturing new frames.

        :param scans: The maximum number of scans to perform.
        :param delay: The delay in seconds between each scan.
        :param data_path: The experiment directory where the file path should be created.
        :param duplicate_flag: True if the sample is a reproduction of a previous sample, false otherwise.
        :param duplicate: THe ID of the sample you are recreating.
        :return: The decoded information from a QR code, if found. None if no QR code is found after the specified
        number of scans.
        """
        num = 0
        while num in range(scans):
            print("Sample reader waiting for thread lock")
            with self.capture_lock:
                print("Sample reader has thread lock")
                ret, frame = self.capture.read()
            print("Sample reader released thread lock")

            if ret:
                ret_qr, decoded_info, points, _ = self.qcd.detectAndDecodeMulti(frame)
                if ret_qr:
                    for s, p in zip(decoded_info, points):
                        if s:
                            file_path = self.get_file_path(s, data_path, manual_flag,  duplicate_flag, duplicate)
                            return str(file_path), s

            time.sleep(delay)
            num += 1
        return None, None

    def get_frame(self):
        with self.capture_lock:
            print("Sample reader has thread lock")
            ret, frame = self.capture.read()
        print("Sample reader released thread lock")
        return ret, frame

    def get_file_path(self, sample, data_path, manual_flag, duplicate_flag, duplicate):
        """
        Retrieve or create a file path for a given sample. This function attempts to fetch a file path from a database
        transaction for the given sample. If the transaction is successful and the result contains at least 3 elements,
        it uses the result to construct a file path. Otherwise, it creates a new file path based on the sample and exp_dir.

        :param sample: The sample identifier to retrieve a file path for.
        :param data_path: The experiment directory where the file path should be created.
        :param duplicate_flag: True if the sample is a reproduction of a previous sample, false otherwise.
        :param duplicate: THe ID of the sample you are recreating.
        :return: The file path for the sample if successful, 0 if there's a MySQL error.
        """
        self.logger.info("Getting file path.")

        try:
            result = self.db.fetchone_transaction(int(sample))

            self.logger.info(f"Result: {result}")

            if result is not None and len(result) >= 3:
                path = Path(result)
            else:
                if not manual_flag:
                    path = self.create_sample_entry(f"sample_{sample}", data_path, duplicate_flag, duplicate)
                else:
                    return None
            self.logger.info(f"Path: {path}")
            return str(path)
        except MySQLError as e:
            self.logger.error(f"MySQL error: {e}")
            return None

    def create_sample_entry(self, sample, data_path, duplicate_flag, duplicate):
        """
        Create a sample entry in the specified directory or the current file path directory. This function is
        responsible for creating a new directory entry for a given sample. The sample directory is created within the
        specified experiment directory (exp_dir) if provided, or within the current file path directory.

        :param sample: The name or identifier for the sample.
        :param data_path: The experiment directory where the file path should be created.
        :param duplicate_flag: True if the sample is a reproduction of a previous sample, false otherwise.
        :param duplicate: THe ID of the sample you are recreating.
        :return:The Path object representing the newly created sample directory if successful, 0 if there's a MySQL
        error.
        """
        self.logger.info(f"Creating sample entry.")

        try:
            if data_path is None:
                base = self.base_path
            else:
                base = Path(data_path)
            path = base
            if not os.path.exists(path):
                os.makedirs(path)
            self.logger.info(f"Committing data for {sample}")
            if duplicate_flag:
                self.db.commit_transaction(int(sample.split("_")[-1]), str(path), True, duplicate)
            else:
                self.db.commit_transaction(int(sample.split("_")[-1]), str(path), False)
            return path
        except MySQLError as e:
            self.logger.error(f"MySQL error: {e}")
            self.db.db.rollback()
            return None


if __name__ == "__main__":
    sample_reader = SampleReader(0, 'temp/samples')
    data = sample_reader.read(100, 0.1, duplicate_flag=True, duplicate=58)
    print(data)
