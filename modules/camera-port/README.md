# IMX241 probe delta

The two hunks report chip ID read failures separately from a mismatch, check the model and propagate errors for required rails. Applies to the V4L2 file at the [fixed upstream revision](https://github.com/fxjosemi/Samsung-Galaxy-Book-12-Linux/blob/9245ef73f588e6bbd935318f63212f9b7dfb15b6/cameras/kernel/imx241.c). The component inherits the driver's GPL-2.0 terms. The patch includes context from that file. It contains no mode table and cannot enable either camera by itself.

For a local source review place the lawfully obtained file at drivers/media/i2c/imx241.c in a scratch tree, then run `git apply --check /absolute/path/to/imx241-probe.patch` there. Applying to that scratch tree is optional. Discard the scratch copy to undo. No module installation or source fetch is part of this procedure.

The separate ipu-bridge.patch targets Fedora kernel 7.3.6-300.fc45.x86_64 drivers/media/pci/intel/ipu-bridge.c (Linux GPL-2.0, Dan Scally). It registers two firmware IDs with the upstream link frequencies and bounds the wait for IMX258 runtime PM. These individual link rates are interface parameters. The patch carries no sensor register sequence. Check it from the exact Fedora source root with git apply --check. Both deltas are for source review. They do not install a bridge or sensor.
