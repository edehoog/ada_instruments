import threading
import logging
import serial
import time

logger = logging.getLogger(__name__)


class VialTower:
    def __init__(self, com_port=None, baudrate=115200):
        self.arduino = None
        self.lock = threading.Lock()
        self.logger = logger.getChild(self.__class__.__name__)
        self.connect(com_port, baudrate)

    def __del__(self):
        """
        Destructor for the Arduino connection.
        """
        if self.arduino:
            self.arduino.close()
            logger.debug("Arduino connection closed.")

    def connect(self, port, baudrate):
        """
        Attempt to establish a connection to the provided serial port.

        :port: - Name of serial port to connect to.
        """
        logger.debug("Connecting to Arduino over serial.")
        self.arduino = serial.Serial(port,
                                     baudrate=baudrate,
                                     bytesize=serial.EIGHTBITS,
                                     parity=serial.PARITY_NONE,
                                     stopbits=serial.STOPBITS_ONE,
                                     timeout=1,
                                     xonxoff=0,
                                     rtscts=0)
        self.arduino.write(str.encode("PING\n"))
        self.arduino.read_until(str.encode("\n"))

    def get_status(self, vial_tower):
        """
        Gets the status of the passed vial tower number.

        :vial_tower: vial tower matching the substation index (0-3)
        :return: True if the limit switch is triggered and false otherwise.
        """
        with self.lock:
            try:
                self.arduino.write(str.encode(f"VIAL_TOWER_{vial_tower}_STATUS\n"))
                self.arduino.flush()
                time.sleep(0.1)
                message = self.arduino.read_until(str.encode("\n"))

                print(f"Status message: {message}")

                if int(message) == 1:
                    return True
                else:
                    return False
            except Exception as e:
                self.logger.error(f"Error during serial communication: {e}")
                return False
