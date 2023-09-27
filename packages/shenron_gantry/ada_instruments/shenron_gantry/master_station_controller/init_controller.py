# Python package imports
import logging

# Zaber imports
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException
from zaber_motion.exceptions.no_device_found_exception import NoDeviceFoundException

# Local imports

from ada_instruments.shenron_gantry.gantry_controller.motor_controller import MotorController, EmulatedMotorController
from ada_instruments.shenron_gantry.gantry_controller import Gantry
from .shenron_config import shenron_config


logger = logging.getLogger(__name__)


class InitController:
    """
    Main class for central control, based on the old GUIController, but
    without all the fuss for starting and maintaining an active GUI.
    """
    def __init__(self) -> None:
        """
        Initialise the various controllers.
        """
        self.controllers = {}
        self.emulated = True
        self.init_all()

    def init_all(self) -> None:
        self.init_gantry()

    def init_motors(self) -> None:
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            # connection = Connection.open_serial_port("COM8") # For Daniel's CAD PC
            # connection = Connection.open_serial_port("COM5") # For Daniel's laptop
            # connection = Connection.open_serial_port("COM12") # For spraycoater PC
            # connection = Connection.open_serial_port("COM15")  # For spraycoater PC, anker hub #2
            connection = Connection.open_serial_port("COM3") # For imaging station PC
            # connection = Connection.open_serial_port("/dev/ttyACM0")
            self.controllers["motors"] = MotorController(connection)
            self.emulated = False
        except NoDeviceFoundException as e:
            logger.exception(e)
            logger.info("Continuing using emulated motor controller.")
            self.controllers["motors"] = EmulatedMotorController(num_devices=1, num_axes=7)
        except ConnectionFailedException as e:
            logger.exception(e)
            logger.info("Continuing using emulated motor controller.")
            self.controllers["motors"] = EmulatedMotorController(num_devices=1, num_axes=7)

    def init_gantry(self):
        """
        Initialize motors of gantry. Defaults to slow speed setting.
        """
        self.init_motors()
        try:
            self.controllers["gantry"] = Gantry(motors=self.controllers["motors"], gantry_config=shenron_config)
        except Exception as e:
            logger.exception("Unable to instantiate gantry...")



