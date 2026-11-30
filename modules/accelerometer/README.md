# SAM0201 accelerometer and rotation

The stock ST IIO driver's ACPI match table lacked SAM0201 on the tested Fedora kernel. This patch maps it to the LIS2HH12 driver path used for the K2HH-compatible accelerometer, expects WHO_AM_I 0x41, and reads the firmware ROTM matrix for this case when the standard mount matrix is absent and the device has no _ONT method. The IIO orientation goes to iio-sensor-proxy and then to stock KDE Wayland rotation. Cover mode and window placement are separate.

## Preflight and build

Read `sys_vendor`, `product_name`, and `board_name` as in [installation](../../docs/installation.md). Check that `/sys/bus/acpi/devices/SAM0201:00` or another `SAM0201:*` instance exists. Use Fedora 45 x86_64 kernel **7.3.6-300.fc45.x86_64**. Preserve a bootable fallback, review the stock driver and confirm it has no SAM0201 binding before adding an override.

Obtain Fedora's signed `kernel-devel` and `kernel-debuginfo-common-x86_64` RPMs for the exact target using Fedora repositories or the signed Koji artifact path. Verify both with `rpmkeys --checksig --verbose`, including payload digests. Use `rpm -qp --qf '%{NAME} %{VERSION}-%{RELEASE}.%{ARCH} %{SOURCERPM}\n'` to compare release and SOURCERPM with the matching signed kernel-core. Extract the RPMs into an isolated directory with `rpm2cpio` and `cpio`. Use the kernel source under the debug-source tree and the kernel-devel tree containing `.config` and `Module.symvers`. Required Fedora packages include `gcc` (matching the kernel compiler major), `binutils`, `make`, `elfutils-libelf-devel`, `patch`, `kmod`, and `cpio`. The [signed Fedora 7.3.6 Koji directory](https://kojipkgs.fedoraproject.org/packages/kernel/7.3.6/300.fc45/data/signed/f577861e/x86_64/) supplies the version-matched RPMs. Run the build as an ordinary user with a writable scratch directory and a new output path.

```sh
bash ./build.sh /path/to/fedora-linux-source /path/to/kernel-devel-tree ./new-output
modinfo -F alias ./new-output/st_accel_i2c.ko
modinfo -F vermagic ./new-output/st_accel.ko
```

The script applies the patch to a private copy at zero fuzz and compares the two module names, the target vermagic, and the new ACPI alias. An unsigned output requires review and [local MOK signing](../../docs/secure-boot.md). Never reuse compiled modules for another release.

## Stage and verify

Before installation check both stock paths with `modinfo -k 7.3.6-300.fc45.x86_64 -n st_accel` and the analogous command for `st_accel_i2c`. If either is already overridden, stop and reconcile that configuration. Inspect the target initramfs with `lsinitrd`; stop if it carries either module and plan the boot-image change separately. Boot the preserved entry first. In a Bash root shell, set `signed` to the administrator-owned directory holding the two reviewed and signed `.ko` files. Before copying, verify the two reviewed hashes and confirm both signers against the intended enrolled signing identity. The command checks module metadata as a preflight.

```sh
(
set -eu
test "$(id -u)" -eq 0
test "$(cat /sys/class/dmi/id/sys_vendor)" = 'SAMSUNG ELECTRONICS CO., LTD.'
test "$(cat /sys/class/dmi/id/product_name)" = 'Galaxy Book 12'
test "$(cat /sys/class/dmi/id/board_name)" = 'SM-W720NZKAKOO'
compgen -G '/sys/bus/acpi/devices/SAM0201:*' >/dev/null
release=7.3.6-300.fc45.x86_64
dest="/usr/lib/modules/$release/updates/galaxybook12-accelerometer"
test "${signed:?Set signed to the reviewed root-owned staging directory}" != /
for name in st_accel st_accel_i2c; do
    file="$signed/$name.ko"
    test -f "$file" && test ! -L "$file" || exit 1
    test "$(modinfo -F name "$file")" = "$name" || exit 1
    magic=$(modinfo -F vermagic "$file")
    test "${magic%% *}" = "$release" || exit 1
    test -n "$(modinfo -F signer "$file")" || exit 1
done
test "$(uname -r)" != "$release" || exit 1
test ! -e "$dest" && test ! -L "$dest" || exit 1
install -d -m 0755 "$(dirname "$dest")"
stage=$(mktemp -d "$(dirname "$dest")/.gb12-sensor.XXXXXXXX")
trap 'rm -rf -- "$stage"' EXIT
install -m 0644 "$signed/st_accel.ko" "$signed/st_accel_i2c.ko" "$stage/"
chmod 0755 "$stage"
mv -T --update=none-fail -- "$stage" "$dest"
trap - EXIT
if ! depmod -a "$release" ||
   [ "$(modinfo -k "$release" -n st_accel)" != "$dest/st_accel.ko" ] ||
   [ "$(modinfo -k "$release" -n st_accel_i2c)" != "$dest/st_accel_i2c.ko" ]; then
    rm -- "$dest/st_accel.ko" "$dest/st_accel_i2c.ko"
    rmdir -- "$dest"
    depmod -a "$release"
    exit 1
fi
)
```

Both selected paths must be under `"$dest"`. If either selection fails, remove the override before rebooting. Boot the target once from GRUB. Check IIO and the kernel journal, then run `monitor-sensor --accel`. Confirm four orientations in KDE with the cover detached and rotation unlocked, plus a short suspend/resume. Check that touch and pen positions follow the display.

## Recovery and removal

Boot the retained kernel. Remove exactly the two installed files from `updates/galaxybook12-accelerometer`, remove the now-empty directory, and run `depmod -a` for the target release. Verify both stock paths before booting the target again. Keep the local MOK if any other custom module still depends on it.

[Upstream and license](../../THIRD_PARTY_NOTICES.md) · [Kernel recovery](../../docs/recovery.md)
