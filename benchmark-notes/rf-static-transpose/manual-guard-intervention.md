# Guard intervention and timing interpretation

On 2026-12-11 at 04:31:51 UTC the paused RF HLS process group was resumed
by an additional safety controller. At 04:32:02 UTC available memory dropped
below 8 GiB and the controller stopped the same process group again. The
original guard remained in its paused state during this intervention, so its
eventual memory_paused_seconds field will count this roughly 11-second
execution interval as paused. Do not use that field alone to calculate active
build duration. The controller's timestamped events and the original guard
record must both be consulted. Wall clock and child CPU usage have different
boundaries and are not agent development time.

Controller: timing/prioritize_rf_guarded_20261211.py and JSON event record.
No synthesis result was available at the time this note was written.
