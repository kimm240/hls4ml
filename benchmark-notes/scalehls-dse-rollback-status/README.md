# Experimental DSE rollback status handling

This incremental patch replaces the prototype's IR attribute used to report an unsafe loop with an explicit boolean output parameter. It avoids collisions with input IR attributes and preserves propagation of other failures.

The patch is based on the preceding experimental DSE rollback and guard patches. Its isolated build and subsequent mixed-loop and RF validation are now running; results are pending. No claim is made about its correctness, full-model behavior, RTL or FPGA execution. No PR has been sent.

The isolated source build completed in 288.49 s. A mixed-loop native case exercised the rollback and matched 1,024/1,024 outputs. Full RF validation is still running. No general program, RTL, FPGA or upstream-readiness claim follows. See `build_result.json` and `mixed_result.json`.

A stronger mixed-loop test passed: an imperfect safe band changes IR under the standalone transform, the full DSE emits the rollback remark and restores matching IR after removing known metadata, and 1,024 native outputs match. This does not directly show DSE transformed the first band before rollback and does not compare hardware metadata. See `stronger-test/`. Full RF validation is still pending.
