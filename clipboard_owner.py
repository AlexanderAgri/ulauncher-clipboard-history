import ctypes
import os
import re
import sys

BLOCKED_EXIT_CODE = 10


class ClientIdSpec(ctypes.Structure):
    _fields_ = [("client", ctypes.c_ulong), ("mask", ctypes.c_uint)]


class ClientIdValue(ctypes.Structure):
    _fields_ = [("spec", ClientIdSpec), ("length", ctypes.c_long), ("value", ctypes.POINTER(ctypes.c_uint32))]


def normalize(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())


def owner_pid(selection=b"CLIPBOARD"):
    x11 = ctypes.CDLL("libX11.so.6")
    xres = ctypes.CDLL("libXRes.so.1")
    x11.XOpenDisplay.restype = ctypes.c_void_p
    x11.XOpenDisplay.argtypes = [ctypes.c_char_p]
    x11.XInternAtom.restype = ctypes.c_ulong
    x11.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
    x11.XGetSelectionOwner.restype = ctypes.c_ulong
    x11.XGetSelectionOwner.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
    x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
    xres.XResQueryClientIds.argtypes = [
        ctypes.c_void_p,
        ctypes.c_long,
        ctypes.POINTER(ClientIdSpec),
        ctypes.POINTER(ctypes.c_long),
        ctypes.POINTER(ctypes.POINTER(ClientIdValue)),
    ]
    display = x11.XOpenDisplay(None)
    if not display:
        return None
    try:
        window = x11.XGetSelectionOwner(display, x11.XInternAtom(display, selection, 0))
        if not window:
            return None
        count = ctypes.c_long()
        values = ctypes.POINTER(ClientIdValue)()
        spec = ClientIdSpec(window, 2)
        if xres.XResQueryClientIds(display, 1, ctypes.byref(spec), ctypes.byref(count), ctypes.byref(values)):
            return None
        for index in range(count.value):
            if values[index].spec.mask == 2 and values[index].length >= 4:
                return values[index].value[0]
        return None
    finally:
        x11.XCloseDisplay(display)


def process_names(pid):
    names = []
    try:
        names.append(os.readlink(f"/proc/{pid}/exe"))
    except OSError:
        pass
    try:
        with open(f"/proc/{pid}/comm") as comm:
            names.append(comm.read())
    except OSError:
        pass
    return [normalize(name) for name in names]


def is_blocked(names, blocked):
    return any(term and term in name for name in names for term in map(normalize, blocked))


if __name__ == "__main__":
    pid = owner_pid()
    if pid and is_blocked(process_names(pid), sys.argv[1:]):
        sys.exit(BLOCKED_EXIT_CODE)
