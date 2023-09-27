from numpy import pi
from collections import defaultdict

mm_conversion = {
    "nm": 1E-6,
    "um": 1E-3,
    "mm": 1,
    "cm": 1E1,
    "m": 1E3
}

deg_conversion = {
    "deg": 1,
    "rad": 180 / pi
}


class Pose:
    """
    Location (X, Y, Z) and orientation (x_rot, y_rot, z_rot) values for a specific location in the gantry workspace.
    These parameters are with respect to the fixed gantry reference frame, i.e. the tool position at home = (0,0,0,0,0,0).

    Use cases:
        Current tool pose
        Pose to conduct microscope measurement
        Pose to conduct probe measurement
        etc.

    Attributes:
        pos - absolute position of XYZ in fixed gantry reference frame
        ori - absolute rotation about XYZ axes in fixed gantry reference frame
        units_pos - units for pos
        units_ori - units for ori

    Methods:
        __init__() - instantiates pose with optional initial values and units
        set_pose() - overwrites pose with input values and units (optional)
        get_pose() - returns pose in current units or input unit (optional)
        set_lin_axis() - overwrites a single translation axis position, converted from input unit to existing current unit
        set_rot_axis() - overwrites a single rotational axis position, converted from input unit to existing current unit
        x(), y(), z()
        x_rot(), y_rot(), z_rot() - convenience function to get pose value of a particular axis with respect to fixed gantry frame

    """

    def __init__(self, init_pose=None, lin_units="mm", rot_units="rad"):
        self.pos = {  # absolute position of the tool
            "x": 0,
            "y": 0,
            "z": 0
        }
        self.ori = {  # orientation of the tool about fixed gantry reference frame
            "x_rot": 0,
            "y_rot": 0,
            "z_rot": 0
        }
        self.units_pos = lin_units
        self.units_ori = rot_units

        if init_pose:
            for key in self.pos.keys():
                self.pos[key] = init_pose[key]
            for key in self.ori.keys():
                self.ori[key] = init_pose[key]

    def set_pose(self, pose, lin_units="mm", rot_units="deg"):

        for key in self.pos.keys():
            self.pos[key] = pose[key]
        for key in self.ori.keys():
            self.ori[key] = pose[key]

        self.units_pos = lin_units
        self.units_ori = rot_units

    def get_pose(self, lin_units="mm", rot_units="deg"):
        """
        Returns dictionary of the current pose in the specified units

        :param lin_units: key of the linear units
        :param rot_units: key of the rotary units
        :return pose: dictionary of pose values
        """

        pose = defaultdict(dict)

        for key, pos in self.pos.items():
            pose[key] = pos * mm_conversion[self.units_pos] / mm_conversion[lin_units]
        for key, ori in self.ori.items():
            pose[key] = ori * deg_conversion[self.units_ori] / deg_conversion[rot_units]

        return pose

    def get_unit(self, key):
        """
        Gets unit of a particular axis
        """
        if key in self.pos.keys():
            unit = self.units_pos
        elif key in self.ori.keys():
            unit = self.units_ori
        else:
            unit = None

        return unit

    def set_lin_axis(self, key, val, unit=None):
        self.pos[key] = val

        if unit:
            self.pos[key] = val * mm_conversion[unit] / mm_conversion[self.units_pos]

    def set_rot_axis(self, key, val, unit=None):
        self.ori[key] = val

        if unit:
            self.ori[key] = val * deg_conversion[unit] / deg_conversion[self.units_ori]

    def get_lin_axis(self, key, unit=None):

        if unit:
            val = self.pos[key] * mm_conversion[self.units_pos] / mm_conversion[unit]
        else:
            val = self.pos[key]
        return val

    def get_rot_axis(self, key, unit=None):
        if unit:
            val = self.ori[key] * deg_conversion[self.units_ori] / deg_conversion[unit]
        else:
            val = self.ori[key]
        return val

    def x(self, unit=None):

        if unit:
            x = self.pos["x"] * mm_conversion[self.units_pos] / mm_conversion[unit]
        else:
            x = self.pos["x"]

        return x

    def y(self, unit=None):
        if unit:
            y = self.pos["y"] * mm_conversion[self.units_pos] / mm_conversion[unit]
        else:
            y = self.pos["y"]
        return y

    def z(self, unit=None):
        if unit:
            z = self.pos["z"] * mm_conversion[self.units_pos] / mm_conversion[unit]
        else:
            z = self.pos["z"]
        return z

    def x_rot(self, unit=None):
        if unit:
            x_rot = self.ori["x_rot"] * deg_conversion[self.units_ori] / deg_conversion[unit]
        else:
            x_rot = self.ori["x_rot"]
        return x_rot

    def y_rot(self, unit=None):
        if unit:
            y_rot = self.ori["y_rot"] * deg_conversion[self.units_ori] / deg_conversion[unit]
        else:
            y_rot = self.ori["y_rot"]
        return y_rot

    def z_rot(self, unit=None):
        if unit:
            z_rot = self.ori["z_rot"] * deg_conversion[self.units_ori] / deg_conversion[unit]
        else:
            z_rot = self.ori["z_rot"]
        return z_rot


