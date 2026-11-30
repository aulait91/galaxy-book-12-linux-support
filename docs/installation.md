# Installation overview

The sensor build and module selection were checked in an isolated Fedora filesystem. Treat physical boot and enrollment as experimental. Use a spare disk or a disposable environment for the first rehearsal. Keep an independent backup and a known-good kernel entry.

## 1. Identify the target

Read the firmware-reported identifiers and note the running kernel and Secure Boot state.

```sh
cat /sys/class/dmi/id/sys_vendor /sys/class/dmi/id/product_name /sys/class/dmi/id/board_name
uname -r
mokutil --sb-state
```

The tested board name is `SM-W720NZKAKOO`, product `Galaxy Book 12`, vendor `SAMSUNG ELECTRONICS CO., LTD.`, architecture x86_64. Stop on a mismatch. For the sensor, check the SAM0201 ACPI device. For brightness, run the read-only panel check. Use the exact Fedora release listed in the component procedure.

## 2. Select one fix

- [Brightness](../modules/brightness/README.md) provides a read-only identity test. Calibration inputs and the C library are withheld, so skip service installation.
- [Accelerometer](../modules/accelerometer/README.md) uses matching Fedora source, kernel-devel, compiler and Kbuild, then [MOK signing](secure-boot.md).
- [Plasma Keyboard](../optional/plasma-keyboard/README.md) is experimental source with isolated build and staging instructions. Its nightly dependency needs a CPU compatibility review. Real KWin provider switching is unverified.
- [Snapshot orientation](../optional/camera-orientation/README.md) is an optional application patch that needs a working camera graph. The isolated app start and removal were tested.
- [Audio](audio.md) and [camera bring-up](camera.md) provide partial patches and implementation notes. Full hardware installation requires the held prerequisites. [Kernel maintenance](kernel-maintenance.md) describes the original system and the candidate’s sensor-only tool.

Use Fedora's trusted packages for dependencies. Verify packages and pinned sources before running build steps. Build as an unprivileged user. Review proposed file changes and any existing overrides before privileged installation. Reboot only when ready to test a custom kernel module. When possible select the test kernel manually from GRUB for one boot.

## 3. Verify and recover

Compare the loaded release, module path and signer with the signed artifact. Test the selected feature and its adjacent functionality using the component instructions. When a module fails, boot the preserved kernel and follow [recovery and removal](recovery.md).
