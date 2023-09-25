import serial
import time
import logging
import threading

logger = logging.getLogger(__name__)


class ArduinoController:
    """
    Controller for the Arduino MEGA. Mainly used to actuate solenoids via relays connected to digital outputs.
    May be extended in the future to accommodate more pins, functions, etc.
    Controls Arduino via serial communication.
    """
    XRF_DOOR_COMMAND = "XRF_DOOR_STATUS"

    def __init__(self, com_port="COM5", magnet_present=4.9, no_magnet_present=2.6):
        """
        Constructor for the ArduinoController. Doesn't need to do too much.
        """
        self.arduino = None
        self.lock = threading.Lock()
        logger.debug("Setting up Arduino...")
        self.connect(com_port)
        self.magnet_present = magnet_present
        self.no_magnet_present = no_magnet_present

    def __del__(self):
        """
        Destructor for the Arduino connection.
        """
        if self.arduino:
            self.arduino.close()
            logger.debug("Arduino connection closed.")

    def connect(self, port):
        """
        Attempt to establish a connection to the provided serial port.

        Parameters:
            port - Name of serial port to connect to.
        """
        logger.debug("Connecting to Arduino over serial.")
        self.arduino = serial.Serial(port,
                                     baudrate=115200,
                                     bytesize=serial.EIGHTBITS,
                                     parity=serial.PARITY_NONE,
                                     stopbits=serial.STOPBITS_ONE,
                                     timeout=1,
                                     xonxoff=0,
                                     rtscts=0)
        self.arduino.write(str.encode("PING\n"))
        # read until message is received to ensure that operation carries out properly.
        self.arduino.read_until(str.encode("\n"))

    def is_xrf_door_open(self):
        """
        Checks if the XRF door is open.
        Typical operation:
            If XRF door is open upper sensor will return ~4.97V, lower sensor will return ~2.51V
            If XRF door is closed sensor will return ~2.51V, lower sensor will return ~4.97V

        Returns: True if door is detected open via both sensors
                 False if door is detected closed via both sensors
                 None if sensor data conflicts.
        """
        with self.lock:
            self.arduino.write(str.encode(f"{self.XRF_DOOR_COMMAND}\n"))
            message = self.arduino.read_until(str.encode("\n"))
            upper, lower = message.decode("utf-8").split(",")
            if float(upper) > self.magnet_present and float(lower) < self.no_magnet_present:
                return True
            elif float(upper) < self.magnet_present and float(lower) > self.no_magnet_present:
                return False
            else:
                return None


if __name__ == "__main__":
    ard = ArduinoController()
    while True:
        logger.debug(ard.is_xrf_door_open())
        time.sleep(1)
