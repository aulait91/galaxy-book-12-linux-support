# Internal AMOLED brightness

This candidate contains the panel identity check, the PowerDevil bridge and its systemd integration for review. The C transport and fixed calibration tables are held together pending provenance review. The bridge cannot control brightness as shipped. Keep the units disabled.

The field system used eDP AUX with SDC:a029 and limited panel levels to 50–101. Its runtime calibration reads and the static profile arrays have different origins. AP2C published the original tables under GPL v2. The available history does not document how the values of each fixed profile were obtained.

Run the synthetic identity tests with `python3 -B tests/test_panel_identity.py` from the repository root. The optional read-only identification command is `python3 -B modules/brightness/panel.py check`.

## Recovery and removal

Review-only use requires no service installation. If migrating an existing field installation, retain its matching library and rollback instructions separately.

[Upstream investigation](https://github.com/Teetoow/SamsungGalaxyBook12/tree/2e9bb798bcf31ce9fdb67f88d2ba616223c61fe3/brightness)
