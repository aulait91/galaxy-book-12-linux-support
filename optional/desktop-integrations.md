# Optional desktop integrations

These notes describe additional field changes. They can be evaluated independently of the core hardware fixes. Their existing personal integration files are still under provenance and deployment review.

| Feature | Field behavior and candidate boundary |
|---|---|
| Cover and input provider | USB HID exposes separate keyboard and touchpad interfaces for the cover. A user service reconciled KWin's provider with physical state on attach, detach, login and resume. Fcitx5 handled physical Hangul, while Plasma Keyboard served the detached state. Checks were bounded and retained KWin as provider owner. Attach/detach, two resume conditions, login and reboot were exercised. Intermittent detection remains possible. |
| English/Korean greeter | The system greeter used its own keyboard configuration and layout list. English and Korean were tested in landscape without the cover. The per-user virtual keyboard was used by the user session and lock screen. For recovery keep physical authentication available and back up the greeter account's active config before any local change. |
| Rotation window fitting | A KWin 6.8.3 script fitted only ordinary, clipped windows to the internal display on an orientation change and restored their previous geometry on return. User-moved windows, fullscreen/maximized windows, and external-display windows kept their own behavior in tests. The script could be disabled independently through KWin Scripts. |
| Same-subnet networking | The issue and interface-scoped workaround are documented in [Troubleshooting](../docs/troubleshooting.md). Local addresses, interface rules and Bluetooth presets stay with the machine that needs them. |

Review the [cover switch](cover-switch/README.md) and [window fitting](rotation-fit/README.md) for disposable-session setup, rollback and scope.
