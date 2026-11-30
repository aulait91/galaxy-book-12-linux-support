# SPDX-FileCopyrightText: 2026 aulait91
# SPDX-License-Identifier: MIT

"""Galaxy Book 12 cover selection in a KDE Wayland user session."""
import fcntl
import os
import subprocess
import sys
from pathlib import Path

import pyudev
from gi.repository import Gio, GLib, GLibUnix

ORIGINAL = Path('/usr/share/applications/org.fcitx.Fcitx5.desktop')
STABLE = Path('/usr/share/applications/org.kde.plasma.keyboard.desktop')
FCITX = ORIGINAL
TABLET = Path(os.environ.get('GB12_TABLET_DESKTOP', str(STABLE)))
MANAGED = {ORIGINAL, STABLE, TABLET}
REQUIRE_HANGUL = os.environ.get('GB12_REQUIRE_HANGUL') == '1'
SETTING = ['--file', 'kwinrc', '--group', 'Wayland', '--key', 'InputMethod']
KWIN_BUS = 'org.kde.KWin'
FCITX_BUS = 'org.fcitx.Fcitx5'
KEYBOARD_BIN = Path(os.environ.get('GB12_TABLET_BINARY', '/usr/bin/plasma-keyboard'))
RETRY_DELAYS = (300, 900, 2200, 3600)


def output(*args):
    return subprocess.check_output(args, text=True, timeout=3).strip()


def select_provider(target):
    current = Path(output('/usr/bin/kreadconfig6', *SETTING))
    if current not in MANAGED:
        return False
    if current != target:
        if not target.is_file():
            raise FileNotFoundError(target.name)
        output('/usr/bin/kwriteconfig6', '--notify', *SETTING, str(target))
        print('KWin provider →', target.stem, flush=True)
    return True


def is_cover(device):
    return device.attributes.get('idVendor') == b'04e8' and device.attributes.get('idProduct') == b'a00a'


def cover_paths(context):
    return {d.device_path for d in context.list_devices(subsystem='usb', DEVTYPE='usb_device') if is_cover(d)}


def owner_pid(bus, name):
    try:
        reply = bus.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus',
                              'org.freedesktop.DBus', 'GetConnectionUnixProcessID',
                              GLib.Variant('(s)', (name,)), None,
                              Gio.DBusCallFlags.NO_AUTO_START, 1000, None)
        return reply.unpack()[0]
    except GLib.Error as error:
        if Gio.DBusError.get_remote_error(error) == 'org.freedesktop.DBus.Error.NameHasNoOwner':
            return 0
        raise


def child_of(pid, ancestor):
    while pid > 1 and ancestor:
        try:
            status = Path(f'/proc/{pid}/status').read_text()
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            return False
        pid = int(next(row.split()[1] for row in status.splitlines() if row.startswith('PPid:')))
        if pid == ancestor:
            return True
    return False


def fcitx_group(bus, method, args=None):
    return bus.call_sync(FCITX_BUS, '/controller', 'org.fcitx.Fcitx.Controller1', method,
                         args, None, Gio.DBusCallFlags.NO_AUTO_START, 700, None).unpack()


def running(name):
    result = subprocess.run(['/usr/bin/pgrep', '-x', name], capture_output=True, text=True, timeout=2)
    if result.returncode not in (0, 1):
        result.check_returncode()
    return [int(pid) for pid in result.stdout.split()]


def readiness(bus, target):
    kwin = owner_pid(bus, KWIN_BUS)
    if not kwin:
        return 'kwin-unavailable'
    if target == FCITX:
        owner = owner_pid(bus, FCITX_BUS)
        if not owner:
            return 'fcitx-launch-pending' if running('fcitx5') else 'fcitx-process-missing'
        if not child_of(owner, kwin):
            return 'fcitx-owner-outside-kwin'
        if not REQUIRE_HANGUL:
            return None
        group, = fcitx_group(bus, 'CurrentInputMethodGroup')
        _, methods = fcitx_group(bus, 'InputMethodGroupInfo', GLib.Variant('(s)', (group,)))
        if not any(name == 'hangul' for name, _ in methods):
            return 'hangul-missing-from-current-group'
        return None

    binary = KEYBOARD_BIN if target == TABLET else Path('/usr/bin/plasma-keyboard')
    for pid in running('plasma-keyboard'):
        if child_of(pid, kwin):
            try:
                if Path(f'/proc/{pid}/exe').samefile(binary):
                    return None
            except FileNotFoundError:
                continue
            return 'unexpected-keyboard-executable'
    return 'keyboard-process-missing'


