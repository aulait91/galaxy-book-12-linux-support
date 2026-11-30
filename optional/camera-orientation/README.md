# Optional Snapshot orientation

The patch covers GNOME Snapshot/Aperture 51.0 at `5ab13afd453f50bf8d3c41eb1e4f6bb8974c567c`. The added tracker distinguishes the front and rear lenses and maps stable sensor poses to preview and capture rotation. The front preview may mirror the user, and the saved image retains normal text direction. Video keeps the orientation chosen at recording start even if the live preview rotates during recording. It needs a working camera graph and sensor proxy before it can help.

## Build in a dedicated prefix

Obtain [Snapshot 51.0](https://download.gnome.org/sources/snapshot/51/snapshot-51.0.tar.xz). The SHA-256 of that tarball is `3e64fa4cd1a742ae34b6f6d8e6d9614a2d3eab88a1b0071c11ab53617eb214c2`. In a disposable Fedora environment, install `cargo meson ninja-build gcc gcc-c++ gettext gtk4-devel libadwaita-devel glycin-devel glycin-gtk4-devel gstreamer1 gstreamer1-devel gstreamer1-plugins-base-devel gstreamer1-plugins-bad-free-devel` and `git xz`. Meson checks the shared GLib, GTK, glycin and GStreamer development interfaces before running Cargo. Install `gstreamer1-plugin-gtk4` and `pipewire-gstreamer` for app startup and PipeWire camera access. The GTK4 paintable sink is required, even when no camera is connected. Use the upstream vendor dependency tree. The tested build used Rust 1.100.0.

Run from this component directory with the verified archive. Choose a fresh, user-owned prefix.

```sh
part="$PWD"
prefix="$HOME/.local/opt/gb12-snapshot"
test ! -e "$prefix" && test ! -L "$prefix" || exit 1
tar -xf snapshot-51.0.tar.xz
source=$(realpath snapshot-51.0)
git -C "$source" apply "$part/snapshot-51.0.patch"
install -m 0644 "$part/orientation.rs" "$source/aperture/src/orientation.rs"
meson setup build "$source" --prefix="$prefix" --libdir=lib64 -Dx11=disabled
mkdir -p build/cargo-home
sed "s|directory = \"vendor\"|directory = \"$source/vendor\"|" \
    "$source/.cargo/config.toml" > build/cargo-home/config.toml
export CARGO_HOME="$PWD/build/cargo-home" CARGO_NET_OFFLINE=true CARGO_BUILD_JOBS=2
export CARGO_INCREMENTAL=0 CARGO_PROFILE_RELEASE_LTO=false CARGO_PROFILE_RELEASE_OPT_LEVEL=1
meson compile -C build -j2
meson install -C build --no-rebuild --destdir "$PWD/stage"
```

Review the staged files under `"stage$prefix"`. Move that single staged prefix to the selected user directory, compile its GLib schemas with `glib-compile-schemas "$prefix/share/glib-2.0/schemas"`, and install the provided `snapshot-autorotate` launcher into `"$prefix"` with executable permission. It uses the distinct `org.gnome.Snapshot.GalaxyBook` app ID and selects the tested VP8 path for this process. To isolate app preferences during testing, create a private test configuration folder and use `GSETTINGS_BACKEND=keyfile XDG_CONFIG_HOME="$prefix/test-config" "$prefix/snapshot-autorotate"`. Keep the stock application menu as the fallback.

## Verification and removal

Use a clearly marked object without people in view. Verify four orientations for both lenses, still-image direction, front video with audio and rear VP8/WebM without audio. Compare preview rotation with the fixed recording orientation. Check camera shutdown and resume. Stock browser orientation, rear microphone recording and H.264 encoding are outside the verified scope.

To remove, close the app and delete its dedicated prefix and any separately created launcher. If you changed an existing launcher, restore its prior definition. The stock Fedora app, services and camera modules remain available.

[Camera stack and scope](../../docs/camera.md) · [GPL-3.0-or-later source and attribution](../../THIRD_PARTY_NOTICES.md)
