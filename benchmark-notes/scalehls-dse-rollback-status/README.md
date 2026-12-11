# Experimental DSE rollback status handling

This incremental patch replaces the prototype's IR attribute used to report an unsafe loop with an explicit boolean output parameter. It avoids collisions with input IR attributes and preserves propagation of other failures.

The patch is based on the preceding experimental DSE rollback and guard patches. Its isolated build and subsequent mixed-loop and RF validation are now running; results are pending. No claim is made about its correctness, full-model behavior, RTL or FPGA execution. No PR has been sent.
