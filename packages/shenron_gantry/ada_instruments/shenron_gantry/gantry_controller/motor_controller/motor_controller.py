import logging

#Zaber imports
from zaber_motion import Library
from zaber_motion import Units
from zaber_motion.ascii import AxisType
from zaber_motion.exceptions.command_failed_exception import CommandFailedException
import re

from .dicts_lists import zaber_length_units, zaber_velocity_units, zaber_ang_position_units, zaber_ang_velocity_units

logger = logging.getLogger(__name__)


class MotorController():
    """
    Class to emulate the motor controller, so that GUI functionality
    can still be tested when not connected to any stages.
    Devices to axes relationship is 1-to-many.

    TODO:
    Add in a wait_until_idle option in the GUI, and make use of axis.is_busy
    or the all_axes.is_busy methods to do a sequenced move.

    Class attributes:
        axes_list - list of connected axes. Typically commands will be
        issued through here, looking for the correct axis be indexing.
    """
    def __init__(self, connection=None) -> None:
        """
        Initialise the motor controller and start a connection to
        all connected Zaber devices.

        Parameters:
            connection - Zaber connection object for communication.
        """
        logger.info("Initialise motors...")
        self.connection = connection
        Library.enable_device_db_store()
        self.connection.renumber_devices()
        device_list = self.connection.detect_devices()
        # print("Found {} devices".format(len(device_list)))
        logger.info("{} motor devices:{}".format(len(device_list), device_list))
        self.speeds = []
        self.units_list = []
        self.axes_list = []
        for device in device_list:
            for i in range(device.axis_count):
                self.axes_list.append(device.get_axis(i+1))
                self.speeds.append(10)  # 10mm/s starting speed. Maybe get this from a config file later on.
                if device.get_axis(i+1).axis_type == AxisType.LINEAR:
                    self.units_list.append(list(zaber_length_units.keys())[2]) # initialize with mm units
                elif device.get_axis(i+1).axis_type == AxisType.ROTARY:
                    self.units_list.append(list(zaber_ang_position_units.keys())[0])

        logger.info("{} motor axes:{}".format(len(self.axes_list), self.axes_list))
        # self.home_all_axes()
        # for axis in self.axes_list:
        #     # min = axis.settings.get("limit.min")
        #     # speed_in_native = axis.settings.convert_to_native_units("maxspeed",
        #     #                                                         speed, zaber_velocity_units[unit])
        #     max = axis.settings.get("limit.max")
        #     print(axis.settings.convert_from_native_units("limit.max", max, zaber_length_units["mm"]))
        # # print(self.get_serial_numbers())

    def close(self):
        """
        Close the connection
        """
        logger.info("Motor connections closed")
        self.connection.close()

    def __del__(self) -> None:
        """ Destructor to ensure that the connection is correctly ended. """
