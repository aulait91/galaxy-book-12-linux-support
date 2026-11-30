# Hardware support

Physical results refer to the original configuration on one SM-W720NZKAKOO. Candidate-source checks and a new installation are separate milestones. [Tested system](../README.md)

| Feature | Status | Scope and implementation |
|---|---|---|
| AMOLED brightness | Verified | Userspace eDP AUX bridge, KDE slider and cover keys, panel levels 50–101. |
| Accelerometer and rotation | Verified | Patched ST modules, SAM0201 and IIO, stock iio-sensor-proxy and KDE rotation. Four orientations verified. |
| Internal ALC298 speakers | Verified | Patched kernel on the original system, left and right, volume, mute, and s2idle resume. [Audio scope](audio.md) |
| Onboard 3.5 mm output | Not tested on patched stack, safety unverified | Repeated clicks were observed in an earlier configuration. Jack switching and safe voltage are unverified. |
| Internal microphone | Partially verified | Intelligible speech and front video audio. Some speech samples reached full scale. |
| Front and rear cameras | Partially verified | Custom IPU3 stack, Snapshot preview and stills on both lenses, front VP8/WebM with audio and rear silent VP8/WebM. [Camera scope](camera.md) |
| Touch and S Pen | Verified | Existing Fedora input stack. Tap and multitouch, pen hover, coordinates, pressure and side button. Five simultaneous contacts observed in the earlier test. |
| Keyboard cover and touchpad | Partially verified | Stock HID input, pointer and two-finger scroll. Optional provider switching and intermittent re-enumeration are covered separately. |
| Screen keyboard and authentication | Partially verified | KDE session changes and horizontal login/lock verified. Portrait and S Pen authentication were untested. |
| USB-C display | Partially verified | With the tested hub and monitor, extended QHD 72 Hz and 4K 30 Hz. Mirroring had a margin flicker report. |
| Gigabit Ethernet and Wi-Fi | Verified on tested accessories | USB 5 Gbit/s and Ethernet 1 Gbit/s were observed on the corrected USB path. Local same-subnet routing required a targeted ARP policy in that setup. |
| Media | Partially verified | H.264, HEVC Main/Main10 and VP9 VA-API samples, plus external SRT in Haruna. Intel HD 620 lacks AV1 fixed-function decode. |
| Suspend and resume | Verified for sampled s2idle scenarios | Display, cover/input, internal speakers, cameras and wired link recovered in the recorded tests. Deep sleep and overnight drain were untested. |
| Kernel update automation | Pending future update validation | Eight modules and the protective policy were tested on the running baseline. The next real Fedora update transaction remains outstanding. |

Source availability differs from field support. AMOLED drive tables and the complete audio/camera stacks are held. The IMX241 probe delta and the sensor staging implementation are separate review components.

In an isolated Fedora 45 filesystem, the published sensor builder produced both 7.3.6 modules. Signature verification, target-only module priority and stock rollback passed. The container shared its host kernel. Separate boot, trust enrollment and physical sensor binding remain hardware or virtual-machine tests.
