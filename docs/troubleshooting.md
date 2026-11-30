# Troubleshooting

| Observation | Read-only checks and scoped next action |
|---|---|
| Sensor absent | Check `uname -r`, `modinfo -n st_accel_i2c`, its SAM0201 ACPI alias, IIO sensor registration and `monitor-sensor --accel`. KWin uses its own tablet and orientation-lock state. |
| Physical brightness unchanged | Run the panel identity check, confirm only the internal PowerDevil display is being selected, and read the system unit's journal. Stop the bridge and use the documented high-level restore on error. |
| Camera absent | Verify both sensor nodes and the IPU3 media graph with `media-ctl -p`. Check that the app sees the matching libcamera/IPA and that the video manager is running. [Camera stack](camera.md) |
| Module rejected | Compare the exact kernel release, module vermagic, selected path and signer. Examine the journal and enrolled certificate, then use the fallback kernel. [Secure Boot](secure-boot.md) |
| USB or wired link disappears | First check cable/connector movement against recent kernel disconnect and re-enumeration messages. Read the USB negotiated speed with `lsusb -t`, Ethernet with `ethtool`, and the real route using `ip route get DESTINATION`. USB throughput and Ethernet line rate are distinct. Try a known USB 3.x path if an angle adapter negotiates USB 2.0. |
| DHCP conflict on a same-subnet Wi-Fi/wired setup | Verify the affected route and both assigned addresses first. In the observed case Wi-Fi answered an ARP request for the machine's wired address. A temporary `arp_ignore=1` on the diagnosed Wi-Fi interface restored wired DHCP while keeping address-conflict checks. Treat this as a local network diagnosis; any persistent setting needs the actual local interface name and rollback to its prior value. |
| Media codec or subtitles | Test VA-API separately from decode and container support. Haruna loaded a matching external SRT and a manually selected SRT. Codec package availability depends on Fedora's release and the user's configured repositories. |
| Headset sounds like a call | Check the active A2DP stereo or HFP/HSP call profile during playback. Reconnect with audio stopped, check the selected device and volume, and test at low volume before wearing the headset. |
| Keyboard cover and input provider | Verify kernel USB detection and the single KWin input method before changing any application. A cover service can reconcile real attach/detach, login and resume events with bounded checks. Keep the system greeter separate from the user session. |

Any logs attached to a future report should be reduced to the relevant messages. Remove account names, machine identifiers, network addresses and credentials.
