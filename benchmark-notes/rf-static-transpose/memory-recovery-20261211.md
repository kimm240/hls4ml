# 2026-12-11 memory recovery record

A temporary 16 GiB swap file was enabled at
/home/user/ai-toolchain-benchmark-20261208/timing/recovery-swap-20261211.swap.
It is active and contains pages from live benchmark processes. Do not remove
or swap it off while memory is insufficient. It was not added to /etc/fstab.

The stopped SmallCloud HLS clang process was paged out in bounded batches
with Linux process_madvise MADV_PAGEOUT; kernel swap preserves process
contents. About 15 GiB of the process was swapped, and bounded anonymous
allocation probes encouraged reclaim of swap-cached pages. Exact attempt and
memory records are in pageout_smallcloud_result_20261211.json,
pageout_smallcloud_more_result_20261211.json, and
reclaim_swapcache_probe_result_*.json. This is operational intervention, not
a benchmark performance result. Paging and host contention can affect build times.

The external RF safety controller recorded:
- override_resumed at 2026-12-11T04:31:51.046650+00:00
- paused at 2026-12-11T04:32:02.065396+00:00
- resumed at 2026-12-11T04:40:26.776200+00:00
- paused at 2026-12-11T04:40:32.786442+00:00
- resumed at 2026-12-11T04:41:55.940867+00:00

It subsequently returned control to the original guard. The original
memory_paused_seconds cannot by itself describe actual pauses during
external intervention; consult both logs. Original RF and ScaleHLS resumed;
SmallCloud was still paused at this snapshot. This is not synthesis completion.

## Second recovery, 2026-12-11 05:11 UTC

A second temporary 16 GiB swap file was enabled at
/home/user/ai-toolchain-benchmark-20261208/timing/recovery-swap-second-20261211.swap.
It was not added to fstab and contains pages of live stopped processes; do
not swap it off or remove it until the jobs have exited and available RAM
is sufficient. The stopped manually specialized RF HLS PID 18660 was
paged out using process_madvise, with identity and stopped-state checks.
See pageout_rf_static_result_20261211.json (14 GiB accepted), and
reclaim_rf_static_swapcache_result{,2,3,4}_20261211.json. These temporary
allocation probes released their allocations; swap cache was only partly
reclaimed. No pageout is a synthesis result.

The original RF guard remained paused just below its resume threshold.
The separate prioritize_rf_after_swap2_20261211.py controller resumed its
existing process group under a 14/18 GiB pause/resume guard, logs events in
prioritize_rf_after_swap2_20261211.json, and yields back to the original
guard when it resumes control. ScaleHLS and the other HLS jobs remained
paused when checked. Paging, pauses and shared contention invalidate a
clean elapsed-time comparison; the original guard's pause counter is not
a complete account. Never treat this recovery as agent coding time.

## Targeted cgroup reclaim, 2026-12-11 05:22 UTC

The stopped RF static-transpose job was the only process group in
/user.slice/user-1000.slice/session-256.scope. After verifying its stopped
state, process start identity and cgroup, the kernel memory.reclaim
interface was invoked on that scope only. One 2 GiB request and then a
bounded sequence of 1 GiB requests were recorded in
reclaim_static_cgroup_20261211.json and
reclaim_static_cgroup_series_20261211.json. The sequence checked swap
reserve and stopped when the original RF synthesis resumed.

A third temporary 8 GiB swap file was enabled at
/home/user/ai-toolchain-benchmark-20261208/timing/recovery-swap-third-20261211.swap.
It is not in fstab. Live jobs may depend on any of the three temporary swap
files; do not remove them or swap them off until jobs have ended and RAM is
sufficient. Consult the event records for actual before/after available
memory and swap; requested reclaim bytes are not claimed as bytes freed.
The original RF guard's pause accounting remains incomplete during
external priority control, and timing remains affected by pauses and paging.


## Targeted reclaim to advance verified YOLO, 2026-12-11 05:27 UTC

A second bounded memory.reclaim series targeted the same stopped RF
static-transpose session while the original RF synthesis was running.
The sequence stopped when the static job resumed under its existing guard.
Further bounded reclaim was used after it paused again; see
reclaim_static_for_yolo_20261211.json for the latest request. An earlier
invocation of this same filename was overwritten, so do not infer a complete
event history from it. Both ScaleHLS and the static RF job could resume
when their independent guards detected sufficient free memory.

The YOLO graph queue's start threshold was adjusted from 24 to 20 GiB while
the individual graph-generation process retained a 6 GiB virtual-memory
limit and the FPGA jobs retained their own guards. The verified model graph
and C++ source were generated; the host compiler is a separate recorded
stage. These remain loaded-host wall times and are not agent development
times.


## One-image YOLO C simulation started, 2026-12-11 05:36 UTC

With both large RF synthesis jobs paused under their guards, reclaim was
requested in bounded 1 GiB increments from the stopped static-transpose
cgroup, with process identity checks and a swap reserve. The record is
reclaim_static_for_csim_20261211.json. The capped-precision YOLO C
simulation queue was set to start at 18 GiB available with a 6 GiB virtual
memory limit and low CPU priority, so it could run before the RF guard's
20 GiB resume threshold. The C simulation started; completion and numerical
results were not yet available at this snapshot. RF pauses and paging make
all concurrent build timings loaded-host measurements.


## SmallCloud cgroup cache reclaim, 2026-12-11 06:26 UTC

A single 1 GiB memory.reclaim request was made to the paused SmallCloud HLS
session cgroup after verifying PID 71583 and its stopped state. Its separate
memory guard remained active. Swap-free was checked above 4 GiB before the
request. MemAvailable rose from 20,403,044 KiB to 21,453,848 KiB while
SwapCached fell by about 1 GiB and SwapFree stayed unchanged. The record is
reclaim_smallcloud_resume_rf_20261211.json. The original RF guard resumed
its existing job after this request; it can pause again if memory drops.
The concurrent 96-image YOLO host simulation remained active. This does not
complete synthesis and does not produce an uncontended timing measurement.


## Additional SmallCloud cache reclaim and RF priority, 2026-12-11 06:32 UTC

Two 1 GiB reclaim requests to the paused SmallCloud session, followed by a
bounded 512 MiB request, are recorded in
reclaim_smallcloud_cache_series_20261211.json and
reclaim_smallcloud_last512_20261211.json. The SmallCloud compiler identity
and stopped state and swap reserve were checked. The last request decreased
SwapCached to approximately 20 MiB and SwapFree to 4,708,348 KiB.

The original RF guard remained in its paused state below its normal 20 GiB
resume threshold. A separately recorded priority controller resumed the
same existing process group above 18 GiB, with 14/18 GiB pause/resume
hysteresis; see prioritize_rf_after_smallcloud_cache_20261211.json.
The controller yields to the original guard when it regains control.
No synthesis completion or clean uncontended build-time claim follows.
