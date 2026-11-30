# Experimental Plasma Keyboard source and patches

Use a dedicated build environment for this candidate. KWin provider switching, Firefox and KWrite input, and restoration in an independently installed desktop session remain unverified. The staging workflow below was exercised. The compatible Kyoto Cabinet used in testing has yet to be selected as a release dependency.

Two independent patches are applied in order to KDE Plasma Keyboard at `3f9abf9704efcdf41dad5526a0938a29086792eb`. The first commits pending Hangul at explicit dismissal of ordinary input. The second keeps the keyboard dismissed across stale text-input updates until real input activity is observed. Password and sensitive fields keep the upstream path. The optional layout aligns Dubeolsik and QWERTY keys, adds a dedicated language key and supports two presses of Shift to lock and one more press to unlock. Shift locking is QML; it did not require a new C++ binary.

## Inspect and build

Clone the upstream source and check out the exact commit in a dedicated worktree. The example runs from this directory and leaves the system provider unchanged.

```sh
part="$PWD"
git clone https://invent.kde.org/plasma/plasma-keyboard.git plasma-keyboard-src
git -C plasma-keyboard-src checkout --detach 3f9abf9704efcdf41dad5526a0938a29086792eb
git -C plasma-keyboard-src apply "$part/01-hangul-commit-on-dismiss.patch"
git -C plasma-keyboard-src apply "$part/02-respect-explicit-dismissal.patch"
```

Use the pinned tree's KDE dependency declarations. Build in an isolated KDE SDK 6.11 environment with Qt Declarative and Wayland, wayland-protocols with ext-idle-notify v2, CMake, Ninja, ECM, KDE Frameworks, Kirigami and libhangul. The original Flatpak used KDE Platform 6.11 and kept its runtime and apps in a separate user installation. Its SDK commit was `adaeaaee6a28c26b393d6484e1a6331c85a3fb1869804e3d6eb2db5a42fb976f` and the Platform commit was `2c059c881e5059ea801dc963cc970b83d775de03b98e9f570b31790e1f92ab5d`. The manifest pins libhangul annotated tag object `20afc38922e3595ee3ed5b186f2ea05afe663763`. Clone the [official repository](https://github.com/libhangul/libhangul), fetch tag libhangul-0.2.0, then verify `git rev-parse libhangul-0.2.0` matches that object and `git rev-parse libhangul-0.2.0^{commit}` resolves to `41c702f5d3581325b646ef6249f1f641b0427ae0`. To build the library separately from Git, run its `sh autogen.sh` before `./configure --disable-static`. The bootstrap creates the ChangeLog required by automake. The installed pkg-config metadata reports 0.2.0.

The KDE SDK and the nightly dependency payload are used together. Run the following only in a dedicated Flatpak user installation, from the patched source root. Confirm the three deployed commits first, using `flatpak info --user --show-commit REF`. Choose a fresh stage directory outside the source tree.

```sh
source="$PWD"
stage="$(dirname "$source")/gb12-keyboard-stage"
test ! -e "$stage" || exit 1
app=org.kde.plasma.keyboard
flatpak build-init --base="$app" --base-version=master "$stage" \
  "$app" org.kde.Sdk//6.11 org.kde.Platform//6.11 gb12-test
flatpak build --unshare=network --bind-mount=/run/build/keyboard="$source" \
  --build-dir=/run/build/keyboard "$stage" bash -ec '
  export CMAKE_PREFIX_PATH=/app:/usr PKG_CONFIG_PATH=/app/lib/pkgconfig:/app/share/pkgconfig
  export QML_IMPORT_PATH=/app/lib/qml
  cmake -S . -B out -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX=/app -DKDE_INSTALL_LIBDIR=lib -DBUILD_TESTING=ON
  cmake --build out --parallel 2
  test ! -e "$PWD/gb12-install"
  DESTDIR="$PWD/gb12-install" cmake --install out
'
```

Review `gb12-install/app` and `out/install_manifest.txt`. Leave the nightly base intact. Its Flatpak-provided locale paths can collide with a direct installation into /app. Remove the disposable DESTDIR after inspection.

