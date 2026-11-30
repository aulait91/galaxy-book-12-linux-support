#!/usr/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
if [[ $# != 3 ]]; then
    echo "Usage: $0 FEDORA_KERNEL_SOURCE MATCHING_KERNEL_DEVEL OUTPUT_DIR" >&2
    exit 2
fi
if [[ $EUID == 0 ]]; then
    echo "Build the module as an unprivileged user." >&2
    exit 2
fi
src=$(realpath "$1")
headers=$(realpath "$2")
out=$(realpath -m "$3")
patch_dir=$(dirname "$(realpath "$0")")
release=$(cat "$headers/include/config/kernel.release")
if [[ $release != 7.3.6-300.fc45.x86_64 ]]; then
    echo "This patch is pinned to Fedora 7.3.6-300.fc45.x86_64." >&2
    exit 2
fi
if [[ -e $out || -L $out ]]; then
    echo "Choose a new output directory." >&2
    exit 2
fi
test -s "$headers/Module.symvers"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
accel="$work/drivers/iio/accel"
mkdir -p "$accel"
for file in st_accel.h st_accel_core.c st_accel_buffer.c st_accel_i2c.c; do
    cp "$src/drivers/iio/accel/$file" "$accel/"
done
patch --batch --forward --fuzz=0 -d "$work" -p1 < "$patch_dir/sam0201.patch"
cat > "$accel/Kbuild" <<'KBUILD'
obj-m += st_accel.o st_accel_i2c.o
st_accel-y := st_accel_core.o
st_accel-$(CONFIG_IIO_BUFFER) += st_accel_buffer.o
KBUILD
make -C "$headers" M="$accel" -j2 modules
for name in st_accel st_accel_i2c; do
    test "$(modinfo -F name "$accel/$name.ko")" = "$name"
    vermagic=$(modinfo -F vermagic "$accel/$name.ko")
    test "${vermagic%% *}" = "$release"
done
modinfo -F alias "$accel/st_accel_i2c.ko" | grep -Fx 'acpi*:SAM0201:*'
mkdir "$out"
install -m 0644 "$accel/st_accel.ko" "$accel/st_accel_i2c.ko" "$out/"
