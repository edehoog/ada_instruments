from zaber_motion import Units
import random
import logging
log = logging.getLogger(__name__)


class EmulatedMotorController:
    """
    Class to emulate the motor controller, so that GUI functionality
    can still be tested when not connected to any stages.
    Devices to axes relationship is 1-to-many.

    Class attributes:
        num_devices - Number of devices to emulate.
        num_axes - Number of stages to emulate.
    """
    def __init__(self, num_devices=0, num_axes=0) -> None:
        """ Initialize the emulator """
        self.num_devices = num_devices
        self.num_axes = num_axes
        self.speeds = [1]*num_axes
        self.units_list = ["nm"]*num_axes
        self.axes_list = []
        for i in range(self.num_axes):
            self.axes_list.append(EmulatedAxis(i))
            # self.axes_list.append("Axis {}".format(i+1))
            # self.axes_list.append("Axis {}".format(i+1))
        log.info(self.get_axis_names())

    def get_positions(self, units=None, units_rot=None):
        log.debug("EmulatedMotorController::get_positions()")
        positions = []
        for axis in self.axes_list:
            positions.append(axis.pos)
        log.debug(positions)
        return positions

    def get_units(self):
        return self.units_list

    def get_speeds(self):
        return self.speeds

    def move_relative(self, id, distance, units, wait_until_idle=False) -> None:
        """ Relative movement response """
        log.info("EmulatedMotorController::move()")
        log.info("id={}, distance={}, units={}".format(id, distance, units, wait_until_idle))

    def jog(self, id, speed, units, wait_until_idle=False) -> None:
        """ Jogging movement response """
        log.info("EmulatedMotorController::jog()")
        # print("id={}, speed={}, units={}".format(id, speed, units, wait_until_idle))
        log.info("Jogging disabled for emulated motors")

    def get_num_axes(self) -> int:
        """ Returns number of detected axes """
        return self.num_axes

    # def set_length_units(self, zaber_units):
    #     self.units = zaber_units

    def set_length_unit(self, id, unit):
        self.units_list[id] = unit

    def move_absolute(self, id, location, units, wait_until_idle=False) -> None:
        """ Absolute movement response """
        log.info("MotorController::move_absolute()")
        self.axes_list[id].move_absolute(round(location, 4), units, wait_until_idle=wait_until_idle)
        log.info("id={}, location={}, units={}".format(id, location, units, wait_until_idle))

    def stop(self, id) -> None:
        """ Motor stop response """
        log.info("MotorController::stop()")
        # print("id={}".format(id))

    def get_axis_names(self):
        return [axis.name for axis in self.axes_list]
        # return self.axes_list

    def set_speed(self, id=0, speed=0, unit="nm"):
        log.info("MotorController::set_speed()")
        log.info("id={}, speed={}, unit={}".format(id, speed, unit))
        self.speeds[id] = speed
        self.units_list[id] = unit

    def get_axis_types(self):
        axis_types = []
        for axis in self.axes_list:
            axis_types.append(random.randint(1, 2))
        return axis_types

    def home_axis(self, id=0, wait_until_idle=False):
        self.axes_list[id].home(wait_until_idle=wait_until_idle)
        log.info("Axis ", id+1, "homed")

    def home_all_axes(self):
        for axis in self.axes_list:
            axis.home()
        log.info("All axes homed")

    def is_busy(self, axis_ind):
        return self.axes_list[axis_ind].is_busy()

    def is_busy_any(self):
        return any(self.get_busy_list())

    def get_busy_list(self):
        return [False for i in range(len(self.axes_list))]

    def set_min_limit(self, id=0, limit=0, units=Units.NATIVE):
        log.info("Set id {} minimum to {} {}.".format(id, limit, units))

    def set_max_limit(self, id=0, limit=0, units=Units.NATIVE):
        log.info("Set id {} maximum to {} {}.".format(id, limit, units))

    def get_min_limit(self, id=0):
        return 0

    def get_max_limit(self, id=0):
        return 100


class EmulatedAxis():
    """
    Emulated Zaber motor axis.  Assumes pos is in radians
    """

    def __init__(self, id):
        self.name = "Axis {}".format(id)
        self.settings = EmulatedSettings()
        self.pos = 0

    def home(self, wait_until_idle=False):
        log.info("Homing {}".format(self.name))
        self.pos = 0

    def wait_until_idle(self):
        pass

    def move_absolute(self, val, unit=None, wait_until_idle=False):
        log.info("Moving {} to {}".format(self.name, val))
        self.pos = val

    def is_busy(self):
        return False


class EmulatedSettings():
    def set(self, arg, val, unit):
        log.info("Setting {} as {} in {}".format(arg, val, unit))