class Increment:
    """
    Object that holds a particular incremental value for each axis (3 translation, 3 rotation) about the fixed gantry
    reference frame.

    Use cases:
        Preset 90 degree rotation
        Present fine motion increment (for stitching of microscope images)
        Clearance increment ensure slide doesn't hit anything before motion (ex/ lowers itself prior to microscope objective change)

    Attributes:
        lin - linear increment of position with respect to fixed gantry reference frame (in XYZ axes)
        rot - rotational increment of orientation with respect to fixed gantry reference frame (about XYZ axes)
        units_lin - units for lin
        units_rot - units for rot

    Methods:
        __init__() - instantiates increment with optional initial values and units
        set_inc() - overwrites increment with input values and units (optional)
        get_inc() - returns increment in current units or input unit (optional)
        set_lin_axis() - overwrites a single translation axis increment, converted from input unit to existing current unit
        set_rot_axis() - overwrites a single rotational axis increment, converted from input unit to existing current unit
    """

    def __init__(self, init_inc=None, lin_units="mm", rot_units="deg"):
        self.lin = {  # absolute position of the tool
            "x": 0,
            "y": 0,
            "z": 0
        }
        self.rot = {  # orientation of the tool about fixed gantry reference frame
            "x_rot": 0,
            "y_rot": 0,
            "z_rot": 0
        }
        self.units_lin = lin_units
        self.units_rot = rot_units

        if init_inc:
            for key in self.lin:
                self.lin[key] = init_inc[key]
            for key in self.rot:
                self.rot[key] = init_inc[key]

    def set_inc(self, inc, lin_units="mm", rot_units="deg"):
        for key in self.lin.keys():
            self.lin[key] = inc[key]
        for key in self.rot.keys():
            self.rot[key] = inc[key]

        self.units_lin = lin_units
        self.units_rot = rot_units

    def get_inc(self, lin_units="mm", rot_units="deg"):
        inc_lin = self.lin
        inc_rot = self.rot

        if lin_units != "mm":
            for key in inc_lin.keys():
                inc_lin[key] = self.lin[key] * mm_conversion[self.units_lin] / mm_conversion[lin_units]

        if rot_units != "deg":
            for key in inc_rot:
                inc_rot[key] = self.rot[key] * deg_conversion[self.units_rot] / deg_conversion[rot_units]

        # Merge and return position and orientation dictionaries
        inc = inc_lin
        inc.update(inc_rot)

        return inc

    def set_lin_axis(self, key, val, unit=None):
        self.lin[key] = val

        if unit:
            self.lin[key] = val * mm_conversion[unit] / mm_conversion[self.units_lin]

    def set_rot_axis(self, key, val, unit=None):
        self.rot[key] = val

        if unit:
            self.rot[key] = val * deg_conversion[unit] / deg_conversion[self.units_rot]

    def get_lin_axis(self, key, unit=None):

        if unit:
            val = self.lin[key] * mm_conversion[self.units_lin] / mm_conversion[unit]
        else:
            val = self.lin[key]
        return val

    def get_rot_axis(self, key, unit=None):
        if unit:
            val = self.rot[key] * deg_conversion[self.units_rot] / deg_conversion[unit]
        else:
            val = self.rot[key]
        return val


class GantryState:
    """
    Object that contains information associated with a particular state of a gantry robot system.

    Attributes:
        pose - Pose() object describing the tool pose associated with the joint values
        joints - dictionary of the prismatic and rotary joints of the gantry
        joints_DH - joint values converted to be suitable to be used in a DH table
        DH - populated DH table associated with the gantry pose/joints

    """

    def __init__(self):
        self.pose = Pose()
        self.joints = {
            "lin": {},
            "rot": {},
            "other": {}
        }
        self.joints_DH = {
            "lin": {},
            "rot": {},
            "other": {}
        }
        self.DH = {
            "r": [],
            "alpha": [],
            "d": [],
            "theta": []
        }

    def init_joints(self, joint_types):
        """
        Initializes joints and joints_DH dictionary keys.
        :param joint_types: dictionary of joint types where each item contains a list of the joint keys for that type (i.e. linear, rotary, or other/redundant)
        """

        for joint, type in joint_types.items():
            self.joints[type][joint] = 0
            self.joints_DH[type][joint] = 0
