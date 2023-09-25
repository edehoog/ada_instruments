import os
import re
import pprint

FILES = [
    r"M4_API/Interfaces/C++/Bruker.API.CommonFunctions.h",
    r"M4_API/Interfaces/C++/Bruker.API.M4.h",
]


def parse_constants(l, d):
    parts = l.replace(";", "").split(" ")
    try:
        d[int(parts[4].rstrip("\t/"))] = parts[2]
    except IndexError:
        pass
    return d


def c_type_conversion(c_type, arg_name):
    c_arg = None
    extra = None

    py_arg = arg_name
    # special case
    if arg_name == "CID":
        arg_name = "self.CID"
        py_arg = None

    call_arg = arg_name
    returns = None

    if c_type == "char*":
        c_arg = f"c_char_p"
        extra = f"_{arg_name} = {arg_name}.encode('ascii')"
        call_arg = f"_{arg_name}"
    elif c_type == "bool":
        c_arg = "c_bool"
    # NUMERIC
    elif c_type == "__int32":
        c_arg = f"c_int32"
    elif c_type == "unsigned __int16":
        c_arg = f"c_uint16"
    elif c_type in ["unsigned __int32", "unsigned _int32"]:
        c_arg = f"c_uint32"
    elif c_type == "unsigned int":
        c_arg = f"c_uint"
    elif c_type == "int":
        c_arg = f"c_int"
    elif c_type == "__int32":
        c_arg = f"c_int32"
    elif c_type == "double":
        c_arg = f"c_double"
    # REFERENCE
    elif c_type == "void*":
        c_arg = f"c_void_p"
    elif c_type in ["unsigned __int32&", "__int32&", 'int&', "bool&", "double&", "unsigned int&"]:
        ref_type, _, _, _, _ = c_type_conversion(c_type[:-1], arg_name)
        c_arg = f"POINTER({ref_type})"
        call_arg = f"byref({arg_name})"
        py_arg = None
        if not arg_name == "self.CID":
            extra = f"_{arg_name} = {ref_type}()"
            returns = f"_{arg_name}.value"
            call_arg = f"byref(_{arg_name})"
    elif c_type.startswith("const"):
        c_arg, call_arg, py_arg, extra, returns = c_type_conversion(c_type.replace("const ", ""), arg_name)
    elif c_type in ["TOpenClientOptions&", "TOpenClientOptions", "TRTSpectrometerStatus&",
                    "TRTHardwareConfiguration&", "PRTCalibSettings", "TRTDetectorRanges&", "PRTSpectrumHeaderRec",
                    "PPointerArray", "PPointArray"]:
        extra = "NOT_IMPLEMENTED"
    else:
        extra = "NOT_IMPLEMENTED"
        # raise ValueError(f"{c_type} {arg_name}")

    return c_arg, py_arg, call_arg, extra, returns


def parse_function(l, lines, index):
    parts = l.replace(";", "").split(" ")
    parts = [x for x in parts if x != ""]

    function = " ".join(parts[1:])
    function_name = function.split("(")[0]
    arguments = re.search("\((.*)\)", function).group(1)

    # get the arguments and convert them from native python types
    args = []
    function_types = []
    call_args = []
    extras = []
    return_args = []
    not_implemented = False
    for arg in arguments.split(", "):
        a = arg.split(" ")
        c_type = " ".join(a[:-1])
        arg_name = a[-1]

        c_arg, py_arg, call_arg, extra, returns = c_type_conversion(c_type, arg_name)

        if py_arg:
            args.append(py_arg)

        call_args.append(call_arg)
        function_types.append(c_arg)
        if returns:
            return_args.append(returns)
        if extra == "NOT_IMPLEMENTED":
            not_implemented = True
            break
        elif extra:
            extras.append(extra)

    # get any previous lines as comments
    comments = []
    for ix in range(index - 1, 0, -1):
        _l = lines[ix]
        if _l.startswith("//"):
            # comment line so add it
            comments.append(_l.replace("//", "").strip(" "))
        else:
            break

    # create the function
    function_str = f"    def {function_name}(self, {', '.join(args)}):\n"
    if not_implemented:
        function_str += "        raise NotImplementedError\n\n"
    else:
        # add doc string
        if len(comments) > 0:
            function_str += '        """\n'
        for c in comments:
            function_str += f'        {c}'
        if len(comments) > 0:
            function_str += '        """\n'
        for e in extras:
            function_str += f'        {e}\n'
        # add argument types
        function_str += f'        self.dll.{function_name}.argtypes = [{", ".join(function_types)}]\n'
        # add c function call
        function_str += f'        code = self.dll.{function_name}({", ".join(call_args)})\n'
        function_str += f'        if code < 0:\n'
        function_str += f'            raise ValueError(f"ERROR: {{_ERRORS[code]}}")\n'
        if len(return_args) == 1:
            function_str += f'        return {return_args[0]}\n\n'
        elif len(return_args) > 1:
            function_str += f'        return ({", ".join(return_args)},)\n\n'
        else:
            function_str += f'        return code\n\n'

    return function_str


def parse_files(files):
    mapping = {}
    functions = ""

    for f in files:
        with open(f) as fp:
            lines = fp.readlines()

        for ix, line in enumerate(lines):
            if line.startswith('const'):
                mapping = parse_constants(line, mapping)
            if line.startswith('__int32'):
                functions += parse_function(line, lines, ix)

    s = """from ctypes import *
import os

DIR = os.path.dirname(os.path.abspath(__file__))\n
"""
    s += "_ERRORS = "
    s += pprint.pformat(mapping)

    s += """\n\n
class XRF:

    def __init__(self):
        self.dll = WinDLL(os.path.join(DIR, 'M4_API', 'Bruker.API.M464.dll'))
        self.CID = c_uint32()
        self.OpenClient("Local server", "xrf", "xrf", True, True)\n
"""

    s += functions

    return s


if __name__ == '__main__':
    ff = [os.path.join(os.getcwd(), x) for x in FILES]
    s = parse_files(ff)
    with open('_xrf.py', 'w') as fp:
        fp.write(s)