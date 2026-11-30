# Galaxy Book 12 Linux Support

Device-specific source patches, optional desktop improvements, and engineering notes for the 2017 Samsung Galaxy Book 12 on Fedora KDE. This independent personal project shares individual components and verification results. The first public source version is `v0.1.0`.

## Tested hardware and Fedora environment

The original setup ran on one **SM-W720NZKAKOO** with an Intel Core i5-7200U, Intel HD Graphics 620 and a 2160 × 1440 AMOLED panel. It used Fedora 45 KDE, Plasma/KWin 6.8.3 on Wayland, kernel `7.3.6-300.fc45.x86_64`, and Secure Boot. The independent candidate tests used a Fedora 45 container filesystem, a separate KDE SDK, and a virtual Wayland session where applicable.

## What is included

| Component | Material and candidate validation | Original physical-device testing |
|---|---|---|
| Accelerometer and maintenance | SAM0201 patch, build tool and sensor-only signing tool. Both 7.3.6 modules built, passed CMS signature checks, and were selected and removed in a test module tree. The optional queue hook was simulated. | Four display orientations with KWin and iio-sensor-proxy. |
| AMOLED, ALC298 and IPU3 | Panel identification and integration, a Fedora audio delta and two camera deltas. Panel identity tests passed. The camera deltas applied to pinned sources. The audio delta requires an earlier Fedora port held outside this tree. | Physical brightness, internal speakers and front/rear camera behavior on the original setup. The onboard 3.5 mm output is electrically unverified. |
| Cover switch and window fitting | Optional desktop sources. Cover tests simulated USB and provider events. Window fitting was installed, enabled, disabled and removed in virtual KWin 6.8.3. Geometry was tested with simulated events. | The original cover integration and window fitting were exercised on the device. Intermittent cover detection remains possible. |
| Plasma Keyboard | **Experimental source and patches.** The pinned KDE SDK 6.11 build passed Hangul and input-engine tests. The nightly Kyoto Cabinet dependency used an AVX-512 instruction unavailable on the i5-7200U. A test-only CPU-compatible rebuild brought CTest to 6/7. The mock Wayland test still failed, and independent KWin selection, Firefox/KWrite input and provider restoration remain unverified. | Hangul dismissal, syllable retention, and Shift lock worked with the original configuration. The independently built binary has a different full hash. |
| Snapshot orientation | Snapshot 51.0 source patch. Built with Rust 1.100.0, started and stopped in virtual Wayland, and was removed from its dedicated prefix. The four-pose mapping passed unit tests. | Front and rear preview and capture orientation were exercised with the original working camera stack. |

See the [hardware verification matrix](docs/hardware-support.md) and [optional desktop integrations](optional/desktop-integrations.md).

## What is outside this release

The full AMOLED brightness control, ALC298 driver, IPU3 camera stack and full kernel-update automation are outside this source release. Device-specific tables, the prerequisite Fedora audio port and camera calibration material remain held. Snapshot orientation requires an already working camera graph. Video acceleration, networking and the original update design are covered in technical notes.

## Getting started and recovery

Use a disposable environment for initial trials and verify the machine, kernel and dependencies before selecting a component. Keep a known-good kernel and follow the component's removal procedure. Candidate sensor tests established cryptographic signature validity and module selection in a separate filesystem. UEFI MOK enrollment, kernel trust and physical module binding remain untested for this candidate. The Secure Boot guide covers the user's own signing identity and preserves the stock module path and fallback boot. [Installation](docs/installation.md) · [Secure Boot](docs/secure-boot.md) · [Kernel maintenance](docs/kernel-maintenance.md) · [Recovery and removal](docs/recovery.md) · [Known limitations](docs/known-limitations.md)

## Credits, AI assistance and licensing

Aurélien Croc (AP2C) investigated the panel protocol and audio initialization. José Miguel Calderón de la Barca developed Linux device support used here. The work builds on Linux IIO, Intel and Realtek contributors, Fedora packaging, KDE Plasma Keyboard, libhangul, GNOME Snapshot/Aperture and libcamera. [Credits and pinned sources](CREDITS.md)

ChatGPT and Codex assisted with research, design, implementation, debugging and documentation. The project owner operated and tested the physical Galaxy Book. Automated, simulated, virtual and physical results are identified in the verification notes. An independent expert audit has yet to be performed.

Licenses apply by file. Independently authored cover and window code and project configuration are licensed under [MIT](LICENSES/MIT.txt). Original English explanatory prose by aulait91 is licensed under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). Third-party materials and Linux, KDE and GNOME derivatives retain their applicable terms. [Third-party notices](THIRD_PARTY_NOTICES.md) · [License texts and scope](LICENSES/README.md)

## Maintenance and support

This project is independent of Samsung and Fedora. Its verification covers the listed device and builds. Future kernel compatibility, regular releases and ongoing support are unguaranteed. Feedback and improvements are welcome as time permits. Responses and adoption of changes depend on available time and evidence.
