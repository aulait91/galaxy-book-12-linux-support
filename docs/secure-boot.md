# Secure Boot for custom kernel modules

This procedure is for Fedora's shim and MOK flow. Use Fedora-signed packages for the target kernel and its exact build tools. Preflight with `mokutil --sb-state`, check that a known-good kernel boots, and keep a copy of the file changes. Use root only for key handling and intended system changes.

## Generate and enroll a local key

Choose a new root-owned directory for this machine. The example shows a fresh directory, so confirm that the path is unused before creating it. Run the commands in an administrator shell, and leave the normal desktop session running separately.

```sh
umask 077
keydir=/var/lib/galaxybook-local-signing
mkdir -m 700 -- "$keydir"
openssl req -new -x509 -newkey rsa:3072 -sha256 -nodes -days 3650 \
  -subj '/CN=Galaxy Book 12 local module signing/' \
  -keyout "$keydir/module-signing.key" -outform DER \
  -out "$keydir/module-signing.der"
chmod 600 -- "$keydir/module-signing.key" "$keydir/module-signing.der"
openssl x509 -inform DER -in "$keydir/module-signing.der" -noout -subject -fingerprint -sha256
mokutil --import "$keydir/module-signing.der"
```

The final command queues enrollment of the public certificate and requests a one-time enrollment password. On the next boot, verify the certificate in MokManager, choose **Enroll MOK**, supply the password, and reboot. Verify `mokutil --test-key "$keydir/module-signing.der"`. Keep the private key root-readable only and out of backups intended for sharing. If the directory exists, inspect the existing key and choose a fresh path if needed.

## Sign and verify

Sign reviewed, uncompressed `.ko` files in a root-owned staging directory. Pass the exact target kernel-devel tree's `scripts/sign-file` path. Finish stripping or other changes before signing. Recheck every module's name and vermagic against the target release.

```sh
sign_file=/path/to/verified/kernel-devel-tree/scripts/sign-file
module=/path/to/root-owned/staging/st_accel.ko
"$sign_file" sha256 "$keydir/module-signing.key" "$keydir/module-signing.der" "$module"
modinfo -F vermagic "$module"
modinfo -F signer "$module"
modinfo -F sig_hashalgo "$module"
```

`modinfo` reports the embedded signature metadata. CMS signature verification passed for both sensor modules with a disposable test identity. Candidate UEFI enrollment and kernel module acceptance remain untested. Actual signature acceptance is a boot and module-load check with Secure Boot enabled. Check for module signature errors in the current kernel journal. Keep Fedora's stock module and a distinct fallback kernel.

## Withdraw trust only when safe

Remove component overrides and verify stock module paths and a working boot first. If no installed module needs that key, the owner can queue removal of their **specific certificate** with `mokutil --delete "$keydir/module-signing.der"` and confirm it in MokManager. If enrollment was only queued, first inspect pending requests with `mokutil --list-new` and cancel only when it is safe to revoke the pending import. Keep unrelated MOK entries and Secure Boot firmware policy intact. [Linux module signing documentation](https://docs.kernel.org/admin-guide/module-signing.html)

For an offline [sensor signing rehearsal](../modules/kernel-maintenance/README.md), use a disposable identity. Its signatures demonstrate integrity against that certificate. Enrollment and boot are separate tests.
