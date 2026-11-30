# Third-party notices and file-specific terms

The release contains source and patches. Keep the original notices, license text, and references when sharing them. A future distributor of binaries must also meet the applicable corresponding-source terms for the entire distributed build, including the modified source and build/install inputs. See the individual license texts in [LICENSES](LICENSES/README.md).

| Release material | Original files and verified source | License and modifications |
|---|---|---|
| Held outside the candidate: panel C port and fixed tables | Aurélien Croc (AP2C), Copyright (C) 2022–2023, and Samsung-Galaxy-Book-12-Linux contributors, Copyright (C) 2026. Fixed-point i915 patch at the pinned fxjosemi revision. | GPL-2.0-only. Preserve notices. The published identity check normalizes unit-specific EDID fields before comparing a model fingerprint. |
| `modules/brightness/*.py` and systemd units | Project's userspace panel receiver and KDE PowerDevil bridge. | GPL-2.0-only under the existing component terms. The socket owner is selected locally. |
| `modules/accelerometer/sam0201.patch`, `build.sh` | Fedora `drivers/iio/accel/st_accel_i2c.c` and `st_accel_core.c`, Copyright 2012–2013 STMicroelectronics Inc., and the pinned fxjosemi sensor patch. | GPL-2.0-only. Add SAM0201 ACPI matching, chip-ID validation and a narrow ROTM fallback. Use the matching Fedora source and development tree. |
| `optional/plasma-keyboard/01*.patch`, `02*.patch` | KDE Plasma Keyboard `3f9abf9704efcdf41dad5526a0938a29086792eb`, under `src/`, `virtualkeyboard/textcomposers/`, and `autotests/textcomposers/`. | Modified C++ and test files carry `GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL`. `src/CMakeLists.txt` carries BSD-2-Clause. Add composition commit and explicit dismissal handling. |
| `optional/plasma-keyboard/local.galaxybook.tablet/` | KDE layouts by Devin Lin, including the original SpaceKey and Symbols components, plus the project's aligned QWERTY/Dubeolsik layout. | QML carries the same GPL/KDE expression. Package metadata describes the same derivative layout and follows its license alternatives. Existing copyright and SPDX comments are retained. |
| `optional/camera-orientation/` | GNOME Snapshot/Aperture 51.0, commit `5ab13afd453f50bf8d3c41eb1e4f6bb8974c567c`, including `aperture/src/viewfinder.rs`, `aperture/src/lib.rs`, and Meson files. | GPL-3.0-or-later for the component source and patch. Add orientation tracking and an isolated build/app ID. Cargo dependencies remain with upstream's distribution and their own notices. |
| `tests/test_panel_identity.py` | New synthetic EDID cases for the existing brightness component. | GPL-2.0-only. |

libhangul and libcamera are external dependencies. libhangul's library is LGPL-2.1-or-later and libcamera is primarily LGPL-2.1-or-later, subject to their file-specific terms. The candidate carries neither library nor a runtime distribution. The pinned libhangul object is the annotated libhangul-0.2.0 release tag. The audio port's vendor-derived coefficient provenance and the camera sensor sequences recovered from Windows drivers are under review and are outside the distribution.

[Brightness upstream patch](https://github.com/fxjosemi/Samsung-Galaxy-Book-12-Linux/tree/9245ef73f588e6bbd935318f63212f9b7dfb15b6/brightness/kernel/patches) · [Sensor upstream patch](https://github.com/fxjosemi/Samsung-Galaxy-Book-12-Linux/tree/9245ef73f588e6bbd935318f63212f9b7dfb15b6/sensors/kernel/patches) · [KDE license texts](https://invent.kde.org/plasma/plasma-keyboard/-/tree/3f9abf9704efcdf41dad5526a0938a29086792eb/LICENSES) · [Snapshot source](https://gitlab.gnome.org/GNOME/snapshot/-/tree/5ab13afd453f50bf8d3c41eb1e4f6bb8974c567c) · [libhangul](https://github.com/libhangul/libhangul) · [libcamera licensing](https://libcamera.org/faq.html)

The IMX241 probe delta derives from the Galaxy Book 12 Linux contributors’ driver at `9245ef73f588e6bbd935318f63212f9b7dfb15b6`. The driver marks its terms `GPL-2.0`, corresponding to GPL-2.0-only. The IPU bridge patch includes Dan Scally’s Linux code and the pinned camera integration. The ALC298 runtime-power delta includes context from the GPL-2.0-only Fedora adaptation of José Miguel Calderón de la Barca’s Realtek quirk. Preserve the original source notices when applying these patches. The sensor kernel-install hook and staging script follow GPL-2.0-only.

For KDE patch 01, the Hangul and abstract-composer code and its test credit Devin Lin (2026). The connection source in patches 01 and 02 credits Aleix Pol i Gonzalez (2024), Devin Lin (2025) and Kristen McWilliam (2025). The CMake hunk in patch 02 preserves the BSD-2-Clause scope of that source. The GPL and KDE alternatives apply to the C++ and QML files as shown above.

Copyright (c) 2026 aulait91. The following independently authored files are available under [MIT](LICENSES/MIT.txt).

- `.gitignore`
- `optional/cover-switch/galaxybook-cover-ime.py`
- `optional/cover-switch/test-cover.py`
- `optional/rotation-fit/galaxybook-rotation-fit/contents/code/main.js`
- `optional/rotation-fit/galaxybook-rotation-fit/metadata.json`

Original English explanatory prose by aulait91 is available under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Retain attribution and a link to the license, and indicate changes. Third-party material, quotations, license texts and code retain their applicable terms.

The external libhangul 0.2.0 tag object is `20afc38922e3595ee3ed5b186f2ea05afe663763`. Its source commit is `41c702f5d3581325b646ef6249f1f641b0427ae0`. The LGPL library, Kyoto Cabinet and the KDE runtime are separate inputs. [libhangul source](https://github.com/libhangul/libhangul/tree/41c702f5d3581325b646ef6249f1f641b0427ae0)
