# Kernel update handling

The field implementation covered the two ST modules, five camera/power/bridge modules, and the ALC298 Realtek module. The release candidate exposes the standalone sensor build. The full automated deployment bundle awaits hardware-source redistribution checks, user-owned key configuration review, and a clean Fedora transaction test.

| Step | Field design |
|---|---|
| Detect | `kernel-install` places the new release in a queue. The offline package transaction completes before downloads and builds. |
| Prepare | A path/timer schedules work during normal boot with AC power and space checks. An unprivileged account verifies Fedora RPM signatures and the exact installed `kernel-core` SOURCERPM, then prepares the matching development and source trees. |
| Build | Apply component patches with strict context, run Kbuild and MODPOST, and verify names, dependencies, vermagic and applicable symbol version CRCs. A kernel API change can stop this step. |
| Sign and stage | A root-side process checks reviewed inputs and signs with the machine owner's enrolled MOK. Overrides live in a target-release updates directory. Stock files stay available. Initramfs involvement requires separate review. |
| Hold for a trial | Queue state and notifications distinguish build failure and a ready candidate. Use a one-time GRUB selection and keep the last known-good kernel as default. |
| Adopt or recover | Verify loaded modules, core hardware and suspend on the candidate. Only then adopt it explicitly. If a build or hardware check fails, keep the known-good default, address the failed component, and retry or remove the scoped override while booted into the fallback. |

The original system validated module loading and protection of the known-good boot choice on 7.3.6. A subsequent real Fedora update, including detection, queue, signing, first candidate boot, and adoption, is still pending. Review automatic default selection and Fedora kernel retention before experimenting. Keep at least one working boot entry and monitor free space under `/boot`. [Recovery](recovery.md)

The [sensor staging rehearsal](../modules/kernel-maintenance/README.md) accepts local, version-matched sources and a caller-selected signing identity. Its output is a pair of signed files for inspection.
