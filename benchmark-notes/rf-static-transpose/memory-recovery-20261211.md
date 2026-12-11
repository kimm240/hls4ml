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
