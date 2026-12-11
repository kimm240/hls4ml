Warning: truncated output (original token count: 373)
Total output lines: 28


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
pageout_small…23 tokens truncated…ational intervention, not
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