class CoverWatcher:
    def __init__(self, context, bus):
        self.context = context
        self.bus = bus
        self.timer = 0
        self.sleeping = False
        self.paths = cover_paths(context)
        self.expected = None
        self.attempt = 0
        self.trigger = 'startup'

    def cancel(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0

    def schedule(self, trigger='startup', delay=500):
        self.cancel()
        self.expected = None
        self.attempt = 0
        self.trigger = trigger
        if not self.sleeping:
            self.timer = GLib.timeout_add(delay, self.check)

    def check(self):
        self.timer = 0
        target = None
        try:
            self.paths = cover_paths(self.context)
            target = FCITX if self.paths else (TABLET if TABLET.is_file() else STABLE)
            self.expected = target
            if not select_provider(target):
                self.expected = None
                return GLib.SOURCE_REMOVE
            reason = readiness(self.bus, target)
            if reason is None:
                self.expected = None
                print(f'{target.stem}: ready ({self.trigger}, check {self.attempt + 1})', flush=True)
                return GLib.SOURCE_REMOVE
        except (GLib.Error, OSError, subprocess.SubprocessError) as error:
            reason = (Gio.DBusError.get_remote_error(error) or 'dbus-unavailable'
                      if isinstance(error, GLib.Error) else type(error).__name__)
        if self.attempt < len(RETRY_DELAYS):
            self.timer = GLib.timeout_add(RETRY_DELAYS[self.attempt], self.check)
            self.attempt += 1
        else:
            self.expected = None
            name = target.stem if target else 'USB cover'
            print(f'{name}: {reason} after bounded checks ({self.trigger})', flush=True)
        return GLib.SOURCE_REMOVE

    def sleep_changed(self, connection, sender, path, iface, signal, params, data):
        self.sleeping = params.unpack()[0]
        self.schedule('suspend' if self.sleeping else 'resume')

    def owner_changed(self, connection, sender, path, iface, signal, params, data):
        _, _, new_owner = params.unpack()
        if new_owner and self.expected == FCITX and not self.sleeping:
            self.cancel()
            self.timer = GLib.timeout_add(0, self.check)

    def usb_event(self, event):
        if event.action not in ('add', 'remove'):
            return
        product = event.properties.get('PRODUCT', '').lower().split('/')[:2]
        known = event.device_path in self.paths
        matches = product in (['4e8', 'a00a'], ['04e8', 'a00a'])
        if event.action == 'add' and (matches or is_cover(event)):
            self.paths.add(event.device_path)
            self.schedule('usb-add')
        elif event.action == 'remove' and (matches or known):
            self.paths.discard(event.device_path)
            self.schedule('usb-remove', delay=150)


def watch():
    context = pyudev.Context()
    monitor = pyudev.Monitor.from_netlink(context)
    monitor.filter_by(subsystem='usb', device_type='usb_device')
    monitor.start()
    watcher = CoverWatcher(context, Gio.bus_get_sync(Gio.BusType.SESSION, None))
    system = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    system.signal_subscribe('org.freedesktop.login1', 'org.freedesktop.login1.Manager',
                            'PrepareForSleep', '/org/freedesktop/login1', None,
                            Gio.DBusSignalFlags.NONE, watcher.sleep_changed, None)
    watcher.bus.signal_subscribe('org.freedesktop.DBus', 'org.freedesktop.DBus',
                                 'NameOwnerChanged', '/org/freedesktop/DBus', FCITX_BUS,
                                 Gio.DBusSignalFlags.NONE, watcher.owner_changed, None)

    def usb_ready(fd, condition, data):
        for event in iter(lambda: monitor.poll(0), None):
            watcher.usb_event(event)
        return GLib.SOURCE_CONTINUE

    GLibUnix.fd_add_full(GLib.PRIORITY_DEFAULT, monitor.fileno(), GLib.IO_IN, usb_ready, None)
    watcher.schedule()
    GLib.MainLoop().run()


if __name__ == '__main__':
    dmi = Path('/sys/class/dmi/id')
    if (dmi / 'sys_vendor').read_text().strip() != 'SAMSUNG ELECTRONICS CO., LTD.' or (dmi / 'product_name').read_text().strip() != 'Galaxy Book 12':
        sys.exit(0)
    if sys.argv[1:] == ['--restore']:
        select_provider(ORIGINAL)
    elif not sys.argv[1:]:
        lock_path = Path(os.environ['XDG_RUNTIME_DIR']) / 'gb12-cover-switch.lock'
        with lock_path.open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                sys.exit(0)
            watch()
    else:
        sys.exit(2)
