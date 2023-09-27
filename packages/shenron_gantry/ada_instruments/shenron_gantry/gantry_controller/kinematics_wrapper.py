from numpy import matmul, cos, sin, identity, arctan2, sqrt
from .pose_obj import Pose
import logging
logger = logging.getLogger(__name__)


class KinematicsWrapper:
    """
    Wrapper for computing forward and reverse kinematics.
    **NOTE: All angles must be in RADIANS**

    Attributes:
        tool_centre:    XYZ offset from the original tool frame to an offset tool frame (the point that is treated as the tool centre - centre of positioning, centre of rotation)
        offsets:        Dictionary containing constants dictated by the robot configuration:
                            DH:     Values required in the DH table for each joint to achieve a "neutral" pose (i.e. Difference between zero-value of motors and the corresponding values in the DH table)
                            base:   XYZ offset between the fixed base frame and the fixed tool origin
                            motor:  Additional offset to set the origin pose away from home pose (zero-value of motors).  If these offsets are 0, Origin pose = Home pose.  Must be larger than the tool_centre offset.
                            coord_dir:  1 or -1 to maintain or flip the direction of the motor with respect to the tool frame.

    Methods:
        get_pose_from_joints():
        get_joints_from_pose_err():
        get_joint_from_inc():

        joints_to_joints_DH():
        fwd_kinematics():
        T_mat():
        update-DH():            Updates DH table with joints_DH variables

        ** To be implemented by inheritance classes: **
        pose_to_joints_DH():    Reverse kinematics to obtain DH parameter inputs from pose values


    """

    def __init__(self):

        self.tool_centre = {
            "x": 0,
            "y": 0,
            "z": 0
        }
        self.handoff_correction = {
            "x": 0,
            "y": 0,
            "theta": 0
        }
        self.offsets = {
            "DH": {},
            "base": {"x": 0, "y": 0, "z": 0},
            "motor": {},
            "coord_dir": {},
            "tool_ref": {"x": 0, "y": 0, "z": 0},
            "sample_centre": {"x": 0, "y": 0, "z": 0}
        }

        self.DH_map = {
            "d": [],
            "theta": []
        }

        self.inv_kin_function = None

    def get_pose_from_joints(self, state):
        """
        Updates the pose using forward kinematics from the joint values read directly from the motors

        :param state: GantryState() object where joint values come from and where pose values are updated
        """
        logger.debug("Checkpoint: kinematics_wrapper.get_pose_from_joints()")
        self.joints_to_joints_DH(state)
        self.update_DH(state)
        state.pose = self.fwd_kinematics(state.DH)

    def joints_to_joints_DH(self, state):
        """
        Applies offsets to convert raw joint values (read directly from motors) into suitable values for populating the DH table

        :param state:   GantryState() object containing the set of joints and joints_DH values
        """

        logger.debug("Checkpoint: kinematics_wrapper.joints_to_joints_DH()")
        for key, val in state.joints["lin"].items():
            state.joints_DH["lin"][key] = (val - self.offsets["motor"][key]) / self.offsets["coord_dir"][key]

        for key, val in state.joints["rot"].items():
            state.joints_DH["rot"][key] = (val - self.offsets["motor"][key]) / self.offsets["coord_dir"][key] + self.offsets["DH"][key]

        for key, val in state.joints["other"].items():
            state.joints_DH["other"][key] = (val - self.offsets["motor"][key]) / self.offsets["coord_dir"][key]

    def fwd_kinematics(self, DH):
        """
            Computes forward kinematics from the joints_DH values to the final pose of the tool

            :param state:       GantryState() object where joints_DH values will be read from and where pose values will be written to
            :param rot_only:    True: forward kinematics are computed as if there is only rotation and no translation.
                                False: forward kinematics are computed as normal.
            :return pose:       Pose() object containing the computed pose values
            """
        logger.debug("Checkpoint: kinematics_wrapper.fwd_kinematics()")

        T = self.T_mat(DH)
        logger.debug(T)
        pose = Pose()

        pose.set_lin_axis("x", T[0][3])
        pose.set_lin_axis("y", T[1][3])
        pose.set_lin_axis("z", T[2][3])

        for key in pose.pos:
            pose.pos[key] -= self.offsets["base"][key]

        pose.set_rot_axis("x_rot", arctan2(round(T[2][1], 3), round(T[2][2], 3)))
        pose.set_rot_axis("y_rot", arctan2(round(-T[2][0], 3), round(sqrt(1-T[2][0]**2), 3)))
        pose.set_rot_axis("z_rot", arctan2(round(T[1][0], 3), round(T[0][0], 3)))

        return pose

    def update_DH(self, state, rot_only=False):
        """
        Populates DH parameters with joints_DH values.
        DH_map links the correct item in the DH table with the corresponding joint variable

        :param state: GantryState() object where joints_DH values are read from and where DH parameters are populated to
        """

        logger.debug("Checkpoint: kinematics_wrapper.update_DH()")
        for i, val in enumerate(self.DH_map["d"]):
            if val:
                if rot_only is True:
                    state.DH["d"][i] = 0
                else:
                    state.DH["d"][i] = state.joints_DH[val[0]][val[1]]

        for i, val in enumerate(self.DH_map["theta"]):
            if val:
                state.DH["theta"][i] = state.joints_DH[val[0]][val[1]]

    def T_mat(self, DH):
        """
            Computes the transformation matrix using homogeneous transformations and DH parameters.
            Tool centre offset is applied as an additional transformation matrix (translation)

            :param DH:          populated DH parameters
            :param rot_only:    True, forward kinematics are computed as if there is only rotation and no translation.
                                False, forward kinematics are computed as normal.
            :returns T:          Final transformation matrix
        """
        logger.debug("Checkpoint: kinematics_wrapper.T_mat()")

        T = identity(4)

        for r, alpha, d, theta, in zip(DH["r"], DH["alpha"], DH["d"], DH["theta"]):

            A = [[cos(theta), -sin(theta) * cos(alpha), sin(theta) * sin(alpha), r * cos(theta)],
                 [sin(theta), cos(theta) * cos(alpha), -cos(theta) * sin(alpha), r * sin(theta)],
                 [0, sin(alpha), cos(alpha), d],
                 [0, 0, 0, 1]]
            T = matmul(T, A)

        rot = [[0, 0, 1, 0],
               [0, -1, 0, 0],
               [1, 0, 0, 0],
               [0, 0, 0, 1]]

        T_wrist = matmul(T, rot)

        logger.debug("T_wrist:", T_wrist)

        tool_ref = [[1, 0, 0, self.offsets["tool_ref"]["x"]],
                    [0, 1, 0, self.offsets["tool_ref"]["y"]],
                    [0, 0, 1, self.offsets["tool_ref"]["z"]],
                    [0, 0, 0, 1]]

        T_tool_ref = matmul(T_wrist, tool_ref)

        logger.debug("T_tool_ref:", T_tool_ref)

        hc = self.handoff_correction
        sc = self.offsets["sample_centre"]
        A = identity(4)

        hc_rot = [[cos(hc["theta"]), -sin(hc["theta"]), 0, 0],
                  [sin(hc["theta"]), cos(hc["theta"]), 0, 0],
                  [0, 0, 1, 0],
                  [0, 0, 0, 1]]

        hc_lin = [[1, 0, 0, hc["x"]],
                  [0, 1, 0, hc["y"]],
                  [0, 0, 1, 0],
                  [0, 0, 0, 1]]

        A_hc = matmul(A, hc_lin)

        logger.debug("A_hc:", A_hc)

        hc_mat = matmul(A_hc, hc_rot)

        logger.debug("PC_mat:", hc_mat)

        sc_mat = [[1, 0, 0, sc["x"]],
                  [0, 1, 0, sc["y"]],
                  [0, 0, 1, sc["z"]],
                  [0, 0, 0, 1]]

        sample_centre = matmul(hc_mat, sc_mat)

        logger.debug("Sample_centre mat:", sample_centre)

        T_sample_centre = matmul(T_tool_ref, sample_centre)

        logger.debug("T_sample_centre:", T_sample_centre)

        active_offset = [[1, 0, 0, self.tool_centre["x"]],
                         [0, 1, 0, self.tool_centre["y"]],
                         [0, 0, 1, self.tool_centre["z"]],
                         [0, 0, 0, 1]]

        T_final = matmul(T_sample_centre, active_offset)

        logger.debug("T_active:", T_final)

        return T_final.tolist()

    def get_joints_from_pose_err(self, state):
        """
        Inverse kinematics in which prismatic joints compensate for position errors caused by orientation.
        This method requires that the robot wrist can be decoupled from the gantry arm.
        :param state:
        """
        logger.debug("Checkpoint: kinematics_wrapper.get_joints_from_pose_err()")

        self.pose_to_joints_DH(state)
        self.update_DH(state, rot_only=True)

        err = self.fwd_kinematics(state.DH)

        logger.debug("Checkpoint: kinematics_wrapper.get_joints_from_pose_err():: Assigning to joints")
        logger.debug("Pre-populated joints:", state.joints)
        logger.debug("XYZ Error:", err.pos)

        for key in state.joints["lin"]:
            state.joints["lin"][key] = (state.pose.pos[key] - err.pos[key]) * self.offsets["coord_dir"][key] + self.offsets["motor"][key]

        for key in state.joints["rot"]:
            state.joints["rot"][key] = (state.joints_DH["rot"][key] - self.offsets["DH"][key]) * self.offsets["coord_dir"][key] + self.offsets["motor"][key]

        for key in state.joints["other"]:
            state.joints["other"][key] = 0

        logger.debug("Joints:", state.joints)

    def pose_to_joints_DH(self, state):
        """
        Computes joints_DH from pose.

        :param state: GantryObject() where pose values are read and joints_DH values are written to
        """
        logger.debug("Checkpoint: kinematics_wrapper.pose_to_joints_DH()")

        val = self.inv_kin_function(state.pose, self.handoff_correction)
        logger.debug(val)

        for type in state.joints_DH:
            for key in state.joints_DH[type]:
                state.joints_DH[type][key] = val[key] + self.offsets["DH"][key]

    def get_joint_from_inc(self, state, next_state, inc):
        """
        Computes the joint increment given the pose increment and the current joint values.
        The current pose is calculated from the current joint values and the pose increment is added to give the "next pose".
        Inverse kinematics are applied to the "next pose" to give the "next joint".

        :param state:   GantryState() object used to provide the current joint values
        :param next_state: GantryState() object used to store the next pose and joint values
        :param inc:     Increment() object that carries the pose increment value

        """
        logger.debug("Checkpoint: kinematics_wrapper.get_joints_from_inc()")

        self.get_pose_from_joints(state)

        logger.debug("Adding inc to curr")
        logger.debug("Inc:", inc.lin, inc.rot)
        logger.debug("Curr:", state.pose.pos, state.pose.ori)
        for key in state.pose.pos.keys():
            next_state.pose.set_lin_axis(key, state.pose.get_lin_axis(key, unit="mm") + inc.get_lin_axis(key, unit="mm"), unit="mm")

        for key in state.pose.ori.keys():
            next_state.pose.set_rot_axis(key, state.pose.get_rot_axis(key, unit="deg") + inc.get_rot_axis(key, unit="deg"), unit="deg")

        logger.debug("Next state:", next_state.pose.pos, next_state.pose.ori)
        self.get_joints_from_pose_err(next_state)
