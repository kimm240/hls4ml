# FINN hypothetical external weight-stream traffic

For the current 8-bit low-PE FINN folded graph, summing the folded weight
stream shapes over all 21 MVAUs gives 1,813,566,464 bytes per input image.
This assumes every stream element comes from an external source and no
on-chip reuse/cache reduces external transfers. At the FINN theoretical
2.542 images/s steady-state estimate, this would be about 4.61 GB/s of
aggregate weight payload alone.

This is a conditional traffic calculation from graph shapes, not a measured
DDR bandwidth, prediction of actual external_mem implementation, or proof
that a design cannot work. Locally cached weights, scheduling, packing,
compression and a time-multiplexed architecture can change actual transfers.
Conversely bus width, memory efficiency, other traffic, arbitration, buffer
capacity and timing add constraints. The 2.542 fps value is itself an
analytical estimate for the internal-memory configuration and does not prove
the external design can attain it.

The script reads the recorded low-PE folded graph using FINN and writes the
per-node stream-shape calculation. It does not synthesize or simulate an
external memory controller; that graph and toolchain are not bundled.