Run CTest in the same SDK with fresh HOME and XDG directories. The input-engine and Hangul tests passed with the offscreen Qt platform. The full suite had two failures in the test environment. The mock compositor requires its child to use Wayland and reported a wl_seat protocol mismatch there. The Pinyin test reached an AVX-512 instruction in the nightly Kyoto Cabinet library via libpinyin. The tested Galaxy Book CPU lacks AVX-512. Rebuilding the same Kyoto Cabinet 1.2.80 source with explicit x86-64-v2 C and C++ target flags and selecting that library only for the test allowed Pinyin to pass. Rebuild and validate that dependency for a compatible CPU before offering Pinyin on this board. The mock Wayland test and normal KWin provider switching still need validation.

 Keep the built binary and the SDK-matched QML and runtime dependencies together. The staged Flatpak payload is suitable for inspection. Deploying or selecting it in KWin requires separate desktop validation. The previous local rebuild matched checked machine-code sections while the complete file hash differed.

### Flatpak build inputs

The pinned KDE tree contains `.flatpak-manifest.json`. It also references moving Git branches for plasma-activities, kemoji and libplasma. Freeze those dependencies to verified commits before claiming a repeatable full Flatpak build. The field build reused the dependency payload of the [KDE nightly application](https://cdn.kde.org/flatpak/plasma-keyboard-nightly/org.kde.plasma.keyboard.flatpakref), app commit `785f37a0ae6221a7cc108a9739b1c28be4f85f6662b65efa417b6059bcadba71`. That payload and the SDK are separate downloads. A compatible SDK alone does not provide the application's build dependencies.

Use a fresh, dedicated user installation. For example, export `FLATPAK_USER_DIR="$PWD/gb12-flatpak"`, add Flathub from its official flatpakrepo and obtain the KDE app remote from its official flatpakref. Keep repository signing enabled. Install the SDK and Platform branches from Flathub and the app from the KDE remote there. Use `flatpak update --user --commit=COMMIT REF` if needed to deploy a pinned revision. Check the three active references with `flatpak info --user --show-commit REF` before build-init. Carry the same FLATPAK_USER_DIR into the build shell.

For the exact SDK and Platform, check the commits in an isolated Flatpak user installation using `flatpak remote-info --user --commit=COMMIT flathub REF`. If the exact base app is unavailable, a full source build requires resolving and recording every pinned dependency first. Record CMake switches, compiler and linker versions, and compare ELF sections, recorded dependencies and functional behavior independently.

## Installation and removal

For a native build with its own complete matching dependencies, stage `cmake --install` with a temporary `DESTDIR` and inspect the tree before deploying the user prefix. The Flatpak stage above uses /app and its own runtime. Create a copy of the built desktop file under a distinct name and set its `Exec` to the **absolute** path of the new binary. The upstream `Exec=plasma-keyboard` could otherwise resolve to Fedora's stock executable. In a disposable Plasma Wayland profile, select this separate desktop entry as the KWin virtual keyboard provider and confirm the process is running the intended binary. Keep the previous Wayland InputMethod value and launcher. This workflow leaves the login greeter separate. For the optional layout, place `local.galaxybook.tablet` under the app's XDG data directory `plasma/keyboard/keyboardpackages/`. Use the app's data sandbox when running a Flatpak. Select the layout in Plasma Keyboard settings.

Verify composition, one-tap dismissal, re-entry, focus changes, sensitive fields and a normal rotation both in Firefox and a Qt editor. Test Shift with `AbCDe`: one Shift for A, two for C/D, then one to unlock before typing e. Confirm both the original input method and a physical keyboard remain available. Software rendering, if useful on this GPU, can be set for this launcher alone with `QT_QUICK_BACKEND=software`. The measured first-display medians were 2.13 s (OpenGL) and 1.08 s (software), with two observations per renderer.

For removal select the prior KWin provider first, then remove the added desktop entry, layout directory and dedicated installation prefix after the test session is closed. Restore the prior layout selection if you changed it. Sensor and brightness support are independent.

[Credits](../../CREDITS.md) · [KDE and QML license terms](../../THIRD_PARTY_NOTICES.md)
