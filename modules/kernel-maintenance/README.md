# Sensor-only kernel maintenance rehearsal

This GPL-2.0-only staging tool reuses the [accelerometer builder](../accelerometer/README.md) and the signature validation approach from the field maintainer. Its complete module definition is st_accel and st_accel_i2c. There is no external driver bundle to download. The field's package hook, persistent queue, audio guard and boot-policy writer are outside this tool. Adding a different kernel or another module requires review of its source, aliases, ABI and provenance.

From a private, unprivileged build directory use trusted source and headers extracted from the two **verified Fedora RPMs** specified in the component guide. Kbuild executes code from these inputs. Supply a locally controlled key and matching DER certificate. The tool uses the matching header tree's sign-file. For VM rehearsal use a disposable key. The tool verifies each CMS signature against the supplied certificate. Trust or enrollment by the firmware must be checked independently before any installation.

```sh
python3 -B stage-sensor.py 7.3.6-300.fc45.x86_64 /path/to/source /path/to/headers /private/path/key.pem /path/to/cert.der /private/new-output
(cd /private/new-output && sha256sum --check --strict SHA256SUMS)
```

Signatures and checksums for both modules must succeed before the result directory appears. Staging ends there. No system paths or boot settings are written. Keep build input, keys and the output parent under the build user's control. Remove the private staged output when finished. For a future authorized installation, follow the stock-module, fallback, initramfs and removal checks in the component guide. The next real Fedora update cycle remains untested.

The optional kernel-install hook records add events only when an administrator has provisioned /var/lib/gb12-sensor-review/queue as a root-owned directory with no group or other write access. It creates an empty per-release .pending marker. Repeated events use the same name. For a disposable VM trial, install the hook as /etc/kernel/install.d/97-gb12-sensor-review.install (0755), after checking that the destination is free. An operator reviews the pending release, AC power and available disk space before building. Unsupported releases stop in staging. There is no background consumer, automatic module installation or boot promotion. Remove this exact hook and its own queue after the trial. The full field service also handled AC power, retries, notification and fallback policy.
