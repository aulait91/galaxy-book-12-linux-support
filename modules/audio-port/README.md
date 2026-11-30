# Fedora ALC298 runtime power correction

This GPL-2.0-only patch isolates the Fedora port's change in INIT, PCM and jack callback power handling. The two-line context around each edit contains no coefficient array. The prerequisite is the earlier Fedora port applied to the Fedora 7.3.6 source tree. The public upstream quirk alone is a different starting point. No complete driver or speaker installation is provided.

For a lawfully held matching source, verify sound/hda/codecs/realtek/alc269.c has SHA-256 `ec96f9bfdd3cad52b20dbb068f214383d55a9ed70b322ab0a023bdd70412dfe6`. From the root of a disposable copy, run `git apply --check /absolute/path/to/runtime-power.patch` before applying the patch. The corrected file should hash to `be7a263e5763c4a396e5d092c08b3a4441318bab02249a091651e9a9c28bed57`. Undo by discarding the disposable copy. Source comparison is the supported use in this candidate. Electrical verification of the headphone path remains outstanding.

[Original hardware investigation and limitations](../../docs/audio.md)