#        time.sleep(0.5)
        logger.info("Motor controller connection closed.")
        self.connection.close()

    def get_positions(self, units=None, units_rot=None):
        """
        Get the position of all axes, and return them as a list.
        """
        units_list = []
        if units is None:
            units_list = self.units_list
        elif units_rot is None:
            units_list = [units]*len(self.axes_list)
        else:
            for axis in self.axes_list:
                if axis.axis_type == AxisType.LINEAR:
                    units_list.append(units)
                elif axis.axis_type == AxisType.ROTARY:
                    units_list.append((units_rot))
        positions = []
        for i, axis in enumerate(self.axes_list):
            if axis.axis_type == AxisType.LINEAR:
                # positions.append(axis.get_position(unit=zaber_length_units[self.units_list[i]]))
                positions.append(axis.get_position(unit=zaber_length_units[units_list[i]]))
            elif axis.axis_type == AxisType.ROTARY:
                positions.append(axis.get_position(unit=zaber_ang_position_units[units_list[i]]))
                # positions.append(axis.get_position(unit=zaber_ang_position_units[self.units_list[i]]))
        return positions

    def get_units(self):
        """ Get the selected length scale of each axis as a list """
        return self.units_list

    def get_speeds(self):
        """ Get the selected speeds of each axis as a list """
        speeds = []
        for i, axis in enumerate(self.axes_list):
            # Get the speed in device native units, convert to the ones we want to use.
            unit = self.units_list[i]
            if axis.axis_type == AxisType.LINEAR:
                speeds.append(axis.settings.get("maxspeed", unit=zaber_velocity_units[unit]))
            elif axis.axis_type == AxisType.ROTARY:
                speeds.append(axis.settings.get("maxspeed", unit=zaber_ang_velocity_units[unit]))
        return speeds

    def set_length_unit(self, id, unit):
        """ Set the length unit of a specific axis """
        self.units_list[id] = unit
        self.set_speed(id, self.get_speeds()[id], unit)

    def get_axis_names(self):
        """ Get the names of the axes as a list. """
        long_names = self.axes_list
        short_names = []
        for name in long_names:
            s = str(name)
            result = re.search("\(([^\)]+)\)", s)
            short_names.append(result.group(1))
        return short_names

    def get_axis_types(self):
        axis_types = []
        for axis in self.axes_list:
            axis_types.append(axis.axis_type)
        return axis_types

    def get_num_axes(self) -> int:
        """ Accessor for the number of axes. """
        return len(self.axes_list)

    def move_relative(self, id, distance, units, wait_until_idle=False) -> None:
        """
        Relative movement response

        Parameters:
            id - The id of the axis to actuate.
            distance - The distance to move the axis.
            units - The units associated with the mvoement.
            wait_until_idle - Whether to be blocking or non-blocking.
        """
        # print("MotorController::move()")
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            axis.move_relative(distance, unit=zaber_length_units[units], wait_until_idle=wait_until_idle)
        elif axis.axis_type == AxisType.ROTARY:
            axis.move_relative(distance, unit=zaber_ang_position_units[units], wait_until_idle=wait_until_idle)

    def jog(self, id, speed, units) -> None:
        """
        Jogging movement response

        Parameters:
            id - The id of the axis to actuate.
            speed - The speed at which to move the axis.
            units - The units associated with the mvoement.
            wait_until_idle - Whether to be blocking or non-blocking.
        """
        # print("MotorController::jog()")
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            axis.move_velocity(speed, unit=zaber_velocity_units[units])
        elif axis.axis_type == AxisType.ROTARY:
            axis.move_velocity(speed, unit=zaber_ang_velocity_units[units])

    def move_absolute(self, id, location, units, wait_until_idle=False) -> None:
        """
        Absolute movement response

        Parameters:
            id - The id of the axis to actuate.
            location - The location to move the axis.
            units - The units associated with the mvoement.
            wait_until_idle - Whether to be blocking or non-blocking.
        """
        # print("MotorController::move_absolute()")
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            axis.move_absolute(round(location, 3), unit=zaber_length_units[units], wait_until_idle=wait_until_idle)
        elif axis.axis_type == AxisType.ROTARY:
            axis.move_absolute(round(location, 4), unit=zaber_ang_position_units[units], wait_until_idle=wait_until_idle)
        # print("MotorController::move_absolute() complete")

    def stop(self, id) -> None:
        """
        Motor stop response

        Parameters:
            id - The id of the axis to actuate.
        """
        print("MotorController::stop()")
        axis = self.axes_list[id]
        axis.stop()

    def set_speed(self, id=0, speed=0, unit="nm"):
        """
        Set the speed of the motor, via the maxspeed setting.

        Parameters:
            id - The id of the axis to actuate.
        """
        try:
            axis = self.axes_list[id]
            if axis.axis_type == AxisType.LINEAR:
                speed_in_native = axis.settings.convert_to_native_units("maxspeed",
                                                speed, zaber_velocity_units[unit])
            elif axis.axis_type == AxisType.ROTARY:
                speed_in_native = axis.settings.convert_to_native_units("maxspeed",
                                                speed, zaber_ang_velocity_units[unit])
            axis.settings.set("maxspeed", speed_in_native)
            self.speeds[id] = speed
        except CommandFailedException as e:
            logger.exception("Set speed failed, speed: {}, unit: {}".format(speed, unit))

    def home_axis(self, id=0, wait_until_idle=False):
        """
        Homing sequence for single axis at preset homing speed. Moves stage to home limit sensor, then to "0" position.
        Existing motor speed value will be preserved and rewritten to the motor after the homing sequence.

        Parameters:
            id - Motor ID associated with axis to be homed

            INTERNAL:
            home_speed - Speed at which the stage will move to home *NOTE: HARD-CODED*
            unit - Units for the homing speed *NOTE: HARD-CODED*
        """
        # Save existing speed, if any
        curr_speed = self.speeds[id]
        curr_unit = self.units_list[id]

        # Assign homing speeds and units
        axis = self.axes_list[id]
        if axis.axis_type == AxisType.LINEAR:
            home_speed = 10
            unit = "mm"
        elif axis.axis_type == AxisType.ROTARY:
            home_speed = 10
            unit = "deg"

        # Home axis and move to "0" position
        self.set_speed(id, home_speed, unit)
        try:
            axis.home(wait_until_idle=wait_until_idle)
            # Restore speed and unit
            self.set_speed(id, curr_speed, curr_unit)
        except Exception as e:
            logger.exception("Motor home failed or was interrupted")

    def home_all_axes(self, *args):
        """
        Homing sequence for ALL axes at homing speed.  Moves each stage to home limit sensor, then to "0" position.
        Preserves and restores pre-existing motor speed and unit values.

        Parameters:
            INTERNAL:
            home_speed - Speed at which the stage will move to home *NOTE: HARD-CODED*
            unit - Units for the homing speed *NOTE: HARD-CODED*
        """

        # Preserve existing speed & units
        # curr_speeds = self.speeds.copy()
        # curr_units = self.units_list.copy()

        # Home each axis at homing speed
        for i, axis in enumerate(self.axes_list):
            try:
                axis.home(wait_until_idle=False)
            except:
                logger.exception("Motor homing failed or was interrupted")

        for i, axis in enumerate(self.axes_list):
            try:
                axis.wait_until_idle()
            except:
                logger.warning("axis.wait_until_idle() failed for axis: ", i)
            # self.set_speed(i, curr_speeds[i], curr_units[i])

    def is_busy(self, axis_ind):
        return self.axes_list[axis_ind].is_busy()

    def is_busy_any(self):
        return any(self.get_busy_list())

    def get_busy_list(self):
        return [self.is_busy(i) for i in range(len(self.axes_list))]

    def set_min_limit(self, id=0, limit=0, units=Units.NATIVE):
        axis = self.axes_list[id]
        axis.settings.set("limit.min", limit, units)

    def set_max_limit(self, id=0, limit=0, units=Units.NATIVE):
        axis = self.axes_list[id]
        axis.settings.set("limit.max", limit, units)

    def get_min_limit(self, id=0):
        axis = self.axes_list[id]
        return axis.settings.get("limit.min")

    def get_max_limit(self, id=0):
        axis = self.axes_list[id]
        return axis.settings.get("limit.max")
