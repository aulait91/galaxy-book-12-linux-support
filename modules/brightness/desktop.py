# SPDX-License-Identifier: GPL-2.0-only
"""Read the single internal display from PowerDevil. Never set a KDE value."""
import socket
from gi.repository import Gio, GLib

BUS = "org.kde.ScreenBrightness"
BASE = "/org/kde/ScreenBrightness"
DISPLAY = BUS + ".Display"
connection = Gio.bus_get_sync(Gio.BusType.SESSION, None)
pending = 0
last_error = None


def prop(path, interface, name):
    return connection.call_sync(
        BUS, path, "org.freedesktop.DBus.Properties", "Get",
        GLib.Variant("(ss)", (interface, name)), GLib.VariantType.new("(v)"),
        Gio.DBusCallFlags.NO_AUTO_START, 1000, None).unpack()[0]


def publish():
    global last_error
    try:
        names = prop(BASE, BUS, "DisplaysDBusNames")
        matches = [BASE + "/" + name for name in names
                   if prop(BASE + "/" + name, DISPLAY, "IsInternal")]
        if len(matches) != 1:
            return
        maximum = prop(matches[0], DISPLAY, "MaxBrightness")
        value = prop(matches[0], DISPLAY, "Brightness")
        if maximum <= 0 or not 0 <= value <= maximum:
            return
        ratio = (value * 10000 + maximum // 2) // maximum
        with socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM) as sender:
            sender.setblocking(False)
            sender.sendto(ratio.to_bytes(2, "big"), "/run/galaxybook-amoled.sock")
        last_error = None
    except (GLib.Error, OSError) as err:
        if str(err) != last_error:
            print("Waiting for brightness service:", err, flush=True)
            last_error = str(err)


def flush():
    global pending
    pending = 0
    publish()
    return GLib.SOURCE_REMOVE


def schedule(*args):
    global pending
    if not pending:
        pending = GLib.timeout_add(90, flush)


def refresh():
    schedule()
    return GLib.SOURCE_CONTINUE


connection.signal_subscribe(BUS, None, None, BASE, None,
                            Gio.DBusSignalFlags.NONE, schedule)
GLib.timeout_add_seconds(5, refresh)
schedule()
GLib.MainLoop().run()
