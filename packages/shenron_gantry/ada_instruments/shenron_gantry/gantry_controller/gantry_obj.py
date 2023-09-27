from .pose_obj import Pose, Increment, GantryState
from collections import defaultdict
from .kinematics_wrapper import KinematicsWrapper
import logging
logger = logging.getLogger(__name__)


class Gantry(KinematicsWrapper):
    """
    Gantry object that provides methods and attributes for controlling overall motion of the gantry.

    Methods of a class can be obtained by:

        method_list = [func for func in dir(self.controllers["motors"]) if callable(getattr(self.controllers["motors"], func))]
        print(method_list)

    Notable methods available to self.controllers["motors"]:
    'get_axis_names', 'get_axis_types', 'get_busy_list', 'get_num_axes',
    'get_positions', 'get_speeds', 'get_units', 'home_all_axes',
    'home_axis', 'is_busy', 'is_busy_any', 'jog',
    'move_absolute', 'move_relative', 'set_length_unit', 'set_speed', 'stop'
    """

    def __init__(self, motors=None, gantry_config=None):
        """
        Save prior limits and set new limits for gantry station
        Set initial flags
        """
        if motors is None:
            raise ValueError("No motors provided")
        if gantry_config is None:
            raise ValueError("No gantry configuration provided")

        KinematicsWrapper.__init__(self)

        self.motors = motors
        self.config = gantry_config

        self.curr = GantryState()
        self.next = GantryState()
        self.inc = Increment()

        self.init_gantry_dicts()

        self.is_homed = False
        self.original_motor_settings = defaultdict(dict)

        self.save_limits()

    def __del__(self):
        """
        Destructor
        Restores original motor limits and disconnects the motors
        """
        logger.info("Gantry deleted")
        self.restore_limits()
        try:
            self.motors.close()
        except:
            logger.exception("Couldn't close motors")

    def init_gantry_dicts(self):

        self.curr.init_joints(self.config.j_types)
        self.next.init_joints(self.config.j_types)

        for key, val in self.config.DH.items():
            self.curr.DH[key] = val
            self.next.DH[key] = val

        self.DH_map = self.config.DH_map
        self.inv_kin_function = self.config.inv_kin_function

        self.offsets = self.config.offsets
        self.tool_centre = self.config.tool_centre
        self.planar_correction = self.config.handoff_correction

    def save_limits(self):
        """
        Saves original motor limits and replaces them with limits defined in gantry_config
        """
        logger.debug("Saving original motor limit values.  Writing new limits...")
        for key, val in self.config.j_index.items():
            self.original_motor_settings["limit_min"][key] = self.motors.get_min_limit(val)
            self.motors.set_min_limit(val, self.config.min_limits[key], units=self.config.zaber_units[key])
            self.original_motor_settings["limit_max"][key] = self.motors.get_max_limit(val)
            self.motors.set_max_limit(val, self.config.max_limits[key], units=self.config.zaber_units[key])

    def restore_limits(self):
        """
        Return motor limits to its original values.
        """
        logger.debug("Returning motors to old limit values...")
        for key, val in self.config.j_index.items():
            self.motors.set_min_limit(val, self.original_motor_settings["limit_min"][key])
            self.motors.set_max_limit(val, self.original_motor_settings["limit_max"][key])

    def move_to_next_pose(self, wait_until_idle=False):
        """
        Moves the nozzle to a specified location and orientation.
        Note: this function uses values in [mm] and [rad]
        Returns boolean if successful move or not (to be used when sequencing moves)
        """

        self.get_joints_from_pose_err(self.next)

        if self.check_motor_val(self.next.joints) is True:
            for type in self.next.joints:
                for key, val in self.next.joints[type].items():
                    self.motors.move_absolute(self.config.j_index[key], round(val, 4), self.config.units[key], wait_until_idle=False)

            if wait_until_idle:
                for axis in self.motors.axes_list:
                    try:
                        axis.wait_until_idle()
                    except:
                        print("wait_until_idle() failed for axis", axis)

            self.correct_joint_error()

            self.update_pose()
            isSuccessful = True
        else:
            logger.error("This pose puts motor(s) outside limits")
            isSuccessful = False

        return isSuccessful

    def move_by_inc(self, wait_until_idle=False):
        """
        Moves the nozzle by values in increment object (XYZ and rotation about XYZ axes of fixed reference frame.
        """

        self.update_pose()
        self.get_joint_from_inc(self.curr, self.next, self.inc)

        if self.check_motor_val(self.next.joints) is True:
            for type in self.next.joints:
                for key, val in self.next.joints[type].items():
                    self.motors.move_absolute(self.config.j_index[key], val, self.config.units[key], wait_until_idle=False)

            if wait_until_idle:
                for axis in self.motors.axes_list:
                    try:
                        axis.wait_until_idle()
                    except:
                        logger.warning("wait_until_idle() failed for axis", axis)

            self.correct_joint_error()

            self.update_pose()
            isSuccessful = True
        else:
            print("ERROR: This pose puts motor(s) outside limits")
            isSuccessful = False

        return isSuccessful

    def update_pose(self):
        """
        Using the current motor positions, updates the curr_pos attribute accordingly.
        """
        for axis in self.motors.axes_list:
            try:
                axis.wait_until_idle()
            except:
                logger.warning("wait_until_idle() failed for axis", axis)

        self.get_motor_val(lin_units="mm", rot_units="rad")
        self.get_pose_from_joints(self.curr)

    def get_motor_val(self, lin_units="mm", rot_units="rad"):
        """
        Updates curr.joints with the values read directly from the motor in the given units
        :param lin_units: Key for the linear units
        :param rot_units: Key for the rotary units
        """
        logger.debug("Checkpoint: gantry.get_motor_val()")
        vals = self.motors.get_positions(units=lin_units, units_rot=rot_units)

        for type in self.curr.joints:
            for key in self.curr.joints[type]:
                self.curr.joints[type][key] = vals[self.config.j_index[key]]

        logger.debug(self.curr.joints)

    def check_motor_val(self, next_joints):
        """
        Checks if new motor values are within the motor limits.  If a command is executed to the motor outside of its travel, it will return BADDATA and crash the program.
        Use function to raise exceptions when moving the motors.
        Parameter:
            new_motor_vals - dictionary containing joint axis and value (in mm and rad), separated by joint type (linear, rotary, other/redundant)
        Returns:
            isValid - Boolean; if motor values are valid or not
        """
        isValid = True

        for type in next_joints:
            for key, val in next_joints[type].items():
                if val < self.config.min_limits[key] or val > self.config.max_limits[key]:
                    isValid = False
                    logger.debug("Past limits:", key, val)
                    break

        return isValid

    def correct_joint_error(self):
        """
        Corrects for imprecision in y using y_fine axis
        """
        logger.debug("Checkpoint: gantry.correct_joint_error()")

        for i, key in enumerate(self.config.error["target_keys"]):
            try:
                self.motors.axes_list[self.config.j_index[key]].wait_until_idle()
            except:
                logger.warning("wait_until_idle() failed for axis", key)

        self.get_motor_val(lin_units="mm", rot_units="rad")
        err = defaultdict()
        for type, joints in self.next.joints.items():
            for key, val in joints.items():
                err[key] = val - self.curr.joints[type][key]
        for i, key in enumerate(self.config.error["target_keys"]):
            self.motors.move_absolute(self.config.j_index[self.config.error["correction_keys"][i]], round(err[key], 4), self.config.units[self.config.error["correction_keys"][i]], wait_until_idle=True)

    def home(self):
        """
        Homes all axes of the gantry
        """

        self.motors.home_axis(id=self.config.j_index["z"], wait_until_idle=True)
        self.motors.home_axis(id=self.config.j_index["x"], wait_until_idle=True)

        self.motors.home_all_axes()
        # Move to 0 position
        for key, offset in self.offsets["motor"].items():
            axis = self.motors.axes_list[self.config.j_index[key]]
            axis.move_absolute(offset, unit=self.config.zaber_units[key], wait_until_idle=False)

        for axis in self.motors.axes_list:
            axis.wait_until_idle()

        self.update_pose()
        self.is_homed = True

    def jog_axis(self, joint_axis, jog_speed, FWD=True):
        """
        Jogs axis according to motor speed
        """
        if FWD is False:
            speed = -1 * jog_speed * self.offsets["coord_dir"][joint_axis]
            logger.info("moving REV at", speed)
        else:
            speed = jog_speed * self.offsets["coord_dir"][joint_axis]
            logger.info("moving FWD at", speed)

        self.motors.jog(self.config.j_index[joint_axis], speed, self.config.units[joint_axis])

    def stop(self):
        """
        Stops motion of the gantry.  Does not execute if a "wait_until_idle=True" function is active.
        """

        for id in self.config.j_index:
            self.motors.stop(id)

        self.update_pose()

    def stop_axis(self, joint_axis):
        """
        Stops single axis.  Used to stop the "jog_axis()" function.
        """
        self.motors.stop(self.config.j_index[joint_axis])
        self.update_pose()

    def set_speeds(self, speeds):
        """
        Sets speed of each motor
        Parameters:
            speeds - dictionary of speed for each motor axis, in [mm/s] and [rad/s]
        """

        for key, val in speeds.items():
            self.motors.axes_list[self.config.j_index[key]].settings.set("maxspeed", val, self.config.zaber_speed_units[key])

    def set_accel(self, accel):
        """
        Sets acceleration/deceleration of each motor
        """
        for key, val in accel.items():
            self.motors.axes_list[self.config.j_index[key]].settings.set('accel', val, self.config.zaber_accel_units[key])

    def change_tool_centre(self, x, y, z):
        """
        Shifts the tool_centre to XYZ (relative to tool origin) and recalculates the pose.
        :param x:
        :param y:
        :param z:
        :return:
        """

        self.tool_centre["x"] = x
        self.tool_centre["y"] = y
        self.tool_centre["z"] = z

        self.update_pose()

    def change_handoff_correction(self, x, y, theta, isRad = True):
        """
        Shifts the active tool by XY and rotates by theta [rad]
        """

        self.handoff_correction["x"] = x
        self.handoff_correction["y"] = y
        if isRad:
            self.handoff_correction["theta"] = theta
        else:
            self.handoff_correction["theta"] = theta * 3.141592653 / 180

        self.update_pose()

