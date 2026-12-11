# QONNX transpose graph-output preservation

Follow-up to the adjacent fork guard patch, based on QONNX local commit e67f2c6. MoveChanFirstDownstream previously moved a transpose that was both a graph output and an input to a Sigmoid node. Its graph output then incorrectly held sigmoid data in a different layout.

The candidate fix declines that movement if the transpose output is also a graph output. A focused test comparing both outputs failed before the fix and passes afterwards. The fork regression and a duplicate-input-to-one-Mul case also pass: 3 tests passed. This is a focused transformation test, not evidence that every QONNX transformation preserves graph outputs.

The full YOLO run currently in progress uses the earlier fork guard, not this follow-up; it has its own three-head numerical check. This patch is stored on the hls4ml fork because a writable QONNX fork was not available.
