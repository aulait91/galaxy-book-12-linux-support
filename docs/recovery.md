# Recovery and uninstall

Start by identifying the component and recording the target kernel release if modules were installed.

1. If a modified kernel fails to boot or a custom module misbehaves, select the retained Fedora entry from GRUB. Compare `uname -r` with the release to be repaired. Keep the running and default boot entries protected.
2. Remove only the component's documented override. Rebuild the target release's module dependency map using `depmod -a RELEASE` and check which file `modinfo -k RELEASE -n MODULE` resolves to. An initramfs that already contains a custom module needs separate inspection and recovery before reboot.
3. For the AMOLED bridge stop the user service and root socket and follow the high-level restore procedure. For desktop software use its distinct user prefix and restore the original input method or launcher as documented.
4. Boot the corrected entry, check active modules and repeat the feature's smoke test. Retire an enrolled MOK only after its last dependent custom module has been removed.

| Component | Procedure |
|---|---|
| Brightness | [Disable, restore, remove](../modules/brightness/README.md#recovery-and-removal) |
| Accelerometer | [Remove the override](../modules/accelerometer/README.md#recovery-and-removal) |
| Plasma Keyboard | [Restore the stock provider](../optional/plasma-keyboard/README.md#installation-and-removal) |
| Snapshot | [Remove the isolated build](../optional/camera-orientation/README.md#verification-and-removal) |

The project owner's recovery image successfully passed image verification. A full SSD restoration was outside the test scope. Keep your own backup and its integrity record.

The sensor staging rehearsal writes only to the selected output directory. The optional [cover switch](../optional/cover-switch/README.md) and [window fit script](../optional/rotation-fit/README.md) each describe session rollback.
