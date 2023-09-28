import logging
from zaber_motion.ascii import Connection
from zaber_motion.exceptions.connection_failed_exception import ConnectionFailedException
from zaber_motion.exceptions.no_device_found_exception import NoDeviceFoundException

from ada_instruments.shenron_gantry.gantry_controller import Pose, Increment
from ada_instruments.shenron_gantry.gantry_controller.motor_controller import MotorController, EmulatedMotorController
from ada_instruments.shenron_gantry.gantry_controller import Gantry
from .shenron_config import shenron_config

from .gantry_station_parameters import speeds, poses, acceleration
import copy
import os
import time


logger = logging.getLogger(__name__)


class GantryStationController:
    """
    This class defines the primary methods and attributes used to execute sequences and high-level functionality of
    the gantry station.  This class coordinates the gantry motion with the individual instruments on the deck.

    Inheritance:
        InitController - generic controller class that has initialization methods for multiple types of devices.

    Attributes:
        origin - Pose() object defining the 0 position
        retract, advance - Increment() objects defining the motions before and after a safe increment
        isBusy - Boolean that is set while gantry is moving
        isHomed - Boolean that indicates if the gantry has been homed.  Restricts other movement commands until set

    Methods:
        go_to_origin()      - Moves gantry tool directly to origin at FAST setting (safe sequence)
        standby()           - Moves gantry tool directly to handoff pose for UR5e handoff
        _go_to()            - Moves gantry to given pose (Pose() object) using safe travel sequence
        _move_by()          - Moves gantry by given increment (Increment() object) using safe travel sequence
        _go_to_new_centre() - Shifts active frame from tool frame by x, y, z amount and readjusts the gantry's position
        _reset_tool_centre()- Realigns active frame with the tool frame
        _go_advance()       - Increase by adv increment
        _go_retract()       - Decrease by ret increment
        home()              - Homes all motors, then moves the gantry tool to origin.
        set_speed_mode()    - changes the speed settings of the motor to SLOW or FAST
        do_probe()          - Executes probe measurement sequence (single or arrayed measurements)
        do_microscope()     - Executes microscope sequence (single or arrayed image capture)
        do_contact_angle()  - Executes contact angle sequence

    Example of sample:

    sample["data"]["tasks"]: [  {   "task_name": "gantry",
                                    "task_data": {  "operation" : [    {"operation_name": "probe", "hold_time" : 5},
                                                                        {"operation_name": "microscope", "reflector": "DF", "obj": "5x"}
                                                                    ]
    """

    def __init__(self):
        self.speedmode = "fast"
        self.accelmode = "default"

        self.name = "Shenron"
        motors = self.init_motors()
        try:
            self.controller = Gantry(motors=motors, gantry_config=shenron_config)
        except Exception as e:
            logger.exception("Unable to instantiate gantry...")

        self.__origin = Pose({
            "x": 0,
            "y": 0,
            "z": 0,
            "x_rot": 0,
            "y_rot": 0,
            "z_rot": 0
        },
            "mm", "deg")
        self.__retract = Increment({
            "x": 0,
            "y": 0,
            "z": -2,
            "x_rot": 0,
            "y_rot": 0,
            "z_rot": 0
        },
            "mm", "deg")
        self.__advance = Increment({
            "x": 0,
            "y": 0,
            "z": 2,
            "x_rot": 0,
            "y_rot": 0,
            "z_rot": 0
        },
            "mm", "deg")
        self.isBusy = False
        self.isHomed = False
        self.running = True

    @staticmethod
    def init_motors():
        """
        Start the Zaber connection, and initialise the motor controller.
        If no stages are connected, initialise an emulated motor controller.
        """
        try:
            connection = Connection.open_serial_port("COM3")  # For imaging station PC
            motors = MotorController(connection)
        except NoDeviceFoundException as e:
            logger.exception(e)
            logger.info("Continuing using emulated motor controller.")
            motors = EmulatedMotorController(num_devices=1, num_axes=7)
        except ConnectionFailedException as e:
            logger.exception(e)
            logger.info("Continuing using emulated motor controller.")
            motors = EmulatedMotorController(num_devices=1, num_axes=7)

        return motors

    def go_to(self, pose):
        pose = {
            "x": pose[0],
            "y": pose[1],
            "z": pose[2],
            "x_rot": pose[3],
            "y_rot": pose[4],
            "z_rot": pose[5],
        }
        self._go_to(pose)

    def get_current_pose(self):
        return [self.controller.curr.pose.x("mm"), self.controller.curr.pose.y("mm"), self.controller.curr.pose.z("mm"),
                self.controller.curr.pose.x_rot("deg"), self.controller.curr.pose.y_rot("deg"), self.controller.curr.pose.z_rot("deg")]

    def _go_to(self, new_pose):
        """
        Moves gantry in safe sequence to new pose.
        Parameters:
            new_pose - Pose() object containing values for the next pose
        """
        if self.isHomed is True:
            self.isBusy = True
            logger.debug("Unsafe travelling to new pose...")
            self.set_speed(speedmode=self.speedmode)
            self.set_accel(accelmode=self.accelmode)
            if isinstance(new_pose, Pose):
                self.controller.next.pose.set_pose(new_pose.get_pose())
            else:
                self.controller.next.pose.set_pose(new_pose)  # pose will be a dict
            self.controller.move_to_next_pose(wait_until_idle=True)

            logger.debug("Ready")
            self.isBusy = False
        else:
            logger.error("Gantry is not yet homed")

    def home(self):
        """
        Homes all motors
        """
        self.isBusy = True
        logger.debug("Homing...")

        self.set_speed(speedmode="home")
        self.set_accel(accelmode="default")
        try:
            self.controller.home()
        except Exception as e:
            logger.exception("Gantry home failed or was interrupted")
        logger.debug("Ready")
        self.isBusy = False
        self.isHomed = True

    def set_speed(self, speedmode="slow"):
        """
        Sets speed of motors to either it's fast setting or slow setting
        :param speedmode: Str matching the following keys found in the "speeds" dictionary of gantry_station_parameters.py:
                            "slow"
                            "fast"
                            "shift_slow"
                            "shift_fast"
                            "home"
        """
        if speedmode in speeds.keys():
            self.controller.set_speeds(speeds[speedmode])
        else:
            self.controller.set_speeds(speeds["slow"])
            logger.warning("Entered speed mode does not exist - setting to SLOW")

    def set_accel(self, accelmode="default"):
        """
        Sets accel of motors to defined settings in gantry_station_parameters
        """
        if accelmode in acceleration.keys():
            self.controller.set_accel(acceleration[accelmode])
        else:
            self.controller.set_accel(acceleration["default"])
            logger.warning("Entered acceleration mode does not exist - setting to DEFAULT")

    @property
    def is_running(self):
        return self.running
