# Original hls4ml RF full-model RTL co-simulation queue

The original-transpose hls4ml RF ResNet HLS synthesis is in progress for xc7z020clg400-1, requested 40 ns. Existing host C-simulation results match 2,420 integer scores on 220 inputs. That is not RTL simulation or board inference.

This experiment-specific queue waits for the existing synthesis guard's completion and a valid synthesis report, then waits for 30 GiB available memory. It copies the completed HLS project, keeps the original untouched, and attempts Verilog co-simulation for the first three historical inputs. It records project-copy wall time, hashes, and separately timed co-simulation. A passing result requires both a tool PASS and all 33 integer outputs equal to their reference values. The co-simulation command has a 12 GiB virtual-memory cap and no wall-time limit. Source paths and the monitored PID are local to this experiment; adjust them before reuse.

The original synthesis has progressed to RTL module generation, but no complete synthesis result or co-simulation result is asserted. The tool warned about an 8,192-bit reshaped input port; an isolated probe was successful but does not establish correctness of the full-model port. Paging, memory pauses and concurrent work affect wall times, and independent agent development time is unmeasured.


`queue_extract_csynth.py` waits for the existing guarded synthesis to finish and, only on successful terminal status, checks the report target and clock before extracting HLS resource, latency and timing estimates with report hash and elapsed/CPU time. At creation it was waiting for synthesis. HLS estimates are not routed utilization or physical latency; the elapsed time includes manual pauses and swapping, and the original pause counter is unreliable after external overrides. RTL co-simulation remains a separate gate.
