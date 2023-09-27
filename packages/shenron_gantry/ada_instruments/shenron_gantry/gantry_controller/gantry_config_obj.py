class GantryConfig:
    """
    Gantry configuration class that holds all the information required to run a particular gantry configuration.
    """

    def __init__(self,
                 j_index,
                 j_types,
                 DH,
                 DH_map,
                 inv_kin_function,
                 offsets,
                 zaber_units,
                 zaber_speed_units,
                 zaber_accel_units,
                 min_limits,
                 max_limits,
                 units,
                 error,
                 tool_centre,
                 handoff_correction):
        self.j_index = j_index
        self.j_types = j_types
        self.DH = {
            "r": DH["r"],
            "alpha": DH["alpha"],
            "d": DH["d"],
            "theta": DH["theta"]
        }
        self.DH_map = {
            "d": DH_map["d"],
            "theta": DH_map["theta"]
        }
        self.inv_kin_function = inv_kin_function
        self.offsets = {
            "base": offsets["base"],
            "DH": offsets["DH"],
            "motor": offsets["motor"],
            "coord_dir": offsets["coord_dir"],
            "tool_ref": offsets["tool_ref"],
            "sample_centre": offsets["sample_centre"]
        }
        self.zaber_units = zaber_units
        self.zaber_speed_units = zaber_speed_units
        self.zaber_accel_units = zaber_accel_units
        self.min_limits = min_limits
        self.max_limits = max_limits
        self.units = units
        self.error = {
            "target_keys": error["target_keys"],
            "correction_keys": error["correction_keys"]
        }
        self.tool_centre = {
            "x": tool_centre["x"],
            "y": tool_centre["y"],
            "z": tool_centre["z"]
        }
        self.handoff_correction = {
            "x": handoff_correction["x"],
            "y": handoff_correction["y"],
            "theta": handoff_correction["theta"]
        }
