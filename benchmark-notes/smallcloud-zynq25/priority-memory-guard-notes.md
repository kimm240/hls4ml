# SmallCloudNet priority memory guard

The concurrent SmallCloudNet synthesis's clang process grew beyond 19 GiB RSS on the 62 GiB host. A dedicated process-tree guard started on 2026-12-11 and monitors its specific root process identity. If system MemAvailable falls below 30 GiB, it pauses only that synthesis tree; it resumes above 34 GiB. The existing more general guards remain active. The guard records every pause/resume and its process IDs in `timing/smallcloud_priority_guard.json` on the remote host. It was watching with no events at the time of writing.

SIGSTOP retains a process's memory; recovery depends on other work ending or memory becoming available. A pause can therefore be lengthy and may need investigation. Synthesis elapsed wall time includes any waiting and contention; neither a live status file nor a paused process is a completed synthesis result.

**Later observation:** the guard recorded its first pause when available memory fell to 31,412,652 KiB, and the synthesis worker was confirmed in stopped state. The automatic resume threshold is 34 GiB; as of this observation available memory was roughly 32 GiB. The process retains its memory while stopped, so resume depends on sufficient memory becoming available, for example when other jobs finish. No synthesis result exists yet. The pause contributes to the command's elapsed wall time.

**Subsequent update:** the guard recorded automatic resume approximately 42.5 seconds after the pause when available memory exceeded 34 GiB. The worker was confirmed running again; synthesis has not completed. The guard's event log is the authoritative record of later pauses or resumes.
